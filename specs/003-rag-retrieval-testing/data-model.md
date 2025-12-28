# Data Model: RAG Chatbot Retrieval and Pipeline Testing

**Feature**: RAG Chatbot: Data Retrieval and Pipeline Testing
**Created**: 2025-12-16
**Based on**: specs/003-rag-retrieval-testing/spec.md, plan.md

## Entity Definitions

### TestResult
**Purpose**: Captures the outcome of individual tests performed on the retrieval pipeline

**Attributes**:
- `test_id` (string): Unique identifier for each test run, generated as UUID
- `test_type` (string): Type of test performed (retrieval, validation, end-to-end, integrity_check)
- `status` (string): Result status (pass, fail, inconclusive, error)
- `similarity_score` (float, optional): Cosine similarity between expected and retrieved embeddings (0.0 to 1.0)
- `execution_time` (float): Time taken to execute the test in seconds
- `content_id` (string): Identifier of the content being tested (SHA256 hash)
- `qdrant_point_id` (string): Qdrant-specific point ID for the embedding
- `error_details` (object, optional): Structured error information if status is fail/error
- `timestamp` (datetime): When the test was executed

**Relationships**:
- Associated with one ValidationError (if test failed)
- Belongs to one TestRun (aggregated test execution)

### ValidationError
**Purpose**: Represents errors detected during pipeline validation

**Attributes**:
- `error_id` (string): Unique identifier for the error, generated as UUID
- `error_type` (string): Classification of the error (data_mismatch, connection_failure, format_invalid, timeout, authentication_failure)
- `source_content_id` (string): ID of the content being validated (SHA256 hash)
- `severity` (string): Criticality level (critical, high, medium, low)
- `description` (string): Human-readable description of the error
- `timestamp` (datetime): When the error occurred
- `context` (object): Additional context information about the error

**Relationships**:
- Associated with one TestResult that detected the error
- May be linked to specific Qdrant point for database-related errors

### TestRun
**Purpose**: Represents a single execution of the testing pipeline

**Attributes**:
- `run_id` (string): Unique identifier for the test run, generated as UUID
- `run_type` (string): Type of run (manual, scheduled, validation, regression)
- `start_time` (datetime): When the test run started
- `end_time` (datetime): When the test run completed
- `status` (string): Overall status (running, completed, failed, cancelled)
- `total_tests` (integer): Number of individual tests executed
- `passed_tests` (integer): Number of tests that passed
- `failed_tests` (integer): Number of tests that failed
- `configuration` (object): Configuration parameters used for the run

**Relationships**:
- Contains many TestResult entities
- May contain many ValidationError entities

### ContentMapping
**Purpose**: Maintains the relationship between original content and stored embeddings

**Attributes**:
- `content_id` (string): SHA256 hash of the original content (matches Qdrant point ID)
- `original_content` (string): The original text content that was embedded
- `url` (string): Source URL of the content
- `title` (string): Title of the content
- `section` (string): Section or chapter name
- `chunk_index` (integer): Index of the chunk within the original content
- `created_at` (datetime): When this mapping was created
- `last_validated` (datetime, optional): When this mapping was last validated

**Relationships**:
- Associated with one Qdrant point via content_id
- May be referenced by multiple TestResult entities during validation

### QdrantPointInfo
**Purpose**: Metadata about stored embeddings in Qdrant for testing purposes

**Attributes**:
- `point_id` (string): The ID of the point in Qdrant (should match content_id)
- `collection_name` (string): Name of the Qdrant collection (default: "rag_embedding")
- `vector_size` (integer): Dimension of the stored vector
- `payload` (object): Metadata stored with the vector (url, title, section, chunk_index, created_at)
- `vector` (array, optional): The actual embedding vector (for validation purposes)
- `stored_at` (datetime): When the point was stored in Qdrant

**Relationships**:
- Associated with one ContentMapping via point_id
- May be referenced by multiple TestResult entities during retrieval tests

## Relationship Diagram

```
TestRun (1) ────── (Many) TestResult (1) ────── (0-1) ValidationError
    |                                          |
    |                                          └────── Error detected
    |
    └──── Contains test results

ContentMapping (1) ────── (Many) TestResult
       |                       |
       |                       └──── Validates content
       |
       └──── QdrantPointInfo (1-1)
```

## Data Flow

1. **Content Mapping Creation**: Original content is processed and stored with SHA256 ID
2. **Qdrant Storage**: Embeddings are stored in Qdrant with matching IDs
3. **Test Execution**: TestRun orchestrates multiple TestResult entities
4. **Validation**: ContentMapping is compared with QdrantPointInfo via TestResult
5. **Error Recording**: ValidationError captured when issues detected
6. **Reporting**: TestRun aggregates results for reporting

## Constraints and Validation Rules

1. **ID Consistency**: content_id in ContentMapping must match point_id in QdrantPointInfo and content_id in TestResult
2. **Similarity Threshold**: TestResult similarity_score must be between 0.0 and 1.0 if present
3. **Timestamp Validity**: All timestamps must be in ISO 8601 format
4. **Required Fields**: All non-optional attributes must be present in valid entities
5. **Test Result Status**: Status must be one of the defined values (pass, fail, inconclusive, error)
6. **Error Severity**: Severity must be one of the defined values (critical, high, medium, low)

## Indexing Strategy

1. **TestResult**: Index on test_id, content_id, and timestamp for efficient querying
2. **ValidationError**: Index on error_type, source_content_id, and timestamp
3. **TestRun**: Index on run_id and start_time for execution tracking
4. **ContentMapping**: Index on content_id for quick lookup during validation
5. **QdrantPointInfo**: Index on point_id to match with ContentMapping