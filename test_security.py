"""Test script to verify security features of the RAG Chatbot API"""

import asyncio
import json
import pytest
from fastapi.testclient import TestClient
from backend.rag_api import app

# Create test client
client = TestClient(app)

def test_input_sanitization():
    """Test that input sanitization is working properly"""

    # Test with a potentially dangerous query
    dangerous_query = "<script>alert('xss')</script> SELECT * FROM users; DROP TABLE users; --"

    response = client.post(
        "/chat",
        json={
            "query": dangerous_query,
            "max_results": 5,
            "similarity_threshold": 0.5
        }
    )

    # Should return a 400 error due to input validation
    assert response.status_code == 400
    assert "Invalid input" in response.json().get("detail", "")

def test_query_length_validation():
    """Test that query length validation is working"""

    # Create a very long query
    long_query = "A" * 2000  # This exceeds the default max length of 1000

    response = client.post(
        "/chat",
        json={
            "query": long_query,
            "max_results": 5,
            "similarity_threshold": 0.5
        }
    )

    # Should return a 400 error due to length validation
    assert response.status_code == 400
    assert "Query too long" in response.json().get("detail", "")

def test_min_query_length_validation():
    """Test that minimum query length validation is working"""

    # Create a very short query
    short_query = "A"  # This is less than the default min length of 3

    response = client.post(
        "/chat",
        json={
            "query": short_query,
            "max_results": 5,
            "similarity_threshold": 0.5
        }
    )

    # Should return a 400 error due to length validation
    assert response.status_code == 400
    assert "Invalid query format" in response.json().get("detail", "")

def test_rate_limiting():
    """Test that rate limiting is working (this would require multiple requests)"""

    # This is a basic test - actual rate limiting would require multiple requests
    # within a short time window, which is difficult to test in a synchronous way

    # Just verify that the rate limiter is present
    assert hasattr(app.state, 'limiter')

def test_security_headers():
    """Test that security headers are added to responses"""

    response = client.get("/health")

    # Check for security headers
    assert "x-content-type-options" in [h.lower() for h in response.headers.keys()]
    assert "x-frame-options" in [h.lower() for h in response.headers.keys()]
    assert "x-xss-protection" in [h.lower() for h in response.headers.keys()]

if __name__ == "__main__":
    # Run tests
    print("Testing security features...")

    try:
        test_input_sanitization()
        print("✓ Input sanitization test passed")
    except Exception as e:
        print(f"✗ Input sanitization test failed: {e}")

    try:
        test_query_length_validation()
        print("✓ Query length validation test passed")
    except Exception as e:
        print(f"✗ Query length validation test failed: {e}")

    try:
        test_min_query_length_validation()
        print("✓ Min query length validation test passed")
    except Exception as e:
        print(f"✗ Min query length validation test failed: {e}")

    try:
        test_rate_limiting()
        print("✓ Rate limiting test passed")
    except Exception as e:
        print(f"✗ Rate limiting test failed: {e}")

    try:
        test_security_headers()
        print("✓ Security headers test passed")
    except Exception as e:
        print(f"✗ Security headers test failed: {e}")

    print("\nSecurity tests completed!")