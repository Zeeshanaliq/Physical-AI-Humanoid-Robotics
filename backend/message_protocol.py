from typing import Dict, Any, Optional
from datetime import datetime
import json


class MessageValidator:
    """Validates message formats and content for the RAG chatbot"""

    @staticmethod
    def validate_message_format(message_data: Dict[str, Any]) -> tuple[bool, str]:
        """
        Validate the format of an incoming message

        Args:
            message_data: The message data to validate

        Returns:
            Tuple of (is_valid, error_message)
        """
        # Check if required fields exist
        if "type" not in message_data:
            return False, "Message type is required"

        message_type = message_data["type"]

        # Validate based on message type
        if message_type == "query":
            return MessageValidator._validate_query_message(message_data)
        elif message_type == "ping":
            return True, ""  # Ping message is valid if type is present
        elif message_type == "get_history":
            return True, ""  # Get history message is valid if type is present
        elif message_type in ["response", "typing", "error", "history", "pong"]:
            # These are server-generated message types, but validate if they come from client
            return True, ""
        else:
            return False, f"Unknown message type: {message_type}"

    @staticmethod
    def _validate_query_message(message_data: Dict[str, Any]) -> tuple[bool, str]:
        """Validate query message format"""
        if "content" not in message_data:
            return False, "Query message must have content field"

        content = message_data["content"]
        if not isinstance(content, dict):
            return False, "Query message content must be a dictionary"

        # Check for required query fields
        if "query" not in content:
            return False, "Query message content must have 'query' field"

        query = content["query"]
        if not isinstance(query, str) or len(query.strip()) == 0:
            return False, "Query field must be a non-empty string"

        # Validate optional fields
        if "max_results" in content:
            max_results = content["max_results"]
            if not isinstance(max_results, int) or max_results <= 0:
                return False, "max_results must be a positive integer"

        if "similarity_threshold" in content:
            threshold = content["similarity_threshold"]
            if not isinstance(threshold, (int, float)) or threshold < 0 or threshold > 1:
                return False, "similarity_threshold must be a number between 0 and 1"

        return True, ""

    @staticmethod
    def validate_json_format(json_str: str) -> tuple[bool, str, Optional[Dict[str, Any]]]:
        """
        Validate if a string is valid JSON and parse it

        Args:
            json_str: The JSON string to validate

        Returns:
            Tuple of (is_valid, error_message, parsed_data)
        """
        try:
            parsed_data = json.loads(json_str)
            if not isinstance(parsed_data, dict):
                return False, "JSON must be an object", None
            return True, "", parsed_data
        except json.JSONDecodeError as e:
            return False, f"Invalid JSON format: {str(e)}", None


class MessageFormatter:
    """Formats messages according to the defined protocol"""

    @staticmethod
    def format_query_response(query: str, answer: str, retrieved_content_count: int, timestamp: datetime) -> Dict[str, Any]:
        """Format a response to a query"""
        return {
            "type": "response",
            "content": {
                "query": query,
                "answer": answer,
                "retrieved_content_count": retrieved_content_count,
                "timestamp": timestamp.isoformat()
            },
            "timestamp": timestamp.isoformat()
        }

    @staticmethod
    def format_typing_indicator(message: str, timestamp: datetime) -> Dict[str, Any]:
        """Format a typing indicator message"""
        return {
            "type": "typing",
            "content": message,
            "timestamp": timestamp.isoformat()
        }

    @staticmethod
    def format_error(message: str, timestamp: datetime) -> Dict[str, Any]:
        """Format an error message"""
        return {
            "type": "error",
            "content": message,
            "timestamp": timestamp.isoformat()
        }

    @staticmethod
    def format_pong(timestamp: datetime) -> Dict[str, Any]:
        """Format a pong response to a ping"""
        return {
            "type": "pong",
            "content": "pong",
            "timestamp": timestamp.isoformat()
        }

    @staticmethod
    def format_history(history: list, timestamp: datetime) -> Dict[str, Any]:
        """Format a history response"""
        return {
            "type": "history",
            "content": history,
            "timestamp": timestamp.isoformat()
        }