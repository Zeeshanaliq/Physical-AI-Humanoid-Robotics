# API Contracts: RAG Chatbot Retrieval and Pipeline Testing

**Feature**: RAG Chatbot: Data Retrieval and Pipeline Testing
**Created**: 2025-12-16
**Based on**: specs/003-rag-retrieval-testing/spec.md, plan.md

## Overview

This document defines the API contracts for the RAG chatbot retrieval and pipeline testing system. It specifies the interfaces, data formats, and expected behaviors for all components of the testing system.

## Public API Endpoints

### RetrievalTester Class Interface

#### retrieve_embedding(content_id: str) -> Optional[Dict]
**Purpose**: Retrieves a specific embedding from Qdrant by content ID

**Input**:
- `content_id` (string): SHA256 hash of the content to retrieve (required)
  - Format: 64-character hexadecimal string
  - Example: "a1b2c3d4e5f6789012345678901234567890abcdef1234567890abcdef123456"

**Output**:
- Success: Dictionary containing the embedding and metadata
  ```json
  {
    "content_id": "string",
    "embedding": [list of floats],
    "metadata": {
      "url": "string",
      "title": "string",
      "section": "string",
      "chunk_index": "integer"
    },
    "vector_size": "integer"
  }
  ```
- Error: null if content_id not found

**Error Conditions**:
- Returns null if content_id does not exist in Qdrant
- Raises ConnectionError if unable to connect to Qdrant
- Raises AuthenticationError if API credentials are invalid

#### validate_embedding(original_content: str, retrieved_embedding: Dict) -> TestResult
**Purpose**: Validates that a retrieved embedding matches the original content

**Input**:
- `original_content` (string): The original text content (required)
- `retrieved_embedding` (dict): The embedding data returned from retrieve_embedding (required)

**Output**:
- TestResult object as defined in data-model.md

**Error Conditions**:
- Raises ValidationError if retrieved_embedding format is invalid

#### run_end_to_end_test() -> List[TestResult]
**Purpose**: Executes complete end-to-end pipeline validation

**Input**: None

**Output**:
- List of TestResult objects as defined in data-model.md

**Error Conditions**:
- Raises PipelineError if critical failure occurs during testing

### PipelineValidator Class Interface

#### validate_content_integrity() -> List[ValidationError]
**Purpose**: Checks all stored content for integrity against original content

**Input**: None

**Output**:
- List of ValidationError objects as defined in data-model.md

**Error Conditions**:
- Raises ConnectionError if unable to connect to Qdrant

#### generate_test_report(format: str) -> str
**Purpose**: Generates a test report in specified format

**Input**:
- `format` (string): Output format, either "json" or "markdown" (required)

**Output**:
- String containing the formatted report

**Error Conditions**:
- Raises ValueError if format is not "json" or "markdown"

## Data Contracts

### TestResult Schema
```json
{
  "type": "object",
  "properties": {
    "test_id": {
      "type": "string",
      "description": "Unique identifier for each test run"
    },
    "test_type": {
      "type": "string",
      "enum": ["retrieval", "validation", "end-to-end", "integrity_check"],
      "description": "Type of test performed"
    },
    "status": {
      "type": "string",
      "enum": ["pass", "fail", "inconclusive", "error"],
      "description": "Result status"
    },
    "similarity_score": {
      "type": "number",
      "minimum": 0.0,
      "maximum": 1.0,
      "description": "Cosine similarity between expected and retrieved embeddings (optional)"
    },
    "execution_time": {
      "type": "number",
      "description": "Time taken to execute the test in seconds"
    },
    "content_id": {
      "type": "string",
      "description": "Identifier of the content being tested (SHA256 hash)"
    },
    "qdrant_point_id": {
      "type": "string",
      "description": "Qdrant-specific point ID for the embedding"
    },
    "error_details": {
      "type": "object",
      "description": "Structured error information if status is fail/error (optional)"
    },
    "timestamp": {
      "type": "string",
      "format": "date-time",
      "description": "When the test was executed"
    }
  },
  "required": ["test_id", "test_type", "status", "execution_time", "content_id", "qdrant_point_id", "timestamp"]
}
```

### ValidationError Schema
```json
{
  "type": "object",
  "properties": {
    "error_id": {
      "type": "string",
      "description": "Unique identifier for the error"
    },
    "error_type": {
      "type": "string",
      "enum": ["data_mismatch", "connection_failure", "format_invalid", "timeout", "authentication_failure"],
      "description": "Classification of the error"
    },
    "source_content_id": {
      "type": "string",
      "description": "ID of the content being validated (SHA256 hash)"
    },
    "severity": {
      "type": "string",
      "enum": ["critical", "high", "medium", "low"],
      "description": "Criticality level"
    },
    "description": {
      "type": "string",
      "description": "Human-readable description of the error"
    },
    "timestamp": {
      "type": "string",
      "format": "date-time",
      "description": "When the error occurred"
    },
    "context": {
      "type": "object",
      "description": "Additional context information about the error"
    }
  },
  "required": ["error_id", "error_type", "source_content_id", "severity", "description", "timestamp"]
}
```

## Error Contracts

### Standard Error Response Format
All errors follow this structure:
```json
{
  "error": {
    "code": "string",
    "message": "string",
    "details": "object (optional)"
  }
}
```

### Specific Error Codes
- `E001`: CONNECTION_ERROR - Unable to connect to Qdrant
- `E002`: AUTHENTICATION_ERROR - Invalid API credentials
- `E003`: CONTENT_NOT_FOUND - Requested content ID does not exist
- `E004`: VALIDATION_ERROR - Data validation failed
- `E005`: PIPELINE_ERROR - Critical failure in pipeline execution
- `E006`: TIMEOUT_ERROR - Operation exceeded time limit
- `E007`: RATE_LIMIT_EXCEEDED - Qdrant rate limit reached

## Performance Contracts

### Response Time Requirements
- `retrieve_embedding`: Must complete within 100ms under normal conditions
- `validate_embedding`: Must complete within 50ms under normal conditions
- `run_end_to_end_test`: Batch operations should process 100 items within 10 seconds

### Resource Usage Limits
- Memory usage should not exceed 512MB during normal operation
- Concurrent connection limit to Qdrant: maximum 10 connections

## Security Contracts

### Authentication
- All Qdrant operations must use the API key from environment variables
- No credentials should be logged or exposed in error messages

### Data Privacy
- Original content should not be stored in test artifacts
- Error logs should not contain sensitive content data

## Testing Contracts

### Test Coverage Requirements
- All public methods must have unit tests with 90%+ line coverage
- Integration tests must validate end-to-end functionality
- Performance tests must validate response time requirements

### Mocking Requirements
- Qdrant operations must be mockable for unit tests
- External API calls (Cohere) must be mockable for unit tests