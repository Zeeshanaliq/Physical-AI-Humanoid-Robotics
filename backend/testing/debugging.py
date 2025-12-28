"""
Debugging tools for the RAG Chatbot retrieval and pipeline testing system.

This module provides functionality to help identify root causes of issues.
"""
import traceback
import sys
import os
from datetime import datetime
from typing import Dict, List, Any, Optional
import logging
import json
import pprint

from .models import TestResult, ValidationError, TestRun
from .logging_config import get_logger


class DebuggingTools:
    """
    T041: Create debugging tools with detailed error information.
    Implements the requirement from User Story 3 - Detect and Report Pipeline Errors.
    """

    def __init__(self):
        self.logger = get_logger('error_detection')

    def generate_debug_report(self, test_result: TestResult) -> Dict[str, Any]:
        """
        Generate a detailed debug report for a test result.

        Args:
            test_result: The test result to debug

        Returns:
            Dictionary containing detailed debug information
        """
        debug_info = {
            "test_result_id": test_result.test_id,
            "test_type": test_result.test_type,
            "status": test_result.status,
            "content_id": test_result.content_id,
            "qdrant_point_id": test_result.qdrant_point_id,
            "execution_time": test_result.execution_time,
            "timestamp": test_result.timestamp.isoformat(),
            "similarity_score": test_result.similarity_score,
            "error_details": test_result.error_details,
            "analysis": self._analyze_test_result(test_result)
        }

        return debug_info

    def _analyze_test_result(self, test_result: TestResult) -> Dict[str, Any]:
        """
        Analyze a test result to identify potential issues.

        Args:
            test_result: The test result to analyze

        Returns:
            Analysis results
        """
        analysis = {
            "status_analysis": self._analyze_status(test_result.status),
            "timing_analysis": self._analyze_timing(test_result.execution_time),
            "error_analysis": self._analyze_errors(test_result.error_details),
            "recommendations": []
        }

        # Add recommendations based on the analysis
        if test_result.status == "fail":
            analysis["recommendations"].append("Check the content ID exists in Qdrant")
            analysis["recommendations"].append("Verify the metadata structure")
        elif test_result.status == "error":
            analysis["recommendations"].append("Review error details for connection issues")
            analysis["recommendations"].append("Check API credentials and permissions")
        elif test_result.execution_time > 1.0:  # More than 1 second
            analysis["recommendations"].append("Investigate performance issues")
            analysis["recommendations"].append("Consider connection pooling or caching")

        return analysis

    def _analyze_status(self, status: str) -> str:
        """
        Analyze the status to provide context.

        Args:
            status: The test status

        Returns:
            Status analysis string
        """
        status_meanings = {
            "pass": "Test completed successfully",
            "fail": "Test failed due to validation issues",
            "error": "Test encountered an execution error",
            "inconclusive": "Test results are inconclusive"
        }

        return status_meanings.get(status, "Unknown status")

    def _analyze_timing(self, execution_time: float) -> Dict[str, Any]:
        """
        Analyze the execution timing.

        Args:
            execution_time: The execution time in seconds

        Returns:
            Timing analysis
        """
        performance_categories = {
            "fast": {"threshold": 0.1, "description": "Very fast execution"},
            "normal": {"threshold": 0.5, "description": "Normal execution time"},
            "slow": {"threshold": 1.0, "description": "Slow execution time"},
            "very_slow": {"threshold": float('inf'), "description": "Very slow execution time"}
        }

        category = "fast"
        for cat, details in performance_categories.items():
            if execution_time <= details["threshold"]:
                category = cat
                break

        return {
            "execution_time": execution_time,
            "category": category,
            "description": performance_categories[category]["description"],
            "is_performance_issue": category in ["slow", "very_slow"]
        }

    def _analyze_errors(self, error_details: Optional[Dict]) -> Dict[str, Any]:
        """
        Analyze error details if present.

        Args:
            error_details: Error details dictionary

        Returns:
            Error analysis
        """
        if not error_details:
            return {"has_errors": False, "analysis": "No errors detected"}

        analysis = {"has_errors": True, "error_type": "unknown", "suggestions": []}

        error_str = str(error_details.get("error", "")).lower()

        if "connection" in error_str or "connect" in error_str:
            analysis["error_type"] = "connection"
            analysis["suggestions"] = [
                "Check network connectivity",
                "Verify Qdrant URL and API key",
                "Check if Qdrant service is running"
            ]
        elif "auth" in error_str or "credential" in error_str:
            analysis["error_type"] = "authentication"
            analysis["suggestions"] = [
                "Verify API credentials",
                "Check permissions for the API key",
                "Ensure credentials haven't expired"
            ]
        elif "timeout" in error_str:
            analysis["error_type"] = "timeout"
            analysis["suggestions"] = [
                "Increase timeout values",
                "Check network latency",
                "Verify Qdrant performance"
            ]
        else:
            analysis["error_type"] = "other"
            analysis["suggestions"] = [
                "Review the full error details",
                "Check system resources",
                "Verify input data format"
            ]

        return analysis

    def debug_validation_error(self, validation_error: ValidationError) -> Dict[str, Any]:
        """
        Generate debug information for a validation error.

        Args:
            validation_error: The validation error to debug

        Returns:
            Dictionary containing debug information
        """
        debug_info = {
            "error_id": validation_error.error_id,
            "error_type": validation_error.error_type,
            "severity": validation_error.severity,
            "source_content_id": validation_error.source_content_id,
            "description": validation_error.description,
            "timestamp": validation_error.timestamp.isoformat(),
            "context": validation_error.context,
            "debug_analysis": self._analyze_validation_error(validation_error)
        }

        return debug_info

    def _analyze_validation_error(self, validation_error: ValidationError) -> Dict[str, Any]:
        """
        Analyze a validation error to provide debugging insights.

        Args:
            validation_error: The validation error to analyze

        Returns:
            Analysis results
        """
        analysis = {
            "severity_impact": self._analyze_severity_impact(validation_error.severity),
            "error_category": self._categorize_error(validation_error.error_type),
            "root_cause_hypotheses": self._generate_root_causes(validation_error),
            "fix_recommendations": self._generate_fix_recommendations(validation_error)
        }

        return analysis

    def _analyze_severity_impact(self, severity: str) -> str:
        """
        Analyze the impact of an error severity level.

        Args:
            severity: The severity level

        Returns:
            Impact description
        """
        impact_mapping = {
            "critical": "Critical impact - system may be non-functional",
            "high": "High impact - major functionality affected",
            "medium": "Medium impact - some functionality affected",
            "low": "Low impact - minor issue, system still functional"
        }

        return impact_mapping.get(severity, "Unknown severity impact")

    def _categorize_error(self, error_type: str) -> str:
        """
        Categorize an error type.

        Args:
            error_type: The error type

        Returns:
            Error category
        """
        categories = {
            "data_mismatch": "Data Integrity",
            "connection_failure": "Connectivity",
            "format_invalid": "Data Format",
            "timeout": "Performance",
            "authentication_failure": "Security/Authentication",
            "pipeline_error": "Pipeline Logic",
            "execution_error": "Execution Environment"
        }

        return categories.get(error_type, "Uncategorized")

    def _generate_root_causes(self, validation_error: ValidationError) -> List[str]:
        """
        Generate potential root causes for a validation error.

        Args:
            validation_error: The validation error to analyze

        Returns:
            List of potential root causes
        """
        causes = []

        error_type = validation_error.error_type
        error_desc = validation_error.description.lower()

        if error_type == "data_mismatch":
            causes = [
                "Data transformation process modified the content unexpectedly",
                "Storage/retrieval process altered the data format",
                "Version mismatch between storage and retrieval components"
            ]
        elif error_type == "connection_failure":
            causes = [
                "Network connectivity issues",
                "Qdrant service is down or overloaded",
                "Incorrect connection parameters (URL, API key)",
                "Firewall blocking the connection"
            ]
        elif error_type == "format_invalid":
            causes = [
                "Input data doesn't match expected schema",
                "Data serialization/deserialization issues",
                "Encoding problems"
            ]
        elif error_type == "timeout":
            causes = [
                "System is overloaded",
                "Network latency issues",
                "Qdrant performance degradation",
                "Insufficient timeout values configured"
            ]
        elif error_type == "authentication_failure":
            causes = [
                "Invalid or expired API credentials",
                "Insufficient permissions for the API key",
                "Authentication service issues"
            ]
        else:
            causes = ["Unknown error type - investigate further"]

        return causes

    def _generate_fix_recommendations(self, validation_error: ValidationError) -> List[str]:
        """
        Generate fix recommendations for a validation error.

        Args:
            validation_error: The validation error to analyze

        Returns:
            List of fix recommendations
        """
        recommendations = []

        error_type = validation_error.error_type

        if error_type == "data_mismatch":
            recommendations = [
                "Verify the data transformation logic",
                "Check the storage and retrieval processes for consistency",
                "Implement data validation checkpoints"
            ]
        elif error_type == "connection_failure":
            recommendations = [
                "Verify network connectivity",
                "Check Qdrant service status",
                "Validate connection parameters",
                "Implement retry logic with exponential backoff"
            ]
        elif error_type == "format_invalid":
            recommendations = [
                "Validate input data against expected schema",
                "Implement proper data serialization/deserialization",
                "Add input validation at system boundaries"
            ]
        elif error_type == "timeout":
            recommendations = [
                "Increase timeout values appropriately",
                "Optimize query performance",
                "Implement connection pooling",
                "Consider caching frequently accessed data"
            ]
        elif error_type == "authentication_failure":
            recommendations = [
                "Verify API credentials are correct and current",
                "Check API key permissions",
                "Implement secure credential management"
            ]
        else:
            recommendations = [
                "Review error details for specific information",
                "Check system logs for additional context",
                "Consider implementing additional error handling"
            ]

        return recommendations

    def create_debug_summary(self, test_run: TestRun) -> str:
        """
        Create a human-readable debug summary for a test run.

        Args:
            test_run: The test run to summarize

        Returns:
            Debug summary string
        """
        summary_parts = [
            f"Debug Summary for Test Run: {test_run.run_id}",
            f"Run Type: {test_run.run_type}",
            f"Start Time: {test_run.start_time}",
            f"Status: {test_run.status}",
            f"Total Tests: {test_run.total_tests}",
            f"Passed: {test_run.passed_tests}",
            f"Failed: {test_run.failed_tests}",
            ""
        ]

        if test_run.validation_errors:
            summary_parts.append("Validation Errors Found:")
            for error in test_run.validation_errors[:5]:  # Show first 5 errors
                summary_parts.append(f"  - {error.error_type} ({error.severity}): {error.description}")
            if len(test_run.validation_errors) > 5:
                summary_parts.append(f"  ... and {len(test_run.validation_errors) - 5} more")
            summary_parts.append("")

        if test_run.test_results:
            slow_tests = [r for r in test_run.test_results if r.execution_time > 1.0]
            if slow_tests:
                summary_parts.append(f"Slow Tests (>1s): {len(slow_tests)}")
                for test in slow_tests[:3]:  # Show first 3 slow tests
                    summary_parts.append(f"  - {test.test_type}: {test.execution_time:.2f}s")
                if len(slow_tests) > 3:
                    summary_parts.append(f"  ... and {len(slow_tests) - 3} more")
                summary_parts.append("")

        summary_parts.append(f"Generated: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC')}")

        return "\n".join(summary_parts)

    def export_debug_info(self, debug_data: Dict[str, Any], output_path: str) -> str:
        """
        Export debug information to a file.

        Args:
            debug_data: The debug data to export
            output_path: Path where to save the debug information

        Returns:
            Path to the saved file
        """
        # Ensure the output directory exists
        output_dir = os.path.dirname(output_path)
        if output_dir:
            os.makedirs(output_dir, exist_ok=True)

        # Add appropriate file extension if not present
        if not output_path.endswith('.json'):
            output_path += '.json'

        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(debug_data, f, indent=2, ensure_ascii=False, default=str)

        self.logger.info(f"Debug information exported to: {output_path}")
        return output_path


def debug_test_result(test_result: TestResult) -> Dict[str, Any]:
    """
    Convenience function to debug a single test result.

    Args:
        test_result: The test result to debug

    Returns:
        Debug information dictionary
    """
    debugger = DebuggingTools()
    return debugger.generate_debug_report(test_result)


def debug_validation_error(validation_error: ValidationError) -> Dict[str, Any]:
    """
    Convenience function to debug a validation error.

    Args:
        validation_error: The validation error to debug

    Returns:
        Debug information dictionary
    """
    debugger = DebuggingTools()
    return debugger.debug_validation_error(validation_error)


def print_debug_summary(test_run: TestRun) -> None:
    """
    Print a debug summary to the console.

    Args:
        test_run: The test run to summarize
    """
    debugger = DebuggingTools()
    summary = debugger.create_debug_summary(test_run)
    print(summary)


def analyze_error_traceback(error: Exception) -> Dict[str, Any]:
    """
    Analyze an exception's traceback for debugging purposes.

    Args:
        error: The exception to analyze

    Returns:
        Dictionary containing traceback analysis
    """
    tb_str = traceback.format_exception(type(error), error, error.__traceback__)

    return {
        "exception_type": type(error).__name__,
        "exception_message": str(error),
        "traceback_lines": tb_str,
        "file_locations": _extract_file_locations(tb_str),
        "potential_causes": _infer_causes(str(error))
    }


def _extract_file_locations(traceback_lines: List[str]) -> List[Dict[str, Any]]:
    """
    Extract file locations from traceback lines.

    Args:
        traceback_lines: List of traceback lines

    Returns:
        List of file location information
    """
    locations = []

    for line in traceback_lines:
        if 'File "' in line and 'line' in line:
            try:
                # Extract file path and line number
                file_part = line.split('File "')[1].split('"')[0]
                line_part = line.split('line ')[1].split(',')[0]
                locations.append({
                    "file": file_part,
                    "line": int(line_part)
                })
            except:
                continue

    return locations


def _infer_causes(error_message: str) -> List[str]:
    """
    Infer potential causes from error message.

    Args:
        error_message: The error message to analyze

    Returns:
        List of potential causes
    """
    causes = []

    error_lower = error_message.lower()

    if 'connection' in error_lower or 'connect' in error_lower:
        causes.append("Network connectivity issue")
    if 'key' in error_lower and 'not found' in error_lower:
        causes.append("Missing configuration or data")
    if 'timeout' in error_lower:
        causes.append("Operation took too long")
    if 'auth' in error_lower or 'credential' in error_lower:
        causes.append("Authentication problem")
    if 'format' in error_lower or 'invalid' in error_lower:
        causes.append("Data format issue")

    return causes or ["Unknown cause - examine error details"]