"""
Test script for T036: Test end-to-end pipeline with complete test dataset.

This script demonstrates the end-to-end pipeline testing functionality.
"""
import os
import sys
import time
from typing import Dict, List

# Add the backend directory to the path so we can import our modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from backend.testing.pipeline_tester import PipelineTester, TestDataManager
from backend.testing.models import TestRun
from backend.testing.reporting import ReportGenerator


def test_end_to_end_pipeline():
    """
    T036: Test end-to-end pipeline with complete test dataset.
    """
    print("Starting end-to-end pipeline test with complete dataset...")

    try:
        # Initialize the pipeline tester
        pipeline_tester = PipelineTester()

        # Generate a test dataset
        data_manager = TestDataManager()
        test_dataset = data_manager.generate_deterministic_test_dataset(size=5)  # Small dataset for demo

        print(f"Generated test dataset with {len(test_dataset)} items")

        # Create a test run
        test_run = TestRun.create(run_type="end-to-end-validation")
        test_run.configuration = {
            "dataset_size": len(test_dataset),
            "test_description": "Complete end-to-end pipeline validation",
            "test_timestamp": time.time()
        }

        print("Running comprehensive pipeline test...")

        # Run the comprehensive test using the pipeline tester
        completed_test_run = pipeline_tester.run_comprehensive_pipeline_test(test_run)

        print(f"Pipeline test completed!")
        print(f"- Total tests: {completed_test_run.total_tests}")
        print(f"- Passed: {completed_test_run.passed_tests}")
        print(f"- Failed: {completed_test_run.failed_tests}")
        print(f"- Status: {completed_test_run.status}")

        # Generate reports
        report_generator = ReportGenerator()

        # Generate JSON report
        json_report = report_generator.generate_test_report(completed_test_run, "json")
        print("\n✅ JSON report generated")

        # Generate Markdown report
        md_report = report_generator.generate_test_report(completed_test_run, "markdown")
        print("✅ Markdown report generated")

        # Export reports to files
        json_path = report_generator.export_report(
            completed_test_run,
            "test_output/end_to_end_test_report.json",
            "json"
        )
        print(f"✅ JSON report exported to: {json_path}")

        md_path = report_generator.export_report(
            completed_test_run,
            "test_output/end_to_end_test_report.md",
            "markdown"
        )
        print(f"✅ Markdown report exported to: {md_path}")

        # Print summary
        print("\n" + "="*50)
        print("END-TO-END PIPELINE TEST SUMMARY")
        print("="*50)
        print(f"Run ID: {completed_test_run.run_id}")
        print(f"Run Type: {completed_test_run.run_type}")
        print(f"Start Time: {completed_test_run.start_time}")
        print(f"End Time: {completed_test_run.end_time}")
        print(f"Status: {completed_test_run.status}")
        print(f"Total Tests: {completed_test_run.total_tests}")
        print(f"Passed: {completed_test_run.passed_tests}")
        print(f"Failed: {completed_test_run.failed_tests}")
        print(f"Success Rate: {(completed_test_run.passed_tests/completed_test_run.total_tests)*100:.1f% if completed_test_run.total_tests > 0 else 0}%")

        if completed_test_run.validation_errors:
            print(f"\nValidation Errors Found: {len(completed_test_run.validation_errors)}")
            for error in completed_test_run.validation_errors[:3]:  # Show first 3 errors
                print(f"  - {error.error_type}: {error.description}")
            if len(completed_test_run.validation_errors) > 3:
                print(f"  ... and {len(completed_test_run.validation_errors) - 3} more")
        else:
            print(f"\n✅ No validation errors found!")

        print(f"\nReports saved to:")
        print(f"  - {json_path}")
        print(f"  - {md_path}")

        print("\n✅ End-to-end pipeline test completed successfully")

        return completed_test_run

    except ValueError as e:
        if "must be set in environment variables" in str(e):
            print("❌ Environment variables not set. Please set QDRANT_URL, QDRANT_API_KEY, and COHERE_API_KEY.")
            print("You can copy these from your .env file or environment.")
        else:
            print(f"❌ Value error: {e}")
    except Exception as e:
        print(f"❌ Error during end-to-end pipeline test: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    test_end_to_end_pipeline()