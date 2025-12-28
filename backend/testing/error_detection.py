"""
Error detection system for the RAG Chatbot retrieval and pipeline testing system.

This module provides functionality to identify, classify, and report pipeline errors.
"""
import time
import traceback
from typing import Dict, List, Optional, Callable, Any
from datetime import datetime
import logging

from .models import ValidationError, TestResult, TestRun
from .logging_config import get_logger, log_validation_error


class ErrorClassifier:
    """
    T040: Implement error detection system with classification.
    Implements the requirement from User Story 3 - Detect and Report Pipeline Errors.
    """

    def __init__(self):
        self.logger = get_logger('error_detection')

    def classify_error(self, error: Exception, context: Optional[Dict] = None) -> ValidationError:
        """
        Classify an error based on its type and context.

        Args:
            error: The exception that occurred
            context: Additional context about where the error occurred

        Returns:
            ValidationError object with appropriate classification
        """
        error_type = self._determine_error_type(error)
        severity = self._determine_severity(error_type)

        error_details = {
            "exception_type": type(error).__name__,
            "exception_message": str(error),
            "traceback": traceback.format_exc() if context is None or context.get("include_traceback", True) else None
        }

        # Add context information
        if context:
            error_details.update(context)

        return ValidationError.create(
            error_type=error_type,
            source_content_id=context.get("source_content_id", "unknown") if context else "unknown",
            severity=severity,
            description=f"{type(error).__name__}: {str(error)}",
            context=error_details
        )

    def _determine_error_type(self, error: Exception) -> str:
        """
        Determine the error type based on the exception.

        Args:
            error: The exception to classify

        Returns:
            Error type string
        """
        error_type_mapping = {
            "ConnectionError": "connection_failure",
            "requests.exceptions.ConnectionError": "connection_failure",
            "requests.exceptions.Timeout": "timeout",
            "requests.exceptions.HTTPError": "connection_failure",
            "ValueError": "format_invalid",
            "TypeError": "format_invalid",
            "KeyError": "format_invalid",
            "AttributeError": "format_invalid",
            "AuthenticationError": "authentication_failure",
            "PermissionError": "authentication_failure",
        }

        error_type = error_type_mapping.get(type(error).__name__, "unknown_error")

        # Check for more specific error types
        if "connection" in str(error).lower():
            error_type = "connection_failure"
        elif "timeout" in str(error).lower():
            error_type = "timeout"
        elif "auth" in str(error).lower() or "credential" in str(error).lower():
            error_type = "authentication_failure"
        elif "format" in str(error).lower() or "invalid" in str(error).lower():
            error_type = "format_invalid"

        return error_type

    def _determine_severity(self, error_type: str) -> str:
        """
        Determine the severity level based on error type.

        Args:
            error_type: The type of error

        Returns:
            Severity level string
        """
        severity_mapping = {
            "connection_failure": "high",
            "authentication_failure": "high",
            "timeout": "medium",
            "format_invalid": "medium",
            "data_mismatch": "high",
            "unknown_error": "medium"
        }

        return severity_mapping.get(error_type, "medium")

    def detect_pipeline_errors(self, test_results: List[TestResult]) -> List[ValidationError]:
        """
        Detect errors in a list of test results.

        Args:
            test_results: List of test results to analyze

        Returns:
            List of detected validation errors
        """
        errors = []

        for result in test_results:
            if result.status in ["fail", "error"]:
                error_type = "pipeline_error" if result.status == "fail" else "execution_error"
                severity = "high" if result.status == "error" else "medium"

                error = ValidationError.create(
                    error_type=error_type,
                    source_content_id=result.content_id,
                    severity=severity,
                    description=f"Test failed with status: {result.status}",
                    context={
                        "test_type": result.test_type,
                        "execution_time": result.execution_time,
                        "error_details": result.error_details
                    }
                )
                errors.append(error)

        return errors


class ErrorDetector:
    """
    Main error detection system that monitors pipeline execution.
    """

    def __init__(self):
        self.logger = get_logger('error_detection')
        self.classifier = ErrorClassifier()

    def monitor_function_execution(
        self,
        func: Callable,
        args: tuple = (),
        kwargs: Optional[Dict] = None,
        error_context: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """
        Monitor the execution of a function and detect errors.

        Args:
            func: Function to execute and monitor
            args: Arguments to pass to the function
            kwargs: Keyword arguments to pass to the function
            error_context: Context information for error classification

        Returns:
            Dictionary with 'result' and 'error' keys
        """
        if kwargs is None:
            kwargs = {}

        start_time = time.time()

        try:
            result = func(*args, **kwargs)
            execution_time = time.time() - start_time

            return {
                "result": result,
                "error": None,
                "execution_time": execution_time,
                "success": True
            }

        except Exception as e:
            execution_time = time.time() - start_time

            # Classify the error
            if error_context is None:
                error_context = {}
            error_context["execution_time"] = execution_time

            classified_error = self.classifier.classify_error(e, error_context)

            self.logger.error(f"Function execution error: {classified_error.description}")
            log_validation_error(classified_error.to_dict())

            return {
                "result": None,
                "error": classified_error,
                "execution_time": execution_time,
                "success": False
            }

    def detect_data_integrity_issues(
        self,
        original_data: Dict[str, Any],
        processed_data: Dict[str, Any]
    ) -> List[ValidationError]:
        """
        Detect data integrity issues by comparing original and processed data.

        Args:
            original_data: The original data
            processed_data: The processed data to compare against

        Returns:
            List of detected validation errors
        """
        errors = []

        # Compare keys
        original_keys = set(original_data.keys())
        processed_keys = set(processed_data.keys())

        missing_keys = original_keys - processed_keys
        extra_keys = processed_keys - original_keys

        if missing_keys:
            error = ValidationError.create(
                error_type="data_mismatch",
                source_content_id=original_data.get("content_id", "unknown"),
                severity="high",
                description=f"Missing keys in processed data: {missing_keys}",
                context={
                    "missing_keys": list(missing_keys),
                    "original_keys": list(original_keys),
                    "processed_keys": list(processed_keys)
                }
            )
            errors.append(error)

        if extra_keys:
            error = ValidationError.create(
                error_type="data_mismatch",
                source_content_id=original_data.get("content_id", "unknown"),
                severity="medium",
                description=f"Extra keys in processed data: {extra_keys}",
                context={
                    "extra_keys": list(extra_keys),
                    "original_keys": list(original_keys),
                    "processed_keys": list(processed_keys)
                }
            )
            errors.append(error)

        # Compare values for common keys
        common_keys = original_keys.intersection(processed_keys)
        for key in common_keys:
            orig_val = original_data[key]
            proc_val = processed_data[key]

            if orig_val != proc_val:
                severity = "high" if key in ["content_id", "url"] else "medium"
                error = ValidationError.create(
                    error_type="data_mismatch",
                    source_content_id=original_data.get("content_id", "unknown"),
                    severity=severity,
                    description=f"Value mismatch for key '{key}': original='{orig_val}', processed='{proc_val}'",
                    context={
                        "key": key,
                        "original_value": orig_val,
                        "processed_value": proc_val
                    }
                )
                errors.append(error)

        return errors

    def detect_pattern_errors(self, test_runs: List[TestRun]) -> List[ValidationError]:
        """
        T045: Create error pattern recognition for common issues.
        Implements the requirement from User Story 3.

        Args:
            test_runs: List of test runs to analyze for patterns

        Returns:
            List of validation errors for detected patterns
        """
        errors = []

        # Check for consistent failures across runs
        failure_patterns = self._analyze_failure_patterns(test_runs)

        for pattern in failure_patterns:
            error = ValidationError.create(
                error_type="pattern_error",
                source_content_id="pattern_analysis",
                severity=pattern["severity"],
                description=pattern["description"],
                context=pattern["context"]
            )
            errors.append(error)

        return errors

    def _analyze_failure_patterns(self, test_runs: List[TestRun]) -> List[Dict]:
        """
        Analyze test runs for failure patterns.

        Args:
            test_runs: List of test runs to analyze

        Returns:
            List of pattern dictionaries
        """
        patterns = []

        if not test_runs:
            return patterns

        # Calculate overall failure rate
        total_tests = sum(run.total_tests for run in test_runs)
        total_failures = sum(run.failed_tests for run in test_runs)

        if total_tests > 0:
            overall_failure_rate = total_failures / total_tests
            if overall_failure_rate > 0.5:  # More than 50% failures
                patterns.append({
                    "severity": "critical",
                    "description": f"High overall failure rate: {overall_failure_rate:.2%}",
                    "context": {
                        "total_tests": total_tests,
                        "total_failures": total_failures,
                        "failure_rate": overall_failure_rate
                    }
                })

        # Check for consistent error types across runs
        error_type_counts = {}
        for run in test_runs:
            for error in run.validation_errors:
                error_type = error.error_type
                error_type_counts[error_type] = error_type_counts.get(error_type, 0) + 1

        # Identify recurring error types
        for error_type, count in error_type_counts.items():
            if count >= len(test_runs) * 0.8:  # Present in 80% of runs
                patterns.append({
                    "severity": "high",
                    "description": f"Recurring error type '{error_type}' detected in {count}/{len(test_runs)} runs",
                    "context": {
                        "error_type": error_type,
                        "occurrence_count": count,
                        "total_runs": len(test_runs)
                    }
                })

        return patterns

    def implement_retry_mechanism(
        self,
        func: Callable,
        args: tuple = (),
        kwargs: Optional[Dict] = None,
        max_retries: int = 3,
        retry_delay: float = 1.0,
        backoff_factor: float = 2.0,
        retryable_errors: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        T044: Implement error recovery and retry mechanisms.
        Implements the requirement from User Story 3 - Detect and Report Pipeline Errors.

        Args:
            func: Function to execute with retry logic
            args: Arguments to pass to the function
            kwargs: Keyword arguments to pass to the function
            max_retries: Maximum number of retry attempts
            retry_delay: Initial delay between retries (in seconds)
            backoff_factor: Factor by which delay increases after each retry
            retryable_errors: List of error types that should trigger a retry

        Returns:
            Dictionary with 'result', 'error', 'attempts_made', and 'success' keys
        """
        if kwargs is None:
            kwargs = {}
        if retryable_errors is None:
            retryable_errors = ["connection_failure", "timeout", "unknown_error"]

        current_delay = retry_delay
        attempts = 0

        while attempts <= max_retries:
            attempts += 1
            self.logger.info(f"Attempt {attempts} of {max_retries + 1} for function execution")

            try:
                result = func(*args, **kwargs)

                # Success case
                return {
                    "result": result,
                    "error": None,
                    "attempts_made": attempts,
                    "success": True,
                    "final_attempt": attempts
                }

            except Exception as e:
                # Classify the error to determine if it's retryable
                error_context = {"attempt_number": attempts, "max_retries": max_retries}
                classified_error = self.classifier.classify_error(e, error_context)

                # Check if this error type is eligible for retry
                is_retryable = classified_error.error_type in retryable_errors

                if not is_retryable or attempts > max_retries:
                    # Not retryable or max attempts reached
                    self.logger.error(f"Function failed after {attempts} attempts: {classified_error.description}")
                    return {
                        "result": None,
                        "error": classified_error,
                        "attempts_made": attempts,
                        "success": False,
                        "final_attempt": attempts
                    }

                # Log retry attempt
                self.logger.warning(
                    f"Attempt {attempts} failed with {classified_error.error_type}, "
                    f"retrying in {current_delay}s... (Error: {classified_error.description})"
                )

                # Wait before retry (with backoff)
                time.sleep(current_delay)
                current_delay *= backoff_factor  # Exponential backoff

        # This line should not be reached, but included for completeness
        return {
            "result": None,
            "error": ValidationError.create(
                error_type="max_retries_exceeded",
                source_content_id="retry_mechanism",
                severity="high",
                description=f"Max retries ({max_retries}) exceeded"
            ),
            "attempts_made": max_retries + 1,
            "success": False,
            "final_attempt": max_retries + 1
        }


def run_error_detection_analysis(test_runs: List[TestRun]) -> List[ValidationError]:
    """
    Run comprehensive error detection analysis on test runs.

    Args:
        test_runs: List of test runs to analyze

    Returns:
        List of detected validation errors
    """
    detector = ErrorDetector()
    all_errors = []

    # Detect pattern errors
    pattern_errors = detector.detect_pattern_errors(test_runs)
    all_errors.extend(pattern_errors)

    # For each test run, detect individual errors
    for run in test_runs:
        run_errors = detector.classifier.detect_pipeline_errors(run.test_results)
        all_errors.extend(run_errors)

    return all_errors


def classify_and_log_error(error: Exception, context: Optional[Dict] = None) -> ValidationError:
    """
    Convenience function to classify and log an error.

    Args:
        error: The exception to classify
        context: Additional context about the error

    Returns:
        Classified ValidationError object
    """
    classifier = ErrorClassifier()
    validation_error = classifier.classify_error(error, context)
    log_validation_error(validation_error.to_dict())
    return validation_error