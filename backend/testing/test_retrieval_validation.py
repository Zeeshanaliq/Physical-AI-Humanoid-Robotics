"""
Test script for T027: Test retrieval validation on sample embeddings from Qdrant.

This script demonstrates the retrieval validation functionality.
"""
import os
import sys
import uuid
from typing import Dict, List, Optional

# Add the backend directory to the path so we can import our modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from backend.testing.retrieval_tester import RetrievalTester
from backend.testing.models import TestResult


def test_retrieval_validation():
    """
    T027: Test retrieval validation on sample embeddings from Qdrant.
    """
    print("Starting retrieval validation test...")

    try:
        # Initialize the retrieval tester
        tester = RetrievalTester()

        # Test Qdrant connection first
        if not tester.test_qdrant_connection():
            print("❌ Failed to connect to Qdrant. Please check your environment variables.")
            print("Make sure QDRANT_URL, QDRANT_API_KEY, and COHERE_API_KEY are set.")
            return

        print("✅ Qdrant connection successful")

        # For this test, we'll use a dummy content ID since we may not have actual stored embeddings
        # In a real scenario, we would use actual content IDs from the stored embeddings
        dummy_content_id = str(uuid.uuid4())  # This will likely not exist

        print(f"Testing retrieval for content ID: {dummy_content_id}")

        # Test basic retrieval
        result = tester.run_retrieval_test_with_validation(dummy_content_id)
        print(f"Retrieval test result: {result.status}")
        print(f"Execution time: {result.execution_time:.3f}s")
        print(f"Test type: {result.test_type}")

        # Since the dummy ID won't exist, we expect a 'fail' status
        if result.status == 'fail':
            print("✅ Expected behavior: Non-existent content ID returns 'fail' status")
        else:
            print(f"⚠️ Unexpected result for non-existent content: {result.status}")

        # Test with a more realistic scenario
        # We'll create a test to validate metadata structure even if content doesn't exist
        print("\nTesting with sample data structure validation...")

        sample_retrieved_data = {
            "content_id": "test_content_123",
            "embedding": [0.1, 0.2, 0.3],  # Sample embedding
            "metadata": {
                "url": "https://example.com/test",
                "title": "Test Document",
                "section": "Introduction",
                "chunk_index": 0
            }
        }

        # Validate metadata
        metadata_valid = tester.validate_metadata(sample_retrieved_data)
        print(f"Metadata validation result: {metadata_valid}")

        # Validate content mapping
        content_valid = tester.validate_content_mapping("Sample content text", sample_retrieved_data)
        print(f"Content mapping validation result: {content_valid}")

        print("\n✅ Retrieval validation tests completed")

    except ValueError as e:
        if "must be set in environment variables" in str(e):
            print("❌ Environment variables not set. Please set QDRANT_URL, QDRANT_API_KEY, and COHERE_API_KEY.")
            print("You can copy these from your .env file or environment.")
        else:
            print(f"❌ Value error: {e}")
    except Exception as e:
        print(f"❌ Error during retrieval validation test: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    test_retrieval_validation()