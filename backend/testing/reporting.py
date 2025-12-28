"""
Reporting module for the RAG Chatbot retrieval and pipeline testing system.

This module provides functionality to generate comprehensive test reports in JSON and Markdown formats.
"""
import json
import os
from datetime import datetime
from typing import List, Dict, Any, Union
from pathlib import Path
import logging

from .models import TestResult, ValidationError, TestRun
from .logging_config import get_logger


class ReportGenerator:
    """
    Class for generating comprehensive test reports in various formats.
    """

    def __init__(self):
        self.logger = get_logger('reporting')

    def generate_test_report(self, test_run: TestRun, format_type: str = "json") -> str:
        """
        T033: Add comprehensive test reporting.
        T060: Implement JSON report generation.
        T061: Implement Markdown report generation.
        Implements requirements from User Story 2 and Phase 7.

        Args:
            test_run: The TestRun object containing test results
            format_type: Output format - either "json" or "markdown"

        Returns:
            String containing the formatted report
        """
        if format_type.lower() == "json":
            return self._generate_json_report(test_run)
        elif format_type.lower() == "markdown":
            return self._generate_markdown_report(test_run)
        else:
            raise ValueError(f"Unsupported format type: {format_type}. Use 'json' or 'markdown'.")

    def _generate_json_report(self, test_run: TestRun) -> str:
        """
        Generate a JSON report from test results.

        Args:
            test_run: The TestRun object containing test results

        Returns:
            JSON string containing the report
        """
        report_data = {
            "report_metadata": {
                "generated_at": datetime.utcnow().isoformat(),
                "report_type": "test_results",
                "format_version": "1.0"
            },
            "test_run_summary": test_run.to_dict(),
            "test_results": [result.to_dict() for result in test_run.test_results],
            "validation_errors": [error.to_dict() for error in test_run.validation_errors],
            "aggregate_metrics": self._calculate_aggregate_metrics(test_run)
        }

        return json.dumps(report_data, indent=2, ensure_ascii=False)

    def _generate_markdown_report(self, test_run: TestRun) -> str:
        """
        Generate a Markdown report from test results.

        Args:
            test_run: The TestRun object containing test results

        Returns:
            Markdown string containing the report
        """
        # Calculate metrics
        metrics = self._calculate_aggregate_metrics(test_run)

        # Build the markdown report
        markdown = f"""# RAG Retrieval Test Report

**Run ID**: {test_run.run_id}
**Run Type**: {test_run.run_type}
**Start Time**: {test_run.start_time.isoformat()}
**End Time**: {test_run.end_time.isoformat() if test_run.end_time else 'N/A'}
**Duration**: {self._format_duration(test_run.start_time, test_run.end_time) if test_run.end_time else 'In Progress'}
**Status**: {test_run.status}

## Summary
- **Total Tests**: {test_run.total_tests}
- **Passed**: {test_run.passed_tests}
- **Failed**: {test_run.failed_tests}
- **Success Rate**: {metrics['success_rate']:.2%}
- **Average Execution Time**: {metrics['avg_execution_time']:.3f}s

## Test Results by Type
"""

        # Group results by test type
        results_by_type = {}
        for result in test_run.test_results:
            test_type = result.test_type
            if test_type not in results_by_type:
                results_by_type[test_type] = []
            results_by_type[test_type].append(result)

        for test_type, results in results_by_type.items():
            passed_count = sum(1 for r in results if r.status == 'pass')
            total_count = len(results)
            markdown += f"\n### {test_type.replace('_', ' ').title()} Tests\n"
            markdown += f"- Total: {total_count}\n"
            markdown += f"- Passed: {passed_count}\n"
            markdown += f"- Failed: {total_count - passed_count}\n"
            markdown += f"- Success Rate: {passed_count/total_count:.2% if total_count > 0 else 0:.2%}\n"

        # Add validation errors if any
        if test_run.validation_errors:
            markdown += f"\n## Validation Errors\n"
            markdown += f"- Total Errors: {len(test_run.validation_errors)}\n\n"

            for error in test_run.validation_errors:
                markdown += f"### Error: {error.error_type}\n"
                markdown += f"- **Severity**: {error.severity}\n"
                markdown += f"- **Source Content**: {error.source_content_id}\n"
                markdown += f"- **Description**: {error.description}\n"
                markdown += f"- **Timestamp**: {error.timestamp.isoformat()}\n\n"
        else:
            markdown += f"\n## Validation Errors\n"
            markdown += f"- Total Errors: 0\n"

        # Add detailed results if not too many
        if len(test_run.test_results) <= 50:  # Only show detailed results if not too many
            markdown += f"\n## Detailed Results\n"
            for result in test_run.test_results:
                markdown += f"- **ID**: {result.test_id}\n"
                markdown += f"  - **Type**: {result.test_type}\n"
                markdown += f"  - **Status**: {result.status}\n"
                markdown += f"  - **Content ID**: {result.content_id}\n"
                markdown += f"  - **Execution Time**: {result.execution_time:.3f}s\n"
                if result.similarity_score is not None:
                    markdown += f"  - **Similarity Score**: {result.similarity_score:.3f}\n"
                if result.error_details:
                    markdown += f"  - **Error**: {result.error_details}\n"
                markdown += "\n"

        markdown += f"\n*Report generated at {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC')}*"

        return markdown

    def _calculate_aggregate_metrics(self, test_run: TestRun) -> Dict[str, Any]:
        """
        Calculate aggregate metrics from test results.

        Args:
            test_run: The TestRun object containing test results

        Returns:
            Dictionary containing calculated metrics
        """
        if not test_run.test_results:
            return {
                "success_rate": 0.0,
                "avg_execution_time": 0.0,
                "min_execution_time": 0.0,
                "max_execution_time": 0.0,
                "total_execution_time": 0.0,
                "passed_tests": 0,
                "failed_tests": 0,
                "total_tests": 0
            }

        execution_times = [result.execution_time for result in test_run.test_results]
        passed_results = [r for r in test_run.test_results if r.status == 'pass']

        return {
            "success_rate": len(passed_results) / len(test_run.test_results),
            "avg_execution_time": sum(execution_times) / len(execution_times),
            "min_execution_time": min(execution_times),
            "max_execution_time": max(execution_times),
            "total_execution_time": sum(execution_times),
            "passed_tests": len(passed_results),
            "failed_tests": len(test_run.test_results) - len(passed_results),
            "total_tests": len(test_run.test_results)
        }

    def _format_duration(self, start_time: datetime, end_time: datetime) -> str:
        """
        Format the duration between two timestamps.

        Args:
            start_time: Start time
            end_time: End time

        Returns:
            Formatted duration string
        """
        if not end_time:
            return "In Progress"

        duration = end_time - start_time
        total_seconds = int(duration.total_seconds())
        hours = total_seconds // 3600
        minutes = (total_seconds % 3600) // 60
        seconds = total_seconds % 60

        if hours > 0:
            return f"{hours}h {minutes}m {seconds}s"
        elif minutes > 0:
            return f"{minutes}m {seconds}s"
        else:
            return f"{seconds}s"

    def export_report(self, test_run: TestRun, output_path: str, format_type: str = "json") -> str:
        """
        T063: Add export functionality for test artifacts.
        Implements the requirement from Phase 7.

        Args:
            test_run: The TestRun object containing test results
            output_path: Path where the report should be saved
            format_type: Output format - either "json" or "markdown"

        Returns:
            Path to the saved report file
        """
        report_content = self.generate_test_report(test_run, format_type)

        # Ensure the output directory exists
        output_dir = os.path.dirname(output_path)
        if output_dir:
            os.makedirs(output_dir, exist_ok=True)

        # Add appropriate file extension if not present
        if not output_path.endswith(('.json', '.md')):
            output_path += '.json' if format_type.lower() == 'json' else '.md'

        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(report_content)

        self.logger.info(f"Report exported to: {output_path}")
        return output_path

    def create_configurable_report(self, test_run: TestRun, detail_level: str = "full") -> str:
        """
        T064: Implement configurable report detail levels.
        Implements the requirement from Phase 7.

        Args:
            test_run: The TestRun object containing test results
            detail_level: Level of detail - "summary", "standard", or "full"

        Returns:
            Formatted report string
        """
        if detail_level == "summary":
            return self._generate_summary_report(test_run)
        elif detail_level == "standard":
            return self.generate_test_report(test_run, "markdown")  # Standard format
        else:  # full
            return self.generate_test_report(test_run, "json")  # Full detail in JSON

    def _generate_summary_report(self, test_run: TestRun) -> str:
        """
        Generate a summary-level report.

        Args:
            test_run: The TestRun object containing test results

        Returns:
            Summary report string
        """
        return f"""# Test Run Summary

**Run ID**: {test_run.run_id}
**Run Type**: {test_run.run_type}
**Status**: {test_run.status}
**Time**: {test_run.start_time.isoformat()} to {test_run.end_time.isoformat() if test_run.end_time else 'In Progress'}
**Tests**: {test_run.total_tests} total ({test_run.passed_tests} passed, {test_run.failed_tests} failed)
**Success Rate**: {(test_run.passed_tests/test_run.total_tests)*100:.1f% if test_run.total_tests > 0 else 0}%

*Generated: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC')}*
"""

    def create_template_based_report(self, test_run: TestRun, template_name: str = "default") -> str:
        """
        T062: Create report templates for consistent formatting.
        Implements the requirement from Phase 7.

        Args:
            test_run: The TestRun object containing test results
            template_name: Name of the template to use

        Returns:
            Formatted report string using the specified template
        """
        # Define templates
        templates = {
            "default": {
                "json": self._generate_json_report,
                "markdown": self._generate_markdown_report
            },
            "executive": {
                "json": self._generate_json_report,
                "markdown": self._generate_executive_summary
            },
            "technical": {
                "json": self._generate_json_report,
                "markdown": self._generate_technical_report
            }
        }

        # Get the appropriate template function
        format_type = "markdown"  # Default to markdown for templates
        template_func = templates.get(template_name, templates["default"]).get(format_type, self._generate_markdown_report)

        return template_func(test_run)

    def _generate_executive_summary(self, test_run: TestRun) -> str:
        """
        Generate an executive summary report.

        Args:
            test_run: The TestRun object containing test results

        Returns:
            Executive summary report string
        """
        success_rate = (test_run.passed_tests / test_run.total_tests * 100) if test_run.total_tests > 0 else 0

        return f"""# Executive Summary - RAG Pipeline Test

## Overall Results
- **Success Rate**: {success_rate:.1f}%
- **Total Tests**: {test_run.total_tests}
- **Passed**: {test_run.passed_tests}
- **Failed**: {test_run.failed_tests}
- **Status**: {test_run.status}

## Key Metrics
- **Test Run ID**: {test_run.run_id}
- **Run Type**: {test_run.run_type}
- **Duration**: {self._format_duration(test_run.start_time, test_run.end_time) if test_run.end_time else 'In Progress'}

## Conclusion
{ '✅ Pipeline performing well' if success_rate >= 95 else '⚠️ Pipeline requires attention' }

*Report generated: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC')}*
"""

    def _generate_technical_report(self, test_run: TestRun) -> str:
        """
        Generate a detailed technical report.

        Args:
            test_run: The TestRun object containing test results

        Returns:
            Technical report string
        """
        # Calculate detailed metrics
        metrics = self._calculate_aggregate_metrics(test_run)

        report = f"""# Technical Report - RAG Pipeline Test

## Test Run Information
- **ID**: {test_run.run_id}
- **Type**: {test_run.run_type}
- **Status**: {test_run.status}
- **Start Time**: {test_run.start_time.isoformat()}
- **End Time**: {test_run.end_time.isoformat() if test_run.end_time else 'In Progress'}

## Execution Metrics
- **Total Tests**: {test_run.total_tests}
- **Passed**: {test_run.passed_tests}
- **Failed**: {test_run.failed_tests}
- **Success Rate**: {metrics['success_rate']:.3f}
- **Avg Execution Time**: {metrics['avg_execution_time']:.3f}s
- **Min Execution Time**: {metrics['min_execution_time']:.3f}s
- **Max Execution Time**: {metrics['max_execution_time']:.3f}s

## Test Results by Type
"""

        # Group results by test type
        results_by_type = {}
        for result in test_run.test_results:
            test_type = result.test_type
            if test_type not in results_by_type:
                results_by_type[test_type] = []
            results_by_type[test_type].append(result)

        for test_type, results in results_by_type.items():
            passed_count = sum(1 for r in results if r.status == 'pass')
            total_count = len(results)
            report += f"\n### {test_type.replace('_', ' ').title()}\n"
            report += f"- Total: {total_count}\n"
            report += f"- Passed: {passed_count}\n"
            report += f"- Failed: {total_count - passed_count}\n"
            report += f"- Success Rate: {passed_count/total_count:.3f}\n"

        if test_run.validation_errors:
            report += f"\n## Validation Errors\n"
            for error in test_run.validation_errors:
                report += f"- **{error.error_type}** ({error.severity}): {error.description}\n"
        else:
            report += f"\n## Validation Errors\n- None detected\n"

        report += f"\n*Technical report generated: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC')}*"

        return report


class ResultAggregator:
    """
    T034: Implement test result aggregation and summary.
    Implements the requirement from User Story 2.
    """

    def __init__(self):
        self.logger = get_logger('reporting')

    def aggregate_results(self, test_runs: List[TestRun]) -> Dict[str, Any]:
        """
        Aggregate results from multiple test runs.

        Args:
            test_runs: List of TestRun objects to aggregate

        Returns:
            Dictionary containing aggregated results
        """
        if not test_runs:
            return {
                "total_runs": 0,
                "total_tests": 0,
                "total_passed": 0,
                "total_failed": 0,
                "overall_success_rate": 0.0,
                "aggregated_results": []
            }

        total_runs = len(test_runs)
        total_tests = sum(run.total_tests for run in test_runs)
        total_passed = sum(run.passed_tests for run in test_runs)
        total_failed = sum(run.failed_tests for run in test_runs)
        overall_success_rate = total_passed / total_tests if total_tests > 0 else 0.0

        # Aggregate all individual test results
        all_test_results = []
        all_validation_errors = []
        for run in test_runs:
            all_test_results.extend(run.test_results)
            all_validation_errors.extend(run.validation_errors)

        return {
            "total_runs": total_runs,
            "total_tests": total_tests,
            "total_passed": total_passed,
            "total_failed": total_failed,
            "overall_success_rate": overall_success_rate,
            "time_range": {
                "earliest_start": min(run.start_time for run in test_runs).isoformat(),
                "latest_end": max(run.end_time or run.start_time for run in test_runs).isoformat()
            },
            "run_types": list(set(run.run_type for run in test_runs)),
            "aggregated_results": [result.to_dict() for result in all_test_results],
            "aggregated_errors": [error.to_dict() for error in all_validation_errors]
        }

    def create_summary_report(self, test_runs: List[TestRun]) -> str:
        """
        Create a summary report from multiple test runs.

        Args:
            test_runs: List of TestRun objects to summarize

        Returns:
            Markdown string containing the summary report
        """
        if not test_runs:
            return "# Test Runs Summary\n\nNo test runs to summarize."

        aggregate_data = self.aggregate_results(test_runs)

        markdown = f"""# Test Runs Summary

## Overview
- **Total Test Runs**: {aggregate_data['total_runs']}
- **Total Tests Executed**: {aggregate_data['total_tests']}
- **Total Passed**: {aggregate_data['total_passed']}
- **Total Failed**: {aggregate_data['total_failed']}
- **Overall Success Rate**: {aggregate_data['overall_success_rate']:.2%}

## Time Range
- **Earliest Start**: {aggregate_data['time_range']['earliest_start']}
- **Latest End**: {aggregate_data['time_range']['latest_end']}

## Run Types
{', '.join(aggregate_data['run_types'])}

## Top Issues
"""

        # Find the most common error types
        error_counts = {}
        for error in aggregate_data['aggregated_errors']:
            error_type = error['error_type']
            error_counts[error_type] = error_counts.get(error_type, 0) + 1

        if error_counts:
            sorted_errors = sorted(error_counts.items(), key=lambda x: x[1], reverse=True)
            markdown += "\n### Most Common Errors\n"
            for error_type, count in sorted_errors[:5]:  # Top 5 errors
                markdown += f"- **{error_type}**: {count} occurrences\n"
        else:
            markdown += "\n### Errors\n- No errors detected in test runs.\n"

        markdown += f"\n*Summary generated at {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC')}*"

        return markdown

    def create_error_summary_report(self, test_runs: List[TestRun]) -> str:
        """
        T043: Add error summary and reporting.
        Implements the requirement from User Story 3 - Detect and Report Pipeline Errors.

        Args:
            test_runs: List of TestRun objects to analyze for errors

        Returns:
            Markdown string containing error summary report
        """
        if not test_runs:
            return "# Error Summary Report\n\nNo test runs to analyze for errors."

        # Aggregate all errors from all test runs
        all_errors = []
        for run in test_runs:
            all_errors.extend(run.validation_errors)

        if not all_errors:
            return "# Error Summary Report\n\nNo validation errors detected in test runs."

        # Calculate error statistics
        total_errors = len(all_errors)
        error_type_counts = {}
        severity_counts = {}
        source_counts = {}

        for error in all_errors:
            # Count error types
            error_type = error.error_type
            error_type_counts[error_type] = error_type_counts.get(error_type, 0) + 1

            # Count severities
            severity = error.severity
            severity_counts[severity] = severity_counts.get(severity, 0) + 1

            # Count sources
            source = error.source_content_id
            source_counts[source] = source_counts.get(source, 0) + 1

        # Generate the error summary report
        markdown = f"""# Error Summary Report

## Error Overview
- **Total Validation Errors**: {total_errors}
- **Unique Error Types**: {len(error_type_counts)}
- **Test Runs Analyzed**: {len(test_runs)}

## Error Distribution by Severity
"""

        for severity in ['critical', 'high', 'medium', 'low']:
            count = severity_counts.get(severity, 0)
            markdown += f"- **{severity.title()}**: {count}\n"

        markdown += f"\n## Top Error Types\n"
        sorted_error_types = sorted(error_type_counts.items(), key=lambda x: x[1], reverse=True)
        for error_type, count in sorted_error_types[:10]:  # Top 10 error types
            markdown += f"- **{error_type}**: {count} occurrences\n"

        markdown += f"\n## Affected Content (Top 10)\n"
        sorted_sources = sorted(source_counts.items(), key=lambda x: x[1], reverse=True)
        for source, count in sorted_sources[:10]:
            markdown += f"- **{source}**: {count} errors\n"

        # Add timeline analysis if we have multiple runs
        if len(test_runs) > 1:
            markdown += f"\n## Error Trend Analysis\n"
            markdown += f"- First Error: {min(error.timestamp for error in all_errors).strftime('%Y-%m-%d %H:%M:%S UTC')}\n"
            markdown += f"- Last Error: {max(error.timestamp for error in all_errors).strftime('%Y-%m-%d %H:%M:%S UTC')}\n"

        markdown += f"\n*Report generated at {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC')}*"

        return markdown

    def calculate_error_trending_metrics(self, test_runs: List[TestRun]) -> Dict[str, Any]:
        """
        T046: Add error metrics and trending analysis.
        Implements the requirement from User Story 3 - Detect and Report Pipeline Errors.

        Args:
            test_runs: List of TestRun objects to analyze

        Returns:
            Dictionary containing error metrics and trending analysis
        """
        if not test_runs:
            return {
                "total_test_runs": 0,
                "total_errors": 0,
                "error_rate_trend": [],
                "severity_distribution": {},
                "error_type_trends": {}
            }

        # Aggregate all errors
        all_errors = []
        run_timestamps = []

        for run in test_runs:
            all_errors.extend(run.validation_errors)
            run_timestamps.append(run.start_time)

        # Calculate basic metrics
        total_errors = len(all_errors)
        total_runs = len(test_runs)
        error_rate = total_errors / total_runs if total_runs > 0 else 0

        # Calculate severity distribution
        severity_counts = {}
        for error in all_errors:
            severity = error.severity
            severity_counts[severity] = severity_counts.get(severity, 0) + 1

        # Calculate error type trends
        error_type_trends = {}
        for error in all_errors:
            error_type = error.error_type
            if error_type not in error_type_trends:
                error_type_trends[error_type] = 0
            error_type_trends[error_type] += 1

        # Calculate time-based trends (group by day)
        from collections import defaultdict
        daily_errors = defaultdict(int)
        for error in all_errors:
            day = error.timestamp.date()
            daily_errors[day] += 1

        # Convert to list of tuples for easier analysis
        error_rate_trend = [(str(date), count) for date, count in sorted(daily_errors.items())]

        # Calculate trend direction (simplified)
        trend_direction = "stable"
        if len(error_rate_trend) >= 2:
            recent_errors = error_rate_trend[-1][1] if error_rate_trend else 0
            previous_errors = error_rate_trend[-2][1] if len(error_rate_trend) >= 2 else 0

            if recent_errors > previous_errors * 1.2:  # 20% increase
                trend_direction = "increasing"
            elif recent_errors < previous_errors * 0.8:  # 20% decrease
                trend_direction = "decreasing"

        return {
            "total_test_runs": total_runs,
            "total_errors": total_errors,
            "total_tests": sum(run.total_tests for run in test_runs),
            "overall_error_rate": error_rate,
            "trend_direction": trend_direction,
            "severity_distribution": severity_counts,
            "error_type_trends": error_type_trends,
            "error_rate_trend": error_rate_trend,
            "daily_error_counts": dict(daily_errors)
        }


def generate_simple_report(results: List[TestResult], errors: List[ValidationError]) -> Dict[str, Any]:
    """
    Generate a simple report from test results and errors.

    Args:
        results: List of TestResult objects
        errors: List of ValidationError objects

    Returns:
        Dictionary containing simple report metrics
    """
    if not results:
        return {
            "total_tests": 0,
            "passed": 0,
            "failed": 0,
            "success_rate": 0.0,
            "errors": len(errors)
        }

    passed = sum(1 for r in results if r.status == 'pass')
    failed = len(results) - passed

    return {
        "total_tests": len(results),
        "passed": passed,
        "failed": failed,
        "success_rate": passed / len(results),
        "errors": len(errors),
        "details": {
            "execution_times": [r.execution_time for r in results],
            "test_types": list(set(r.test_type for r in results))
        }
    }


def create_report_from_test_run(test_run: TestRun, output_format: str = "json", output_path: str = None) -> Union[str, None]:
    """
    Create and optionally save a report from a test run.

    Args:
        test_run: The TestRun object to generate a report for
        output_format: Format for the report ('json' or 'markdown')
        output_path: Optional path to save the report

    Returns:
        Report content as string, or None if saved to file
    """
    generator = ReportGenerator()

    if output_path:
        return generator.export_report(test_run, output_path, output_format)
    else:
        return generator.generate_test_report(test_run, output_format)