# RAG Chatbot Retrieval and Pipeline Testing System

This directory contains the testing infrastructure for the RAG Chatbot system, designed to validate that embeddings stored in Qdrant can be retrieved accurately and match the original content.

## Overview

The testing system provides comprehensive validation of the RAG retrieval pipeline through multiple layers of testing:

- **Retrieval Testing**: Validates that embeddings can be retrieved from Qdrant by content ID
- **Content Validation**: Ensures retrieved embeddings match original content
- **End-to-End Testing**: Tests the complete pipeline from storage to retrieval
- **Error Detection**: Identifies and reports pipeline issues
- **Performance Testing**: Benchmarks retrieval operations
- **Reporting**: Generates detailed test reports in JSON and Markdown formats

## Architecture

### Core Components

- `retrieval_tester.py`: Core retrieval testing functionality
- `pipeline_tester.py`: End-to-end pipeline testing orchestration
- `error_detection.py`: Error classification and detection
- `reporting.py`: Report generation and formatting
- `config.py`: Configuration management
- `models.py`: Data models (TestResult, ValidationError, TestRun)
- `test_runner.py`: Main test execution orchestrator

## Quick Start

### Prerequisites

1. Python 3.10+
2. Qdrant Cloud account and API credentials
3. Cohere API key
4. Existing embeddings stored in Qdrant from the content ingestion pipeline

### Environment Setup

Create a `.env` file with the following variables:

```env
QDRANT_URL=your-qdrant-cluster-url
QDRANT_API_KEY=your-qdrant-api-key
COHERE_API_KEY=your-cohere-api-key

# Optional configuration
QDRANT_COLLECTION_NAME=rag_embedding
TEST_DEFAULT_TIMEOUT=300
TEST_MAX_CONTENT=1000
TEST_BATCH_SIZE=25
TEST_RETRY_ATTEMPTS=3
TEST_RETRY_DELAY=1.0
TEST_BACKOFF_FACTOR=2.0
TEST_LOG_LEVEL=INFO
TEST_MAX_AVG_RETRIEVAL_TIME=0.1
TEST_MIN_THROUGHPUT=10.0
TEST_MIN_SUCCESS_RATE=0.95
```

### Running Tests

#### Basic Retrieval Test

```python
from backend.testing.retrieval_tester import RetrievalTester

# Initialize the tester
tester = RetrievalTester()

# Test retrieval of a specific embedding
content_id = "your-content-sha256-hash"
result = tester.run_retrieval_test_with_validation(content_id)
print(f"Test status: {result.status}")
print(f"Execution time: {result.execution_time}s")
```

#### End-to-End Pipeline Test

```python
from backend.testing.test_runner import TestRunner

# Initialize the test runner
runner = TestRunner()

# Run a complete test suite
test_run = runner.run_complete_test_suite(
    test_types=['retrieval', 'validation', 'end-to-end'],
    content_ids=['content_id_1', 'content_id_2', 'content_id_3'],
    config={'test_purpose': 'regression_test'}
)

print(f"Total tests: {test_run.total_tests}")
print(f"Passed: {test_run.passed_tests}")
print(f"Failed: {test_run.failed_tests}")
```

#### Generate Reports

```python
from backend.testing.reporting import ReportGenerator

# Initialize the reporter
reporter = ReportGenerator()

# Generate JSON report
json_report = reporter.generate_test_report(test_run, "json")

# Generate Markdown report
md_report = reporter.generate_test_report(test_run, "markdown")

# Export reports to files
json_path = reporter.export_report(test_run, "test_report.json", "json")
md_path = reporter.export_report(test_run, "test_report.md", "markdown")
```

## API Reference

### RetrievalTester

Core class for testing Qdrant retrieval operations.

#### Methods

- `retrieve_embedding(content_id: str, timeout: Optional[int] = None) -> Optional[Dict]`
  - Retrieves a specific embedding by content ID
  - Returns embedding data or None if not found

- `run_retrieval_test_with_validation(content_id: str, original_content: str = "") -> TestResult`
  - Runs a complete retrieval test with validation
  - Returns TestResult object

- `validate_content_mapping(original_content: str, retrieved_data: Dict) -> bool`
  - Validates that retrieved content matches original
  - Returns True if valid, False otherwise

### TestRunner

Main orchestrator for test execution.

#### Methods

- `run_complete_test_suite(test_types: Optional[List[str]], content_ids: Optional[List[str]], config: Optional[Dict]) -> TestRun`
  - Runs a complete test suite with specified parameters
  - Returns TestRun object with results

- `run_with_error_handling() -> TestRun`
  - Runs tests with comprehensive error handling and recovery

- `run_memory_efficient_test(content_ids: List[str]) -> List[TestResult]`
  - Processes large test datasets in memory-efficient batches

### ReportGenerator

Handles report generation and formatting.

#### Methods

- `generate_test_report(test_run: TestRun, format_type: str) -> str`
  - Generates a test report in specified format (json or markdown)

- `export_report(test_run: TestRun, output_path: str, format_type: str) -> str`
  - Exports a test report to a file

- `create_configurable_report(test_run: TestRun, detail_level: str) -> str`
  - Creates reports with configurable detail levels (summary, standard, full)

## Configuration

The system uses environment variables for configuration. See the Environment Setup section above for all available options.

### Performance Thresholds

- `TEST_MAX_AVG_RETRIEVAL_TIME`: Maximum average retrieval time (default: 0.1s)
- `TEST_MIN_THROUGHPUT`: Minimum operations per second (default: 10.0)
- `TEST_MIN_SUCCESS_RATE`: Minimum success rate (default: 0.95)

## Error Handling

The system implements comprehensive error handling:

- Connection errors with retry mechanisms
- Timeout handling for network operations
- Graceful degradation when individual tests fail
- Detailed error reporting with context
- Memory-efficient processing for large datasets

## Testing Workflow

1. **Environment Validation**: Checks required environment variables
2. **Configuration Loading**: Loads settings from environment
3. **Test Execution**: Runs specified test types
4. **Result Aggregation**: Collects and validates results
5. **Error Detection**: Identifies and classifies issues
6. **Report Generation**: Creates detailed reports

## Reports

The system generates reports in two formats:

### JSON Reports
- Detailed structured data
- Suitable for programmatic processing
- Includes all test results and metadata

### Markdown Reports
- Human-readable format
- Summary of key metrics
- Detailed breakdown of failures

## Performance Considerations

- **Batch Processing**: Large datasets processed in configurable batches
- **Memory Management**: Configurable limits on items held in memory
- **Timeout Handling**: Configurable timeouts for operations
- **Retry Mechanisms**: Automatic retries for transient failures

## Troubleshooting

### Common Issues

- **Connection Errors**: Verify QDRANT_URL and QDRANT_API_KEY are correct
- **Authentication Errors**: Check API key validity and permissions
- **Content Not Found**: Ensure content IDs exist in Qdrant
- **Performance Issues**: Adjust TEST_BATCH_SIZE for large datasets

### Logging

The system logs detailed information about test execution. Set TEST_LOG_LEVEL to control verbosity:
- `DEBUG`: Most detailed information
- `INFO`: General operational information
- `WARNING`: Warning conditions
- `ERROR`: Error conditions

## Integration Points

This testing system integrates with:
- Qdrant Cloud for embedding storage/retrieval
- Cohere API for embedding validation
- Existing content ingestion pipeline

## Contributing

For development, ensure all tests pass and follow the established patterns for error handling, logging, and configuration management.