


from typing import List
from datetime import datetime
from backend.agents.openai_client import OpenAIClientWrapper
from backend.retrieval.retriever import ContentRetriever
from backend.models import AgentResponse, RetrievedContent


class RAGAgent:
    """RAG (Retrieval-Augmented Generation) Agent that combines retrieved content with OpenAI"""

    def __init__(self):
        self.openai_client = OpenAIClientWrapper()
        self.retriever = ContentRetriever()

    def generate_answer(self, query: str, max_results: int = 5, similarity_threshold: float = 0.5) -> AgentResponse:
        """
        Generate an answer to the query using retrieved content and OpenAI

        Args:
            query: The user's query
            max_results: Maximum number of results to retrieve
            similarity_threshold: Minimum similarity score for retrieved content

        Returns:
            AgentResponse object containing the answer and retrieved content
        """
        try:
            # Retrieve relevant content based on the query
            retrieved_content = self.retriever.retrieve_content(
                query=query,
                max_results=max_results,
                similarity_threshold=similarity_threshold
            )

            # Extract context from retrieved content
            context_list = [content.content for content in retrieved_content]

            # Generate response using OpenAI with the context
            answer = self.openai_client.generate_response(
                prompt=query,
                context=context_list
            )

            # Create and return the response object
            response = AgentResponse(
                query=query,
                answer=answer,
                retrieved_content=retrieved_content,
                timestamp=datetime.now()
            )

            return response

        except Exception as e:
            print(f"Error generating answer: {str(e)}")
            raise

    def process_query(self, query: str, max_results: int = 5) -> AgentResponse:
        """
        Process a query and return an answer (simplified interface)

        Args:
            query: The user's query
            max_results: Maximum number of results to retrieve

        Returns:
            AgentResponse object containing the answer and retrieved content
        """
        return self.generate_answer(query=query, max_results=max_results)

    def validate_response(self, response: AgentResponse, query: str) -> bool:
        """
        Validate that the response is relevant to the query

        Args:
            response: The AgentResponse to validate
            query: The original query

        Returns:
            True if response is valid, False otherwise
        """
        # Basic validation: check if response is not empty
        if not response.answer or len(response.answer.strip()) == 0:
            return False

        # Check if the response has a reasonable length
        if len(response.answer.strip()) < 10:
            return False

        # Additional validation could be implemented here
        # For example, checking if the answer is related to the query
        return True

    def format_response(self, response: AgentResponse) -> dict:
        """
        Format the response for API output

        Args:
            response: The AgentResponse to format

        Returns:
            Dictionary with formatted response
        """
        formatted = {
            "query": response.query,
            "answer": response.answer,
            "retrieved_content_count": len(response.retrieved_content),
            "retrieved_content": [
                {
                    "id": content.id,
                    "content_snippet": content.content[:200] + "..." if len(content.content) > 200 else content.content,
                    "similarity_score": content.similarity_score,
                    "metadata": content.metadata
                }
                for content in response.retrieved_content
            ],
            "timestamp": response.timestamp.isoformat()
        }
        return formatted

    def generate_answer_with_validation(self, query: str, max_results: int = 5, similarity_threshold: float = 0.5) -> AgentResponse:
        """
        Generate an answer and validate it before returning

        Args:
            query: The user's query
            max_results: Maximum number of results to retrieve
            similarity_threshold: Minimum similarity score for retrieved content

        Returns:
            Validated AgentResponse object
        """
        # Generate the response
        response = self.generate_answer(query, max_results, similarity_threshold)

        # Validate the response
        if not self.validate_response(response, query):
            raise ValueError("Generated response failed validation")

        return response