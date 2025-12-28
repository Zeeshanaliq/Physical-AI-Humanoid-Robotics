from qdrant_client import QdrantClient
from qdrant_client.http import models
from typing import List, Dict, Any
from backend.config import config
from backend.models import RetrievedContent


class QdrantClientWrapper:
    """Wrapper class for Qdrant client with simplified methods for content retrieval"""

    def __init__(self):
        # Initialize Qdrant client based on configuration
        if config.qdrant_api_key:
            # Use HTTPS with API key for cloud instances
            self.client = QdrantClient(
                url=f"https://{config.qdrant_host}:{config.qdrant_port}",
                api_key=config.qdrant_api_key,
                https=True
            )
        else:
            # Use local instance without authentication
            self.client = QdrantClient(
                host=config.qdrant_host,
                port=config.qdrant_port
            )

        self.collection_name = config.qdrant_collection_name

    def search_content(self, query_vector: List[float], limit: int = 5) -> List[RetrievedContent]:
        """
        Search for content in the Qdrant collection based on a query vector

        Args:
            query_vector: Vector representation of the query
            limit: Maximum number of results to return

        Returns:
            List of RetrievedContent objects
        """
        try:
            # Perform search in the collection
            search_results = self.client.search(
                collection_name=self.collection_name,
                query_vector=query_vector,
                limit=limit,
                with_payload=True
            )

            # Convert search results to RetrievedContent objects
            retrieved_content = []
            for result in search_results:
                content = RetrievedContent(
                    id=str(result.id),
                    content=result.payload.get("content", ""),
                    metadata=result.payload.get("metadata", {}),
                    similarity_score=result.score
                )
                retrieved_content.append(content)

            return retrieved_content

        except Exception as e:
            # Handle any errors during search
            print(f"Error searching content in Qdrant: {str(e)}")
            raise

    def get_collection_info(self) -> Dict[str, Any]:
        """
        Get information about the collection

        Returns:
            Dictionary with collection information
        """
        try:
            collection_info = self.client.get_collection(self.collection_name)
            return {
                "name": collection_info.config.params.vectors_count,
                "vectors_count": collection_info.config.params.vectors_count,
                "indexed_vectors_count": collection_info.indexed_vectors_count
            }
        except Exception as e:
            print(f"Error getting collection info: {str(e)}")
            raise

    def health_check(self) -> bool:
        """
        Check if the Qdrant client is healthy and accessible

        Returns:
            True if healthy, False otherwise
        """
        try:
            # Try to get collection count as a basic health check
            self.client.get_collection(self.collection_name)
            return True
        except Exception:
            return False