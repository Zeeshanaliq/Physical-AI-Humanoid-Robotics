"""
Base test classes and utilities for RAG Chatbot retrieval and pipeline testing.

This module provides common functionality and base classes that will be used
across all testing modules in the system.
"""
import unittest
import logging
from typing import Any, Dict, List, Optional
from abc import ABC, abstractmethod
import uuid
from datetime import datetime


class BaseTest(unittest.TestCase):
    """
    Base test class that provides common functionality for all tests.
    """

    def setUp(self):
        """Set up test fixtures before each test method."""
        # Set up logging for test runs
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        self.logger = logging.getLogger(self.__class__.__name__)

    def tearDown(self):
        """Clean up after each test method."""
        pass


class TestResult:
    """
    Represents the outcome of an individual test performed on the retrieval pipeline.
    """

    def __init__(
        self,
        test_id: str,
        test_type: str,
        status: str,
        execution_time: float,
        content_id: str,
        qdrant_point_id: str,
        similarity_score: Optional[float] = None,
        error_details: Optional[Dict] = None,
        timestamp: Optional[datetime] = None
    ):
        """
        Initialize a TestResult instance.

        Args:
            test_id: Unique identifier for each test run
            test_type: Type of test performed (retrieval, validation, end-to-end, integrity_check)
            status: Result status (pass, fail, inconclusive, error)
            execution_time: Time taken to execute the test in seconds
            content_id: Identifier of the content being tested (SHA256 hash)
            qdrant_point_id: Qdrant-specific point ID for the embedding
            similarity_score: Cosine similarity between expected and retrieved embeddings (0.0 to 1.0)
            error_details: Structured error information if status is fail/error
            timestamp: When the test was executed
        """
        self.test_id = test_id
        self.test_type = test_type
        self.status = status
        self.similarity_score = similarity_score
        self.execution_time = execution_time
        self.content_id = content_id
        self.qdrant_point_id = qdrant_point_id
        self.error_details = error_details or {}
        self.timestamp = timestamp or datetime.utcnow()

        # Validate inputs
        self._validate()

    def _validate(self):
        """Validate the TestResult instance."""
        valid_statuses = ['pass', 'fail', 'inconclusive', 'error']
        if self.status not in valid_statuses:
            raise ValueError(f"Status must be one of {valid_statuses}")

        if self.similarity_score is not None:
            if not 0.0 <= self.similarity_score <= 1.0:
                raise ValueError("Similarity score must be between 0.0 and 1.0")

    def to_dict(self) -> Dict[str, Any]:
        """Convert the TestResult to a dictionary."""
        return {
            'test_id': self.test_id,
            'test_type': self.test_type,
            'status': self.status,
            'similarity_score': self.similarity_score,
            'execution_time': self.execution_time,
            'content_id': self.content_id,
            'qdrant_point_id': self.qdrant_point_id,
            'error_details': self.error_details,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None
        }


class ValidationError:
    """
    Represents an error detected during pipeline validation.
    """

    def __init__(
        self,
        error_id: str,
        error_type: str,
        source_content_id: str,
        severity: str,
        description: str,
        timestamp: Optional[datetime] = None,
        context: Optional[Dict] = None
    ):
        """
        Initialize a ValidationError instance.

        Args:
            error_id: Unique identifier for the error
            error_type: Classification of the error (data_mismatch, connection_failure, etc.)
            source_content_id: ID of the content being validated (SHA256 hash)
            severity: Criticality level (critical, high, medium, low)
            description: Human-readable description of the error
            timestamp: When the error occurred
            context: Additional context information about the error
        """
        self.error_id = error_id
        self.error_type = error_type
        self.source_content_id = source_content_id
        self.severity = severity
        self.description = description
        self.timestamp = timestamp or datetime.utcnow()
        self.context = context or {}

        # Validate inputs
        self._validate()

    def _validate(self):
        """Validate the ValidationError instance."""
        valid_severities = ['critical', 'high', 'medium', 'low']
        if self.severity not in valid_severities:
            raise ValueError(f"Severity must be one of {valid_severities}")

        valid_error_types = [
            'data_mismatch', 'connection_failure', 'format_invalid',
            'timeout', 'authentication_failure'
        ]
        if self.error_type not in valid_error_types:
            raise ValueError(f"Error type must be one of {valid_error_types}")

    def to_dict(self) -> Dict[str, Any]:
        """Convert the ValidationError to a dictionary."""
        return {
            'error_id': self.error_id,
            'error_type': self.error_type,
            'source_content_id': self.source_content_id,
            'severity': self.severity,
            'description': self.description,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None,
            'context': self.context
        }


class TestRun:
    """
    Represents a single execution of the testing pipeline.
    """

    def __init__(
        self,
        run_id: str,
        run_type: str,
        start_time: Optional[datetime] = None,
        status: str = 'running'
    ):
        """
        Initialize a TestRun instance.

        Args:
            run_id: Unique identifier for the test run
            run_type: Type of run (manual, scheduled, validation, regression)
            start_time: When the test run started
            status: Overall status (running, completed, failed, cancelled)
        """
        self.run_id = run_id
        self.run_type = run_type
        self.start_time = start_time or datetime.utcnow()
        self.end_time: Optional[datetime] = None
        self.status = status
        self.total_tests = 0
        self.passed_tests = 0
        self.failed_tests = 0
        self.configuration = {}
        self.test_results: List[TestResult] = []
        self.validation_errors: List[ValidationError] = []

        # Validate inputs
        self._validate()

    def _validate(self):
        """Validate the TestRun instance."""
        valid_run_types = ['manual', 'scheduled', 'validation', 'regression']
        if self.run_type not in valid_run_types:
            raise ValueError(f"Run type must be one of {valid_run_types}")

        valid_statuses = ['running', 'completed', 'failed', 'cancelled']
        if self.status not in valid_statuses:
            raise ValueError(f"Status must be one of {valid_statuses}")

    def add_test_result(self, test_result: TestResult):
        """Add a test result to this test run."""
        self.test_results.append(test_result)
        self.total_tests += 1

        if test_result.status == 'pass':
            self.passed_tests += 1
        elif test_result.status in ['fail', 'error']:
            self.failed_tests += 1

    def add_validation_error(self, validation_error: ValidationError):
        """Add a validation error to this test run."""
        self.validation_errors.append(validation_error)

    def complete(self, status: str = 'completed'):
        """Mark the test run as complete."""
        self.end_time = datetime.utcnow()
        self.status = status

    def to_dict(self) -> Dict[str, Any]:
        """Convert the TestRun to a dictionary."""
        return {
            'run_id': self.run_id,
            'run_type': self.run_type,
            'start_time': self.start_time.isoformat() if self.start_time else None,
            'end_time': self.end_time.isoformat() if self.end_time else None,
            'status': self.status,
            'total_tests': self.total_tests,
            'passed_tests': self.passed_tests,
            'failed_tests': self.failed_tests,
            'configuration': self.configuration,
            'test_results_count': len(self.test_results),
            'validation_errors_count': len(self.validation_errors)
        }


def generate_test_id() -> str:
    """Generate a unique test ID."""
    return str(uuid.uuid4())


def generate_error_id() -> str:
    """Generate a unique error ID."""
    return str(uuid.uuid4())


def generate_run_id() -> str:
    """Generate a unique run ID."""
    return str(uuid.uuid4())


class AbstractTester(ABC):
    """
    Abstract base class for all tester implementations.
    """

    @abstractmethod
    def test(self) -> List[TestResult]:
        """Execute the test and return results."""
        pass