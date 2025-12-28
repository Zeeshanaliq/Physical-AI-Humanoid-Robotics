# Quickstart Guide: RAG Chatbot Retrieval and Pipeline Testing

**Feature**: RAG Chatbot: Data Retrieval and Pipeline Testing
**Created**: 2025-12-16
**Target Audience**: Developers and QA Engineers

## Overview

This guide will help you set up and run the retrieval and pipeline testing system for the RAG chatbot. The system allows you to validate that embeddings stored in Qdrant can be accurately retrieved and match the original content.

## Prerequisites

Before starting, ensure you have:

1. **Python 3.10+** installed on your system
2. **Access to Qdrant Cloud** with Free Tier credentials
3. **Cohere API key** for embedding validation
4. **Existing embeddings** stored in Qdrant from the content ingestion pipeline (spec-002)

## Setup Environment

### 1. Clone and Navigate to Backend
```bash
cd backend
```

### 2. Install Dependencies
If you haven't already installed the dependencies for the content ingestion pipeline:
```bash
pip install requests beautifulsoup4 cohere qdrant-client python-dotenv
```

### 3. Configure Environment Variables
Create a `.env` file in the backend directory with the following variables:

```env
QDRANT_API_KEY="your-qdrant-api-key"
QDRANT_URL="your-qdrant-cluster-url"
COHERE_API_KEY="your-cohere-api-key"
BOOK_SITE_URL="https://your-book-site.com"  # Optional: for reference data
```

## Running Tests

### 1. Basic Retrieval Test
To test basic embedding retrieval from Qdrant:

```python
from main import ContentIngestionPipeline

# Initialize the pipeline
pipeline = ContentIngestionPipeline()

# Test retrieval of a specific embedding (you'll need a valid content ID from your stored data)
content_id = "your-content-sha256-hash"  # Get this from your stored embeddings
try:
    # This is a simplified example - actual implementation may vary
    # The full testing system will be implemented based on this spec
    print(f"Testing retrieval for content ID: {content_id}")
    # Implementation of retrieval testing will go here
except Exception as e:
    print(f"Retrieval test failed: {e}")
```

### 2. End-to-End Pipeline Test
To run a complete end-to-end test of the retrieval pipeline:

```bash
# This command will be available once implementation is complete
cd backend
python -m testing.retrieval_test --test-type end-to-end
```

### 3. Validation Test
To validate that stored embeddings match original content:

```bash
# This command will be available once implementation is complete
cd backend
python -m testing.validation_test --validate-content-integrity
```

## Available Test Types

### Retrieval Tests
- **Individual retrieval**: Test retrieval of specific embeddings by ID
- **Batch retrieval**: Test retrieval of multiple embeddings in sequence
- **Similarity validation**: Verify embedding similarity metrics

### Pipeline Tests
- **End-to-end**: Complete pipeline validation from storage to retrieval
- **Performance**: Measure retrieval speed and throughput
- **Integrity**: Verify content hasn't been corrupted during storage/retrieval

### Error Detection Tests
- **Connection failures**: Test handling of Qdrant connection issues
- **Data inconsistencies**: Detect mismatches between stored and original content
- **Timeout scenarios**: Validate timeout handling and recovery

## Running the Complete Test Suite

Once the implementation is complete, you'll be able to run all tests:

```bash
cd backend
python -m testing.test_runner --all-tests
```

This will:
1. Execute all retrieval tests
2. Run end-to-end pipeline validation
3. Generate JSON and Markdown reports
4. Identify any errors in the pipeline

## Output Formats

### JSON Reports
```json
{
  "run_id": "uuid-string",
  "start_time": "2025-12-16T10:00:00Z",
  "end_time": "2025-12-16T10:05:00Z",
  "total_tests": 100,
  "passed_tests": 95,
  "failed_tests": 5,
  "results": [
    {
      "test_id": "uuid-string",
      "test_type": "retrieval",
      "status": "pass",
      "similarity_score": 0.85,
      "execution_time": 0.12
    }
  ]
}
```

### Markdown Reports
```markdown
# RAG Retrieval Test Report

**Run ID**: [run-id]
**Date**: 2025-12-16
**Duration**: 5 minutes

## Summary
- Total Tests: 100
- Passed: 95
- Failed: 5
- Success Rate: 95%

## Test Results
| Test Type | Count | Passed | Failed | Success Rate |
|-----------|-------|--------|--------|--------------|
| Retrieval | 50    | 48     | 2      | 96%          |
| Validation| 30    | 30     | 0      | 100%         |
| Pipeline  | 20    | 17     | 3      | 85%          |
```

## Troubleshooting

### Common Issues

1. **Qdrant Connection Errors**
   - Verify your QDRANT_URL and QDRANT_API_KEY are correct
   - Check that your Qdrant cluster is accessible
   - Ensure you're using the Free Tier limits appropriately

2. **Authentication Failures**
   - Confirm your API keys are valid and have appropriate permissions
   - Check for typos in your environment variables

3. **Content ID Mismatches**
   - Verify that you're using content IDs that exist in your Qdrant collection
   - Check that the SHA256 format matches what was stored by the ingestion pipeline

## Next Steps

1. Complete the implementation based on the technical plan
2. Run the full test suite to validate your RAG pipeline
3. Review test reports to identify and fix any pipeline errors
4. Optimize performance based on test results