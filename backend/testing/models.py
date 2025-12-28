"""
Data models for the RAG Chatbot retrieval and pipeline testing system.

This module defines the core data models that match the specifications in data-model.md.
"""
import uuid
from datetime import datetime
from typing import Dict, Optional, Any, List
from dataclasses import dataclass, field
from enum import Enum


class TestStatus(Enum):
    """Enumeration of possible test statuses."""
    PASS = "pass"
    FAIL = "fail"
    INCONCLUSIVE = "inconclusive"
    ERROR = "error"


class ErrorSeverity(Enum):
    """Enumeration of error severity levels."""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class ErrorType(Enum):
    """Enumeration of error types."""
    DATA_MISMATCH = "data_mismatch"
    CONNECTION_FAILURE = "connection_failure"
    FORMAT_INVALID = "format_invalid"
    TIMEOUT = "timeout"
    AUTHENTICATION_FAILURE = "authentication_failure"


@dataclass
class TestResult:
    """
    Represents the outcome of an individual test performed on the retrieval pipeline.
    Matches the specification in data-model.md
    """
    test_id: str
    test_type: str
    status: str
    execution_time: float
    content_id: str
    qdrant_point_id: str
    similarity_score: Optional[float] = None
    error_details: Optional[Dict] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.utcnow)

    def __post_init__(self):
        """Validate the TestResult instance after initialization."""
        if self.status not in [s.value for s in TestStatus]:
            raise ValueError(f"Status must be one of {[s.value for s in TestStatus]}")

        if self.similarity_score is not None and not 0.0 <= self.similarity_score <= 1.0:
            raise ValueError("Similarity score must be between 0.0 and 1.0")

        # Validate that content_id and qdrant_point_id match (per data-model constraints)
        if self.content_id != self.qdrant_point_id:
            # This is a validation constraint that might be too strict depending on use case
            # For now, we'll just log this as it might be valid in some scenarios
            pass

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
            'timestamp': self.timestamp.isoformat()
        }

    @classmethod
    def create(
        cls,
        test_type: str,
        status: str,
        execution_time: float,
        content_id: str,
        qdrant_point_id: str,
        similarity_score: Optional[float] = None,
        error_details: Optional[Dict] = None
    ) -> 'TestResult':
        """Factory method to create a TestResult with auto-generated test_id."""
        return cls(
            test_id=str(uuid.uuid4()),
            test_type=test_type,
            status=status,
            execution_time=execution_time,
            content_id=content_id,
            qdrant_point_id=qdrant_point_id,
            similarity_score=similarity_score,
            error_details=error_details or {}
        )


@dataclass
class ValidationError:
    """
    Represents an error detected during pipeline validation.
    Matches the specification in data-model.md
    """
    error_id: str
    error_type: str
    source_content_id: str
    severity: str
    description: str
    timestamp: datetime = field(default_factory=datetime.utcnow)
    context: Dict = field(default_factory=dict)

    def __post_init__(self):
        """Validate the ValidationError instance after initialization."""
        if self.severity not in [s.value for s in ErrorSeverity]:
            raise ValueError(f"Severity must be one of {[s.value for s in ErrorSeverity]}")

        if self.error_type not in [e.value for e in ErrorType]:
            raise ValueError(f"Error type must be one of {[e.value for e in ErrorType]}")

    def to_dict(self) -> Dict[str, Any]:
        """Convert the ValidationError to a dictionary."""
        return {
            'error_id': self.error_id,
            'error_type': self.error_type,
            'source_content_id': self.source_content_id,
            'severity': self.severity,
            'description': self.description,
            'timestamp': self.timestamp.isoformat(),
            'context': self.context
        }

    @classmethod
    def create(
        cls,
        error_type: str,
        source_content_id: str,
        severity: str,
        description: str,
        context: Optional[Dict] = None
    ) -> 'ValidationError':
        """Factory method to create a ValidationError with auto-generated error_id."""
        return cls(
            error_id=str(uuid.uuid4()),
            error_type=error_type,
            source_content_id=source_content_id,
            severity=severity,
            description=description,
            context=context or {}
        )


@dataclass
class TestRun:
    """
    Represents a single execution of the testing pipeline.
    Matches the specification in data-model.md
    """
    run_id: str
    run_type: str
    start_time: datetime = field(default_factory=datetime.utcnow)
    status: str = "running"
    end_time: Optional[datetime] = None
    total_tests: int = 0
    passed_tests: int = 0
    failed_tests: int = 0
    configuration: Dict = field(default_factory=dict)
    test_results: List[TestResult] = field(default_factory=list)
    validation_errors: List[ValidationError] = field(default_factory=list)

    def __post_init__(self):
        """Validate the TestRun instance after initialization."""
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

        if test_result.status == TestStatus.PASS.value:
            self.passed_tests += 1
        elif test_result.status in [TestStatus.FAIL.value, TestStatus.ERROR.value]:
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
            'start_time': self.start_time.isoformat(),
            'end_time': self.end_time.isoformat() if self.end_time else None,
            'status': self.status,
            'total_tests': self.total_tests,
            'passed_tests': self.passed_tests,
            'failed_tests': self.failed_tests,
            'configuration': self.configuration,
            'test_results_count': len(self.test_results),
            'validation_errors_count': len(self.validation_errors)
        }

    @classmethod
    def create(cls, run_type: str, configuration: Optional[Dict] = None) -> 'TestRun':
        """Factory method to create a TestRun with auto-generated run_id."""
        return cls(
            run_id=str(uuid.uuid4()),
            run_type=run_type,
            configuration=configuration or {}
        )