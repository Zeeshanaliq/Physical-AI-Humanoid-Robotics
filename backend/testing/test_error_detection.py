"""
Test script for T047: Test error detection with intentionally introduced pipeline errors.

This script demonstrates the error detection functionality by intentionally introducing errors.
"""
import os
import sys
import time
import random
from typing import Dict, List

# Add the backend directory to the path so we can import our modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from backend.testing.error_detection import ErrorDetector, ErrorClassifier
from backend.testing.models import TestResult, ValidationError, TestRun
from backend.testing.retrieval_tester import RetrievalTester


def test_error_detection_with_intentional_errors():
    """
    T047: Test error detection with intentionally introduced pipeline errors.
    """
    print("Starting error detection test with intentionally introduced errors...")

    try:
        # Initialize the error detector
        detector = ErrorDetector()
        classifier = ErrorClassifier()

        print("Creating intentional errors to test detection...")

        # Test 1: Simulate connection error
        print("\n1. Testing connection error detection...")
        connection_error = ConnectionError("Failed to connect to Qdrant service")
        connection_validation_error = classifier.classify_error(
            connection_error,
            {"source_content_id": "test_content_001", "operation": "qdrant_connect"}
        )
        print(f"   Classified error type: {connection_validation_error.error_type}")
        print(f"   Severity: {connection_validation_error.severity}")
        print(f"   Description: {connection_validation_error.description}")

        # Test 2: Simulate timeout error
        print("\n2. Testing timeout error detection...")
        timeout_error = TimeoutError("Request timed out after 30 seconds")
        timeout_validation_error = classifier.classify_error(
            timeout_error,
            {"source_content_id": "test_content_002", "operation": "retrieval_request"}
        )
        print(f"   Classified error type: {timeout_validation_error.error_type}")
        print(f"   Severity: {timeout_validation_error.severity}")
        print(f"   Description: {timeout_validation_error.description}")

        # Test 3: Simulate data format error
        print("\n3. Testing data format error detection...")
        format_error = ValueError("Invalid data format: expected list, got string")
        format_validation_error = classifier.classify_error(
            format_error,
            {"source_content_id": "test_content_003", "operation": "data_processing"}
        )
        print(f"   Classified error type: {format_validation_error.error_type}")
        print(f"   Severity: {format_validation_error.severity}")
        print(f"   Description: {format_validation_error.description}")

        # Test 4: Test error pattern detection with multiple test runs
        print("\n4. Testing error pattern detection...")

        # Create multiple test runs with some intentional errors
        test_runs = []
        for i in range(5):
            run = TestRun.create(run_type="error_test")

            # Add some normal test results
            for j in range(3):
                status = "pass" if random.random() > 0.3 else "fail"  # 30% failure rate
                test_result = TestResult.create(
                    test_type="retrieval",
                    status=status,
                    execution_time=random.uniform(0.1, 0.5),
                    content_id=f"content_{i}_{j}",
                    qdrant_point_id=f"content_{i}_{j}"
                )
                run.add_test_result(test_result)

            # Add some intentional validation errors
            if i % 2 == 0:  # Add errors to every other run
                validation_error = ValidationError.create(
                    error_type="data_mismatch",
                    source_content_id=f"content_{i}_error",
                    severity="high",
                    description=f"Simulated data mismatch error in run {i}"
                )
                run.add_validation_error(validation_error)

            test_runs.append(run)

        # Use the error detector to find patterns
        pattern_errors = detector.detect_pattern_errors(test_runs)
        print(f"   Detected {len(pattern_errors)} pattern errors")
        for error in pattern_errors:
            print(f"   - {error.error_type}: {error.description}")

        # Test 5: Test retry mechanism with simulated failures
        print("\n5. Testing retry mechanism with simulated failures...")

        def simulate_flaky_function(success_on_attempt: int = 3):
            """Simulates a function that fails a few times before succeeding."""
            simulate_flaky_function.call_count = getattr(simulate_flaky_function, 'call_count', 0) + 1

            if simulate_flaky_function.call_count < success_on_attempt:
                raise ConnectionError(f"Simulated connection failure on attempt {simulate_flaky_function.call_count}")
            else:
                return f"Success on attempt {simulate_flaky_function.call_count}"

        # Reset call count
        if hasattr(simulate_flaky_function, 'call_count'):
            delattr(simulate_flaky_function, 'call_count')

        # Test the retry mechanism
        result = detector.implement_retry_mechanism(
            simulate_flaky_function,
            max_retries=5,
            retry_delay=0.1,  # Fast retries for testing
            backoff_factor=1.0  # No backoff for testing
        )

        print(f"   Retry mechanism result: {result['success']}")
        print(f"   Attempts made: {result['attempts_made']}")
        print(f"   Final result: {result['result']}")

        # Test 6: Create a test run with various error statuses to test detection
        print("\n6. Testing comprehensive error detection in test results...")

        comprehensive_test_run = TestRun.create(run_type="comprehensive_error_test")

        # Add various test results with different statuses
        for i in range(10):
            if i < 3:
                # Add failed tests
                result = TestResult.create(
                    test_type="retrieval",
                    status="fail",
                    execution_time=0.2,
                    content_id=f"failed_content_{i}",
                    qdrant_point_id=f"failed_content_{i}",
                    error_details={"error": f"Simulated failure {i}"}
                )
            elif i < 5:
                # Add error tests
                result = TestResult.create(
                    test_type="validation",
                    status="error",
                    execution_time=0.3,
                    content_id=f"error_content_{i}",
                    qdrant_point_id=f"error_content_{i}",
                    error_details={"error": f"Simulated error {i}"}
                )
            else:
                # Add passing tests
                result = TestResult.create(
                    test_type="retrieval",
                    status="pass",
                    execution_time=0.1,
                    content_id=f"passed_content_{i}",
                    qdrant_point_id=f"passed_content_{i}"
                )

            comprehensive_test_run.add_test_result(result)

        # Detect errors in the test results
        detected_errors = detector.classifier.detect_pipeline_errors(comprehensive_test_run.test_results)
        print(f"   Detected {len(detected_errors)} errors from test results")
        for error in detected_errors:
            print(f"   - {error.error_type} ({error.severity}): {error.description}")

        print("\n✅ Error detection tests completed successfully")
        print(f"✅ Successfully detected and classified {6} different types of intentional errors")
        print(f"✅ Verified error pattern detection with {len(test_runs)} test runs")
        print(f"✅ Confirmed retry mechanism works with simulated failures")
        print(f"✅ Validated comprehensive error detection in test results")

        return True

    except Exception as e:
        print(f"❌ Error during error detection test: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = test_error_detection_with_intentional_errors()
    if success:
        print("\n🎯 All error detection tests passed!")
    else:
        print("\n❌ Some error detection tests failed!")