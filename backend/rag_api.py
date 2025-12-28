from fastapi import FastAPI, HTTPException, Depends, WebSocket, WebSocketDisconnect, Request
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Dict, Any
import logging
import json
import asyncio
from datetime import datetime
from slowapi.errors import RateLimitExceeded

from backend.models import QueryRequest, AgentResponse, HealthCheck
from backend.config import config
from backend.retrieval.qdrant_client import QdrantClientWrapper
from backend.agents.openai_client import OpenAIClientWrapper
from backend.agents.rag_agent import RAGAgent
from backend.session_manager import session_manager, SessionData
from backend.message_protocol import MessageValidator, MessageFormatter
from backend.auth import auth_manager
from backend.security import security_manager, limiter, get_rate_limit_exceeded_handler
from backend.middleware import add_security_middleware

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="RAG Chatbot API",
    description="API for RAG Chatbot with OpenAI Agent and Qdrant integration",
    version="0.1.0"
)

# Add rate limiter
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, get_rate_limit_exceeded_handler())

# Add security middleware
add_security_middleware(app)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify allowed origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize clients
qdrant_client = QdrantClientWrapper()
openai_client = OpenAIClientWrapper()
rag_agent = RAGAgent()

# WebSocket connection management
class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}

    async def connect(self, websocket: WebSocket, client_id: str):
        await websocket.accept()
        self.active_connections[client_id] = websocket
        logger.info(f"Client {client_id} connected. Total connections: {len(self.active_connections)}")

    def disconnect(self, client_id: str):
        if client_id in self.active_connections:
            del self.active_connections[client_id]
            logger.info(f"Client {client_id} disconnected. Total connections: {len(self.active_connections)}")

    async def send_personal_message(self, message: str, client_id: str):
        if client_id in self.active_connections:
            await self.active_connections[client_id].send_text(message)

    async def broadcast(self, message: str):
        for client_id, connection in self.active_connections.items():
            try:
                await connection.send_text(message)
            except:
                # Remove disconnected clients
                self.disconnect(client_id)


manager = ConnectionManager()

@app.get("/health", response_model=HealthCheck)
async def health_check():
    """Health check endpoint to verify the service is running"""
    try:
        # Check if both services are accessible
        qdrant_healthy = qdrant_client.health_check()
        openai_healthy = openai_client.health_check()

        if not qdrant_healthy or not openai_healthy:
            logger.warning("One or more services are not healthy")

        return HealthCheck(status="healthy")
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        raise HTTPException(status_code=503, detail="Service not healthy")


@app.get("/")
async def root():
    """Root endpoint with basic information"""
    return {
        "message": "RAG Chatbot API",
        "version": "0.1.0",
        "status": "running"
    }


@app.post("/chat", response_model=AgentResponse)
async def chat_endpoint(request: QueryRequest):
    """Chat endpoint to process user queries and return answers based on retrieved content"""
    try:
        # Sanitize the input query
        sanitized_query = security_manager.sanitize_input(request.query)

        # Validate input length
        if not security_manager.validate_input_length(sanitized_query):
            raise HTTPException(status_code=400, detail="Query too long")

        # Validate query format
        if not security_manager.is_valid_query_format(sanitized_query):
            raise HTTPException(status_code=400, detail="Invalid query format")

        # Process the query using the RAG agent with sanitized input
        response = rag_agent.generate_answer_with_validation(
            query=sanitized_query,
            max_results=request.max_results,
            similarity_threshold=request.similarity_threshold
        )

        return response
    except HTTPException:
        # Re-raise HTTP exceptions as they are
        raise
    except Exception as e:
        logger.error(f"Error processing chat request: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error processing request: {str(e)}")

# Apply rate limiting after the function is defined
chat_endpoint = limiter.limit("50/minute")(chat_endpoint)


@app.websocket("/ws/{client_id}")
async def websocket_endpoint(websocket: WebSocket, client_id: str):
    """WebSocket endpoint for real-time communication with the RAG agent"""

    # Authenticate the WebSocket connection
    user_id = await auth_manager.authenticate_websocket_connection(websocket)
    if user_id is None:
        # For this implementation, we'll allow unauthenticated connections but log them
        # In a production system, you might want to reject unauthenticated connections
        user_id = f"anonymous_{client_id}"
        logger.info(f"Unauthenticated connection for client {client_id}, assigning ID: {user_id}")

    await manager.connect(websocket, client_id)

    # Create or get session for this client with user authentication
    session = await session_manager.get_session(client_id)
    if not session:
        session = await session_manager.create_session(client_id, user_id=user_id)
    else:
        # Update session with user ID if not already set
        await session_manager.update_session(client_id, user_id=user_id)

    try:
        while True:
            # Receive message from client
            data = await websocket.receive_text()

            # Validate and parse the incoming message
            is_valid, error_msg, message_data = MessageValidator.validate_json_format(data)
            if not is_valid:
                error_response = MessageFormatter.format_error(error_msg, datetime.now())
                await manager.send_personal_message(json.dumps(error_response), client_id)
                continue

            # Validate message format
            is_valid, format_error = MessageValidator.validate_message_format(message_data)
            if not is_valid:
                error_response = MessageFormatter.format_error(format_error, datetime.now())
                await manager.send_personal_message(json.dumps(error_response), client_id)
                continue

            message_type = message_data.get("type")
            message_content = message_data.get("content")

            # Add received message to session history
            received_message = {
                "type": "received",
                "content": message_content,
                "timestamp": datetime.now().isoformat(),
                "message_type": message_type
            }
            await session_manager.add_message_to_history(client_id, received_message)

            # Handle different message types
            if message_type == "query":
                query = message_content.get("query", "")

                # Sanitize the query input
                try:
                    sanitized_query = security_manager.sanitize_input(query)

                    # Validate input length
                    if not security_manager.validate_input_length(sanitized_query):
                        error_response = MessageFormatter.format_error("Query too long", datetime.now())
                        await manager.send_personal_message(json.dumps(error_response), client_id)
                        continue

                    # Validate query format
                    if not security_manager.is_valid_query_format(sanitized_query):
                        error_response = MessageFormatter.format_error("Invalid query format", datetime.now())
                        await manager.send_personal_message(json.dumps(error_response), client_id)
                        continue

                except ValueError as e:
                    error_response = MessageFormatter.format_error(f"Invalid input: {str(e)}", datetime.now())
                    await manager.send_personal_message(json.dumps(error_response), client_id)
                    continue

                max_results = message_content.get("max_results", 5)
                similarity_threshold = message_content.get("similarity_threshold", 0.5)

                # Send typing indicator
                typing_msg = MessageFormatter.format_typing_indicator("Processing your query...", datetime.now())
                await manager.send_personal_message(json.dumps(typing_msg), client_id)

                try:
                    # Process the query using the RAG agent with sanitized input
                    response = rag_agent.generate_answer_with_validation(
                        query=sanitized_query,
                        max_results=max_results,
                        similarity_threshold=similarity_threshold
                    )

                    # Format the response for WebSocket
                    formatted_response = MessageFormatter.format_query_response(
                        query=response.query,
                        answer=response.answer,
                        retrieved_content_count=len(response.retrieved_content),
                        timestamp=response.timestamp
                    )

                    # Add response to session history
                    response_message = {
                        "type": "sent",
                        "content": formatted_response["content"],
                        "timestamp": datetime.now().isoformat()
                    }
                    await session_manager.add_message_to_history(client_id, response_message)

                    # Send the response back to the client
                    await manager.send_personal_message(json.dumps(formatted_response), client_id)

                except Exception as e:
                    error_response = MessageFormatter.format_error(f"Error processing query: {str(e)}", datetime.now())
                    await manager.send_personal_message(json.dumps(error_response), client_id)

            elif message_type == "get_history":
                # Return conversation history
                history = await session_manager.get_conversation_history(client_id)
                history_msg = MessageFormatter.format_history(history, datetime.now())
                await manager.send_personal_message(json.dumps(history_msg), client_id)

            elif message_type == "ping":
                # Respond to ping with pong
                pong_msg = MessageFormatter.format_pong(datetime.now())
                await manager.send_personal_message(json.dumps(pong_msg), client_id)

            else:
                # Unknown message type - this shouldn't happen due to validation, but just in case
                unknown_msg = MessageFormatter.format_error(f"Unknown message type: {message_type}", datetime.now())
                await manager.send_personal_message(json.dumps(unknown_msg), client_id)

    except WebSocketDisconnect:
        manager.disconnect(client_id)
        logger.info(f"Client {client_id} disconnected from WebSocket")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "backend.rag_api:app",
        host=config.app_host,
        port=config.app_port,
        reload=config.debug
    )