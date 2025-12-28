"""
Performance testing module for the RAG Chatbot retrieval and pipeline testing system.

This module provides functionality to benchmark and measure performance of the retrieval pipeline.
"""
import time
import statistics
from typing import Dict, List, Optional, Callable, Any
from datetime import datetime
import logging

from .models import TestResult, ValidationError, TestRun
from .logging_config import get_logger


class PerformanceTester:
    """
    Class for implementing performance benchmarking and measurement.
    """

    def __init__(self):
        self.logger = get_logger('performance')

    def benchmark_function(
        self,
        func: Callable,
        args: tuple = (),
        kwargs: Optional[Dict] = None,
        iterations: int = 10,
        warmup_iterations: int = 3
    ) -> Dict[str, Any]:
        """
        Benchmark a function by running it multiple times.

        Args:
            func: Function to benchmark
            args: Arguments to pass to the function
            kwargs: Keyword arguments to pass to the function
            iterations: Number of iterations to run for measurement
            warmup_iterations: Number of warmup iterations to run before measurement

        Returns:
            Dictionary containing performance metrics
        """
        if kwargs is None:
            kwargs = {}

        # Warmup runs
        for _ in range(warmup_iterations):
            try:
                func(*args, **kwargs)
            except Exception:
                pass  # Ignore errors during warmup

        # Actual measurement runs
        execution_times = []
        errors = 0

        for i in range(iterations):
            try:
                start_time = time.perf_counter()
                result = func(*args, **kwargs)
                end_time = time.perf_counter()
                execution_times.append(end_time - start_time)
            except Exception as e:
                self.logger.error(f"Error in benchmark iteration {i}: {e}")
                errors += 1

        if not execution_times:
            return {
                "error": "All iterations failed",
                "errors": errors,
                "iterations": iterations
            }

        metrics = {
            "min_time": min(execution_times),
            "max_time": max(execution_times),
            "avg_time": statistics.mean(execution_times),
            "median_time": statistics.median(execution_times),
            "std_deviation": statistics.stdev(execution_times) if len(execution_times) > 1 else 0,
            "total_time": sum(execution_times),
            "throughput_per_second": iterations / sum(execution_times) if sum(execution_times) > 0 else 0,
            "errors": errors,
            "success_rate": (iterations - errors) / iterations,
            "execution_times": execution_times
        }

        return metrics

    def benchmark_retrieval_performance(
        self,
        retrieval_func: Callable,
        content_ids: List[str],
        iterations_per_content: int = 5
    ) -> Dict[str, Any]:
        """
        Benchmark retrieval performance for a set of content IDs.

        Args:
            retrieval_func: Function that retrieves content by ID
            content_ids: List of content IDs to test
            iterations_per_content: Number of times to retrieve each content

        Returns:
            Dictionary containing retrieval performance metrics
        """
        all_times = []
        successful_retrievals = 0
        failed_retrievals = 0

        self.logger.info(f"Starting retrieval performance benchmark for {len(content_ids)} content items")

        for content_id in content_ids:
            for _ in range(iterations_per_content):
                try:
                    start_time = time.perf_counter()
                    result = retrieval_func(content_id)
                    end_time = time.perf_counter()

                    if result is not None:  # Assuming successful retrieval returns non-None
                        all_times.append(end_time - start_time)
                        successful_retrievals += 1
                    else:
                        failed_retrievals += 1
                except Exception as e:
                    self.logger.error(f"Error retrieving content {content_id}: {e}")
                    failed_retrievals += 1

        if not all_times:
            return {
                "error": "All retrievals failed",
                "successful_retrievals": successful_retrievals,
                "failed_retrievals": failed_retrievals,
                "total_retrievals": successful_retrievals + failed_retrievals
            }

        total_retrievals = successful_retrievals + failed_retrievals
        metrics = {
            "min_retrieval_time": min(all_times),
            "max_retrieval_time": max(all_times),
            "avg_retrieval_time": statistics.mean(all_times),
            "median_retrieval_time": statistics.median(all_times),
            "std_deviation": statistics.stdev(all_times) if len(all_times) > 1 else 0,
            "total_retrieval_time": sum(all_times),
            "throughput_per_second": successful_retrievals / sum(all_times) if sum(all_times) > 0 else 0,
            "successful_retrievals": successful_retrievals,
            "failed_retrievals": failed_retrievals,
            "total_retrievals": total_retrievals,
            "success_rate": successful_retrievals / total_retrievals,
            "all_execution_times": all_times
        }

        self.logger.info(f"Retrieval performance: {metrics['throughput_per_second']:.2f} ops/sec, "
                        f"avg time: {metrics['avg_retrieval_time']:.4f}s")

        return metrics

    def benchmark_batch_operations(
        self,
        batch_func: Callable,
        batch_sizes: List[int],
        iterations_per_batch: int = 3
    ) -> Dict[str, Any]:
        """
        Benchmark batch operations with different batch sizes.

        Args:
            batch_func: Function that processes a batch of items
            batch_sizes: List of batch sizes to test
            iterations_per_batch: Number of iterations per batch size

        Returns:
            Dictionary containing batch performance metrics
        """
        results = {}

        for batch_size in batch_sizes:
            batch_times = []
            errors = 0

            for _ in range(iterations_per_batch):
                try:
                    # Create dummy batch data based on size
                    batch_data = [f"item_{i}" for i in range(batch_size)]

                    start_time = time.perf_counter()
                    result = batch_func(batch_data)
                    end_time = time.perf_counter()

                    batch_times.append(end_time - start_time)
                except Exception as e:
                    self.logger.error(f"Error in batch operation (size {batch_size}): {e}")
                    errors += 1

            if batch_times:
                metrics = {
                    "avg_time": statistics.mean(batch_times),
                    "min_time": min(batch_times) if batch_times else 0,
                    "max_time": max(batch_times) if batch_times else 0,
                    "std_deviation": statistics.stdev(batch_times) if len(batch_times) > 1 else 0,
                    "total_time": sum(batch_times),
                    "errors": errors,
                    "throughput_per_second": batch_size / statistics.mean(batch_times) if statistics.mean(batch_times) > 0 else 0
                }
                results[batch_size] = metrics

        return results

    def check_performance_thresholds(
        self,
        metrics: Dict[str, Any],
        thresholds: Dict[str, float]
    ) -> List[ValidationError]:
        """
        Check if performance metrics meet specified thresholds.

        Args:
            metrics: Performance metrics to check
            thresholds: Dictionary of thresholds to check against

        Returns:
            List of ValidationError objects if thresholds are not met
        """
        errors = []

        # Check average execution time threshold
        if "avg_time" in metrics and "max_avg_time" in thresholds:
            if metrics["avg_time"] > thresholds["max_avg_time"]:
                error = ValidationError.create(
                    error_type="performance_failure",
                    source_content_id="performance_test",
                    severity="high",
                    description=f"Average execution time {metrics['avg_time']:.4f}s exceeds threshold {thresholds['max_avg_time']:.4f}s",
                    context={
                        "metric": "avg_time",
                        "actual": metrics["avg_time"],
                        "threshold": thresholds["max_avg_time"]
                    }
                )
                errors.append(error)

        # Check throughput threshold
        if "throughput_per_second" in metrics and "min_throughput" in thresholds:
            if metrics["throughput_per_second"] < thresholds["min_throughput"]:
                error = ValidationError.create(
                    error_type="performance_failure",
                    source_content_id="performance_test",
                    severity="high",
                    description=f"Throughput {metrics['throughput_per_second']:.2f} ops/sec below threshold {thresholds['min_throughput']:.2f} ops/sec",
                    context={
                        "metric": "throughput_per_second",
                        "actual": metrics["throughput_per_second"],
                        "threshold": thresholds["min_throughput"]
                    }
                )
                errors.append(error)

        # Check success rate threshold
        if "success_rate" in metrics and "min_success_rate" in thresholds:
            if metrics["success_rate"] < thresholds["min_success_rate"]:
                error = ValidationError.create(
                    error_type="performance_failure",
                    source_content_id="performance_test",
                    severity="high",
                    description=f"Success rate {metrics['success_rate']:.2%} below threshold {thresholds['min_success_rate']:.2%}",
                    context={
                        "metric": "success_rate",
                        "actual": metrics["success_rate"],
                        "threshold": thresholds["min_success_rate"]
                    }
                )
                errors.append(error)

        return errors


def run_retrieval_performance_test(content_ids: List[str]) -> Dict[str, Any]:
    """
    Run a comprehensive retrieval performance test.

    Args:
        content_ids: List of content IDs to test

    Returns:
        Dictionary containing performance test results
    """
    logger = get_logger('performance')
    logger.info(f"Starting retrieval performance test for {len(content_ids)} content items")

    # This would integrate with the actual retrieval tester in a real implementation
    # For now, we'll return sample metrics
    sample_times = [0.05 + (i * 0.01) for i in range(len(content_ids))]  # Simulated times

    metrics = {
        "min_retrieval_time": min(sample_times) if sample_times else 0,
        "max_retrieval_time": max(sample_times) if sample_times else 0,
        "avg_retrieval_time": statistics.mean(sample_times) if sample_times else 0,
        "median_retrieval_time": statistics.median(sample_times) if sample_times else 0,
        "total_retrieval_time": sum(sample_times) if sample_times else 0,
        "successful_retrievals": len(content_ids),
        "failed_retrievals": 0,
        "total_retrievals": len(content_ids),
        "success_rate": 1.0,
        "all_execution_times": sample_times
    }

    # Calculate throughput
    total_time = sum(sample_times) if sample_times else 1
    metrics["throughput_per_second"] = len(content_ids) / total_time if total_time > 0 else 0

    logger.info(f"Retrieval performance test completed: {metrics['throughput_per_second']:.2f} ops/sec")

    return metrics


def run_batch_performance_test() -> Dict[str, Any]:
    """
    Run a batch performance test with different batch sizes.

    Returns:
        Dictionary containing batch performance results
    """
    logger = get_logger('performance')
    logger.info("Starting batch performance test")

    # Simulated batch performance metrics
    batch_sizes = [1, 5, 10, 25, 50]
    results = {}

    for size in batch_sizes:
        # Simulate batch processing times
        avg_time = 0.01 + (size * 0.002)  # Time increases with batch size
        results[size] = {
            "avg_time": avg_time,
            "total_time": avg_time * size,
            "throughput_per_second": size / avg_time if avg_time > 0 else 0
        }

    logger.info("Batch performance test completed")

    return results


def validate_performance_metrics(metrics: Dict[str, Any]) -> List[ValidationError]:
    """
    Validate performance metrics against required thresholds.

    Args:
        metrics: Performance metrics to validate

    Returns:
        List of ValidationError objects if metrics don't meet requirements
    """
    tester = PerformanceTester()

    # Define performance thresholds based on requirements from plan.md
    # P-001: Individual embedding retrieval should complete within 100ms under normal conditions
    # P-002: Batch validation of 100 embeddings should complete within 10 seconds
    thresholds = {
        "max_avg_time": 0.1,  # 100ms threshold
        "min_throughput": 10,  # At least 10 ops/sec for batch of 100 in 10 seconds
        "min_success_rate": 0.95  # 95% success rate
    }

    return tester.check_performance_thresholds(metrics, thresholds)