from typing import List
from backend.retrieval.qdrant_client import QdrantClientWrapper
from backend.agents.openai_client import OpenAIClientWrapper
from backend.models import RetrievedContent
from backend.config import config


class ContentRetriever:
    """Class to handle content retrieval from Qdrant using OpenAI embeddings"""

    def __init__(self):
        self.qdrant_client = QdrantClientWrapper()
        self.openai_client = OpenAIClientWrapper()

    def retrieve_content(self, query: str, max_results: int = 5, similarity_threshold: float = 0.5) -> List[RetrievedContent]:
        """
        Retrieve relevant content from Qdrant based on the query

        Args:
            query: The user's query
            max_results: Maximum number of results to return
            similarity_threshold: Minimum similarity score for results

        Returns:
            List of RetrievedContent objects
        """
        try:
            # Generate embedding for the query
            query_embedding = self.openai_client.embed_text(query)

            # Search in Qdrant using the query embedding
            retrieved_content = self.qdrant_client.search_content(
                query_vector=query_embedding,
                limit=max_results
            )

            # Filter results based on similarity threshold
            filtered_content = [
                content for content in retrieved_content
                if content.similarity_score >= similarity_threshold
            ]

            # Sort by similarity score in descending order
            sorted_content = sorted(filtered_content, key=lambda x: x.similarity_score, reverse=True)

            return sorted_content

        except Exception as e:
            print(f"Error retrieving content: {str(e)}")
            raise

    def get_relevant_context(self, query: str, max_results: int = 5) -> List[str]:
        """
        Get relevant context as a list of text strings for the agent

        Args:
            query: The user's query
            max_results: Maximum number of results to return

        Returns:
            List of text strings containing relevant context
        """
        try:
            retrieved_content = self.retrieve_content(query, max_results)

            # Extract content text from retrieved content
            context_list = [content.content for content in retrieved_content]

            return context_list

        except Exception as e:
            print(f"Error getting relevant context: {str(e)}")
            raise

    def rank_results_by_similarity(self, results: List[RetrievedContent]) -> List[RetrievedContent]:
        """
        Rank results by similarity score in descending order

        Args:
            results: List of RetrievedContent objects

        Returns:
            Ranked list of RetrievedContent objects
        """
        return sorted(results, key=lambda x: x.similarity_score, reverse=True)

    def calculate_similarity_score(self, query_embedding: List[float], content_embedding: List[float]) -> float:
        """
        Calculate cosine similarity between two embeddings
        Note: This is for manual calculation, but Qdrant already provides this score

        Args:
            query_embedding: Embedding vector for the query
            content_embedding: Embedding vector for the content

        Returns:
            Similarity score between 0 and 1
        """
        # Calculate cosine similarity
        dot_product = sum(a * b for a, b in zip(query_embedding, content_embedding))
        magnitude_a = sum(a * a for a in query_embedding) ** 0.5
        magnitude_b = sum(b * b for b in content_embedding) ** 0.5

        if magnitude_a == 0 or magnitude_b == 0:
            return 0.0

        return dot_product / (magnitude_a * magnitude_b)