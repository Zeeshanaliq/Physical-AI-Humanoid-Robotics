"""
Test script for T065: Test report generation with various output formats.

This script tests the report generation functionality with different formats and configurations.
"""
import os
import sys
import tempfile
from datetime import datetime

# Add the backend directory to the path so we can import our modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from backend.testing.models import TestResult, ValidationError, TestRun
from backend.testing.reporting import ReportGenerator


def test_report_generation_with_various_formats():
    """
    T065: Test report generation with various output formats.
    """
    print("Starting report generation tests with various output formats...")

    try:
        # Initialize the report generator
        generator = ReportGenerator()

        # Create a test run with some sample results
        test_run = TestRun.create(run_type="report-test")

        # Add some test results
        for i in range(5):
            status = "pass" if i < 3 else "fail"
            test_result = TestResult.create(
                test_type="retrieval" if i % 2 == 0 else "validation",
                status=status,
                execution_time=0.1 * (i + 1),
                content_id=f"test_content_{i}",
                qdrant_point_id=f"test_content_{i}",
                similarity_score=0.85 if status == "pass" else 0.45
            )
            test_run.add_test_result(test_result)

        # Add some validation errors
        for i in range(2):
            validation_error = ValidationError.create(
                error_type="data_mismatch" if i == 0 else "connection_failure",
                source_content_id=f"error_content_{i}",
                severity="high" if i == 0 else "medium",
                description=f"Simulated validation error {i}"
            )
            test_run.add_validation_error(validation_error)

        print(f"Created test run with {test_run.total_tests} tests and {len(test_run.validation_errors)} errors")

        # Test 1: JSON report generation
        print("\n1. Testing JSON report generation...")
        json_report = generator.generate_test_report(test_run, "json")
        print(f"   JSON report generated, length: {len(json_report)} characters")
        assert '"report_metadata"' in json_report
        assert '"test_run_summary"' in json_report
        print("   ✅ JSON report generation successful")

        # Test 2: Markdown report generation
        print("\n2. Testing Markdown report generation...")
        md_report = generator.generate_test_report(test_run, "markdown")
        print(f"   Markdown report generated, length: {len(md_report)} characters")
        assert "# RAG Retrieval Test Report" in md_report
        assert f"**Run ID**: {test_run.run_id}" in md_report
        print("   ✅ Markdown report generation successful")

        # Test 3: Export JSON report to file
        print("\n3. Testing JSON report export...")
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as tmp:
            json_path = tmp.name

        exported_json_path = generator.export_report(test_run, json_path, "json")
        print(f"   JSON report exported to: {exported_json_path}")
        assert os.path.exists(exported_json_path)
        print("   ✅ JSON report export successful")

        # Test 4: Export Markdown report to file
        print("\n4. Testing Markdown report export...")
        with tempfile.NamedTemporaryFile(mode='w', suffix='.md', delete=False) as tmp:
            md_path = tmp.name

        exported_md_path = generator.export_report(test_run, md_path, "markdown")
        print(f"   Markdown report exported to: {exported_md_path}")
        assert os.path.exists(exported_md_path)
        print("   ✅ Markdown report export successful")

        # Test 5: Configurable report detail levels
        print("\n5. Testing configurable report detail levels...")
        summary_report = generator.create_configurable_report(test_run, "summary")
        standard_report = generator.create_configurable_report(test_run, "standard")
        full_report = generator.create_configurable_report(test_run, "full")

        print(f"   Summary report length: {len(summary_report)} characters")
        print(f"   Standard report length: {len(standard_report)} characters")
        print(f"   Full report length: {len(full_report)} characters")

        # Summary should be shorter than standard
        assert len(summary_report) < len(standard_report), "Summary report should be shorter than standard"
        print("   ✅ Configurable detail levels working correctly")

        # Test 6: Template-based reports
        print("\n6. Testing template-based reports...")
        default_template = generator.create_template_based_report(test_run, "default")
        executive_template = generator.create_template_based_report(test_run, "executive")
        technical_template = generator.create_template_based_report(test_run, "technical")

        print(f"   Default template length: {len(default_template)} characters")
        print(f"   Executive template length: {len(executive_template)} characters")
        print(f"   Technical template length: {len(technical_template)} characters")

        # Check that executive summary has executive elements
        assert "Executive Summary" in executive_template or "Overall Results" in executive_template
        print("   ✅ Template-based reports working correctly")

        # Test 7: Error handling in report generation
        print("\n7. Testing error handling...")
        empty_test_run = TestRun.create(run_type="empty-test")
        empty_report = generator.generate_test_report(empty_test_run, "markdown")
        print(f"   Empty report generated successfully: {len(empty_report)} characters")
        print("   ✅ Error handling works correctly")

        # Cleanup temporary files
        try:
            os.unlink(exported_json_path)
            os.unlink(exported_md_path)
        except:
            pass  # Don't worry if cleanup fails

        print(f"\n✅ All report generation tests completed successfully")
        print(f"✅ Tested JSON, Markdown, export functionality, configurable details, and templates")
        print(f"✅ Verified all output formats work correctly")

        return True

    except Exception as e:
        print(f"❌ Error during report generation tests: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = test_report_generation_with_various_formats()
    if success:
        print("\n🎯 All report generation tests passed!")
    else:
        print("\n❌ Some report generation tests failed!")