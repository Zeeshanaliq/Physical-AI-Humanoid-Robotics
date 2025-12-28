"""
Validation module for the RAG Chatbot retrieval and pipeline testing system.

This module provides functionality to validate embeddings, content mapping,
and metadata integrity as specified in the plan and data model.
"""
import time
from typing import Dict, List, Optional, Tuple
from .models import TestResult, ValidationError, TestRun
from .logging_config import get_logger, log_test_result, log_validation_error


class ContentValidator:
    """
    Class for validating content integrity between original and stored/retrieved data.
    """

    def __init__(self):
        self.logger = get_logger('validation')

    def validate_content_mapping(
        self,
        original_content: str,
        content_id: str,
        retrieved_data: Dict
    ) -> List[ValidationError]:
        """
        Validate content mapping between stored and original content.

        Args:
            original_content: The original text content
            content_id: The expected content ID
            retrieved_data: The data retrieved from storage

        Returns:
            List of ValidationError objects if issues found, empty list otherwise
        """
        errors = []

        # Validate content ID matches
        retrieved_content_id = retrieved_data.get("content_id")
        if retrieved_content_id != content_id:
            error = ValidationError.create(
                error_type="data_mismatch",
                source_content_id=content_id,
                severity="high",
                description=f"Content ID mismatch: expected {content_id}, got {retrieved_content_id}",
                context={
                    "expected_content_id": content_id,
                    "actual_content_id": retrieved_content_id
                }
            )
            errors.append(error)

        # Validate that we have embedding data
        embedding = retrieved_data.get("embedding")
        if not embedding:
            error = ValidationError.create(
                error_type="data_mismatch",
                source_content_id=content_id,
                severity="high",
                description="No embedding data found in retrieved data",
                context={"content_id": content_id}
            )
            errors.append(error)

        # Validate that we have metadata
        metadata = retrieved_data.get("metadata", {})
        if not metadata:
            error = ValidationError.create(
                error_type="data_mismatch",
                source_content_id=content_id,
                severity="medium",
                description="No metadata found in retrieved data",
                context={"content_id": content_id}
            )
            errors.append(error)

        return errors

    def validate_metadata(
        self,
        expected_metadata: Dict,
        retrieved_metadata: Dict
    ) -> List[ValidationError]:
        """
        Validate metadata integrity (URL, title, section, chunk_index).

        Args:
            expected_metadata: The expected metadata values
            retrieved_metadata: The metadata retrieved from storage

        Returns:
            List of ValidationError objects if issues found, empty list otherwise
        """
        errors = []

        # Define required metadata fields
        required_fields = ["url", "title", "section", "chunk_index"]

        for field in required_fields:
            expected_value = expected_metadata.get(field)
            retrieved_value = retrieved_metadata.get(field)

            if expected_value != retrieved_value:
                severity = "high" if field in ["url", "chunk_index"] else "medium"
                error = ValidationError.create(
                    error_type="data_mismatch",
                    source_content_id=expected_metadata.get("url", "unknown"),
                    severity=severity,
                    description=f"Metadata mismatch for {field}: expected {expected_value}, got {retrieved_value}",
                    context={
                        "field": field,
                        "expected_value": expected_value,
                        "actual_value": retrieved_value
                    }
                )
                errors.append(error)

        return errors

    def calculate_similarity_score(
        self,
        original_content: str,
        retrieved_embedding: List[float],
        original_embedding: Optional[List[float]] = None
    ) -> float:
        """
        Calculate similarity score between original and retrieved embeddings.

        Args:
            original_content: The original text content (used if original_embedding not provided)
            retrieved_embedding: The embedding retrieved from storage
            original_embedding: The embedding of the original content (optional)

        Returns:
            Similarity score between 0.0 and 1.0
        """
        # If original_embedding is not provided, we can't calculate similarity directly
        # This method would typically require access to embedding generation, which is
        # handled by the retrieval_tester. For now, we'll return a placeholder.
        # In a real implementation, this would use the same embedding model to compare.
        if not original_embedding or not retrieved_embedding:
            return 0.0

        # Calculate cosine similarity
        return self._cosine_similarity(original_embedding, retrieved_embedding)

    def _cosine_similarity(self, vec1: List[float], vec2: List[float]) -> float:
        """
        Calculate cosine similarity between two vectors.

        Args:
            vec1: First vector
            vec2: Second vector

        Returns:
            Cosine similarity score between 0.0 and 1.0
        """
        if len(vec1) != len(vec2):
            self.logger.warning("Vectors have different dimensions, returning 0 similarity")
            return 0.0

        # Calculate dot product
        dot_product = sum(a * b for a, b in zip(vec1, vec2))

        # Calculate magnitudes
        magnitude1 = sum(a * a for a in vec1) ** 0.5
        magnitude2 = sum(b * b for b in vec2) ** 0.5

        # Handle zero magnitude
        if magnitude1 == 0 or magnitude2 == 0:
            return 0.0

        # Calculate cosine similarity
        similarity = dot_product / (magnitude1 * magnitude2)

        # Ensure the result is in the valid range [0, 1] due to potential floating point errors
        return max(0.0, min(1.0, similarity))


class SimilarityValidator:
    """
    Class for implementing similarity validation using cosine similarity.
    Implements the functionality specified in T015 task.
    """

    def __init__(self):
        self.logger = get_logger('validation')

    def validate_similarity(
        self,
        original_content: str,
        retrieved_content: str,
        threshold: float = 0.8
    ) -> Tuple[bool, float]:
        """
        Validate similarity between original and retrieved content using a simple approach.
        In a real implementation, this would use embedding-based similarity.

        Args:
            original_content: The original content
            retrieved_content: The retrieved content
            threshold: Minimum similarity threshold (default 0.8)

        Returns:
            Tuple of (is_similar: bool, similarity_score: float)
        """
        start_time = time.time()

        # For this implementation, we'll use a simple text similarity approach
        # In a real implementation, we would use embedding-based similarity
        similarity_score = self._text_similarity(original_content, retrieved_content)

        is_similar = similarity_score >= threshold

        execution_time = time.time() - start_time
        self.logger.info(f"Similarity validation completed in {execution_time:.3f}s, score: {similarity_score}")

        return is_similar, similarity_score

    def _text_similarity(self, text1: str, text2: str) -> float:
        """
        Calculate a simple similarity score between two texts.
        This is a simplified implementation - in practice, you'd use embedding similarity.

        Args:
            text1: First text
            text2: Second text

        Returns:
            Similarity score between 0.0 and 1.0
        """
        # Convert to lowercase and remove extra whitespace
        text1 = ' '.join(text1.lower().split())
        text2 = ' '.join(text2.lower().split())

        if not text1 and not text2:
            return 1.0  # Both empty, so identical
        if not text1 or not text2:
            return 0.0  # One empty, one not

        # Calculate similarity using a simple approach
        # Find common words
        words1 = set(text1.split())
        words2 = set(text2.split())

        if not words1 and not words2:
            return 1.0

        intersection = words1.intersection(words2)
        union = words1.union(words2)

        # Jaccard similarity
        jaccard_similarity = len(intersection) / len(union) if union else 0.0

        # Also consider length similarity
        len_similarity = min(len(text1), len(text2)) / max(len(text1), len(text2)) if text1 and text2 else 0.0

        # Weighted average of both measures
        final_similarity = 0.7 * jaccard_similarity + 0.3 * len_similarity

        return final_similarity

    def validate_embedding_similarity(
        self,
        original_embedding: List[float],
        retrieved_embedding: List[float],
        threshold: float = 0.8
    ) -> Tuple[bool, float]:
        """
        Validate similarity between two embeddings using cosine similarity.

        Args:
            original_embedding: The original embedding vector
            retrieved_embedding: The retrieved embedding vector
            threshold: Minimum similarity threshold (default 0.8)

        Returns:
            Tuple of (is_similar: bool, similarity_score: float)
        """
        start_time = time.time()

        similarity_score = self._cosine_similarity(original_embedding, retrieved_embedding)
        is_similar = similarity_score >= threshold

        execution_time = time.time() - start_time
        self.logger.info(f"Embedding similarity validation completed in {execution_time:.3f}s, score: {similarity_score}")

        return is_similar, similarity_score

    def _cosine_similarity(self, vec1: List[float], vec2: List[float]) -> float:
        """
        Calculate cosine similarity between two vectors.

        Args:
            vec1: First vector
            vec2: Second vector

        Returns:
            Cosine similarity score between 0.0 and 1.0
        """
        if len(vec1) != len(vec2):
            self.logger.warning("Vectors have different dimensions, returning 0 similarity")
            return 0.0

        # Calculate dot product
        dot_product = sum(a * b for a, b in zip(vec1, vec2))

        # Calculate magnitudes
        magnitude1 = sum(a * a for a in vec1) ** 0.5
        magnitude2 = sum(b * b for b in vec2) ** 0.5

        # Handle zero magnitude
        if magnitude1 == 0 or magnitude2 == 0:
            return 0.0

        # Calculate cosine similarity
        similarity = dot_product / (magnitude1 * magnitude2)

        # Ensure the result is in the valid range [0, 1] due to potential floating point errors
        return max(0.0, min(1.0, similarity))


def run_content_integrity_validation(
    original_content: str,
    content_id: str,
    retrieved_data: Dict
) -> List[ValidationError]:
    """
    Run comprehensive content integrity validation.

    Args:
        original_content: The original text content
        content_id: The expected content ID
        retrieved_data: The data retrieved from storage

    Returns:
        List of ValidationError objects if issues found, empty list otherwise
    """
    validator = ContentValidator()
    errors = []

    # Validate content mapping
    errors.extend(
        validator.validate_content_mapping(
            original_content,
            content_id,
            retrieved_data
        )
    )

    return errors


def validate_similarity_with_threshold(
    original_content: str,
    retrieved_content: str,
    threshold: float = 0.8
) -> TestResult:
    """
    Validate similarity between original and retrieved content with a test result.

    Args:
        original_content: The original content
        retrieved_content: The retrieved content
        threshold: Minimum similarity threshold (default 0.8)

    Returns:
        TestResult object
    """
    start_time = time.time()
    validator = SimilarityValidator()

    is_similar, similarity_score = validator.validate_similarity(
        original_content,
        retrieved_content,
        threshold
    )

    status = "pass" if is_similar else "fail"
    execution_time = time.time() - start_time

    # For this test, we'll use a placeholder content ID
    content_id = "validation_test"
    qdrant_point_id = content_id

    test_result = TestResult.create(
        test_type="similarity_validation",
        status=status,
        execution_time=execution_time,
        content_id=content_id,
        qdrant_point_id=qdrant_point_id,
        similarity_score=similarity_score
    )

    # Log the result
    log_test_result(test_result.to_dict())

    return test_result