"""
Basic functionality test for the RAG agent system.
This test verifies that the core components work together correctly.
"""

import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add backend to path to import modules
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from backend.agents.rag_agent import RAGAgent
from backend.config import config


def test_basic_rag_functionality():
    """
    Test basic RAG functionality by processing a sample query.
    Note: This requires valid API keys and a populated Qdrant database.
    """
    print("Testing basic RAG functionality...")

    try:
        # Initialize the RAG agent
        rag_agent = RAGAgent()

        # Test query
        test_query = "What is the main topic of the book?"

        print(f"Processing query: '{test_query}'")

        # Generate response
        response = rag_agent.generate_answer_with_validation(
            query=test_query,
            max_results=3,
            similarity_threshold=0.3
        )

        print(f"Query: {response.query}")
        print(f"Answer: {response.answer[:200]}...")  # Print first 200 chars
        print(f"Retrieved content count: {len(response.retrieved_content)}")

        # Check if we got a reasonable response
        if response.answer and len(response.answer) > 10:
            print("✓ Basic functionality test passed!")
            return True
        else:
            print("✗ Basic functionality test failed - no valid response generated")
            return False

    except Exception as e:
        print(f"✗ Basic functionality test failed with error: {str(e)}")
        print("Note: This may be due to missing API keys or empty Qdrant database")
        return False


def test_component_initialization():
    """Test that all components can be initialized properly."""
    print("\nTesting component initialization...")

    try:
        # Test config loading
        print(f"✓ Config loaded: Qdrant host = {config.qdrant_host}")

        # Test RAG agent initialization
        rag_agent = RAGAgent()
        print("✓ RAG Agent initialized successfully")

        # Test that required API keys are available
        if not config.openai_api_key:
            print("⚠ Warning: OPENAI_API_KEY not set in environment")
        else:
            print("✓ OpenAI API key available")

        return True

    except Exception as e:
        print(f"✗ Component initialization failed: {str(e)}")
        return False


if __name__ == "__main__":
    print("Running basic functionality tests for RAG Agent Integration...\n")

    # Test component initialization
    init_success = test_component_initialization()

    # Test basic functionality if components are properly initialized
    if init_success:
        func_success = test_basic_rag_functionality()

        if func_success:
            print("\n✓ All tests passed!")
        else:
            print("\n⚠ Some tests failed, but this may be due to missing data or API keys")
    else:
        print("\n✗ Initialization failed, cannot run functionality tests")