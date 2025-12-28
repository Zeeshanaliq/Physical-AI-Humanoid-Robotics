"""
Configuration management module for the RAG Chatbot retrieval and pipeline testing system.

This module handles configuration validation and management for the testing system.
"""
import os
from typing import Dict, Any, Optional
from dataclasses import dataclass
from enum import Enum


class LogLevel(Enum):
    """Enumeration of log levels."""
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"


@dataclass
class TestConfig:
    """
    Configuration class for the testing system.
    """
    # Qdrant configuration
    qdrant_url: str
    qdrant_api_key: str
    qdrant_collection_name: str = "rag_embedding"

    # Cohere configuration
    cohere_api_key: str

    # Test configuration
    default_timeout_seconds: int = 300  # 5 minutes
    max_content_to_test: int = 1000
    batch_size: int = 25
    retry_attempts: int = 3
    retry_delay: float = 1.0
    backoff_factor: float = 2.0

    # Logging configuration
    log_level: LogLevel = LogLevel.INFO
    log_file: Optional[str] = None

    # Performance thresholds
    max_avg_retrieval_time: float = 0.1  # 100ms
    min_throughput: float = 10.0  # 10 ops/sec
    min_success_rate: float = 0.95  # 95%

    def __post_init__(self):
        """Validate the configuration after initialization."""
        self._validate()

    def _validate(self):
        """Validate the configuration values."""
        if not self.qdrant_url:
            raise ValueError("QDRANT_URL must be provided")

        if not self.qdrant_api_key:
            raise ValueError("QDRANT_API_KEY must be provided")

        if not self.cohere_api_key:
            raise ValueError("COHERE_API_KEY must be provided")

        if self.default_timeout_seconds <= 0:
            raise ValueError("default_timeout_seconds must be positive")

        if self.max_content_to_test <= 0:
            raise ValueError("max_content_to_test must be positive")

        if self.batch_size <= 0:
            raise ValueError("batch_size must be positive")

        if self.retry_attempts < 0:
            raise ValueError("retry_attempts cannot be negative")

        if self.retry_delay <= 0:
            raise ValueError("retry_delay must be positive")

        if self.backoff_factor <= 0:
            raise ValueError("backoff_factor must be positive")

        if self.max_avg_retrieval_time <= 0:
            raise ValueError("max_avg_retrieval_time must be positive")

        if self.min_throughput <= 0:
            raise ValueError("min_throughput must be positive")

        if not 0 <= self.min_success_rate <= 1:
            raise ValueError("min_success_rate must be between 0 and 1")


def load_config_from_env() -> TestConfig:
    """
    T073: Add validation for environment variables at startup.
    T074: Create configuration management module.
    Implements requirements from Phase 8 - Polish & Cross-Cutting Concerns.

    Load configuration from environment variables.

    Returns:
        TestConfig object with values from environment variables
    """
    # Get required environment variables
    qdrant_url = os.getenv("QDRANT_URL")
    qdrant_api_key = os.getenv("QDRANT_API_KEY")
    cohere_api_key = os.getenv("COHERE_API_KEY")

    if not qdrant_url:
        raise ValueError("QDRANT_URL environment variable is required")

    if not qdrant_api_key:
        raise ValueError("QDRANT_API_KEY environment variable is required")

    if not cohere_api_key:
        raise ValueError("COHERE_API_KEY environment variable is required")

    # Get optional environment variables with defaults
    qdrant_collection_name = os.getenv("QDRANT_COLLECTION_NAME", "rag_embedding")
    default_timeout = int(os.getenv("TEST_DEFAULT_TIMEOUT", "300"))
    max_content = int(os.getenv("TEST_MAX_CONTENT", "1000"))
    batch_size = int(os.getenv("TEST_BATCH_SIZE", "25"))
    retry_attempts = int(os.getenv("TEST_RETRY_ATTEMPTS", "3"))
    retry_delay = float(os.getenv("TEST_RETRY_DELAY", "1.0"))
    backoff_factor = float(os.getenv("TEST_BACKOFF_FACTOR", "2.0"))

    # Get log level
    log_level_str = os.getenv("TEST_LOG_LEVEL", "INFO").upper()
    try:
        log_level = LogLevel[log_level_str]
    except KeyError:
        raise ValueError(f"Invalid log level: {log_level_str}. Must be one of {[level.value for level in LogLevel]}")

    # Get performance thresholds
    max_avg_time = float(os.getenv("TEST_MAX_AVG_RETRIEVAL_TIME", "0.1"))
    min_throughput = float(os.getenv("TEST_MIN_THROUGHPUT", "10.0"))
    min_success_rate = float(os.getenv("TEST_MIN_SUCCESS_RATE", "0.95"))

    return TestConfig(
        qdrant_url=qdrant_url,
        qdrant_api_key=qdrant_api_key,
        qdrant_collection_name=qdrant_collection_name,
        cohere_api_key=cohere_api_key,
        default_timeout_seconds=default_timeout,
        max_content_to_test=max_content,
        batch_size=batch_size,
        retry_attempts=retry_attempts,
        retry_delay=retry_delay,
        backoff_factor=backoff_factor,
        log_level=log_level,
        max_avg_retrieval_time=max_avg_time,
        min_throughput=min_throughput,
        min_success_rate=min_success_rate
    )


def validate_environment_variables() -> Dict[str, Any]:
    """
    T073: Add validation for environment variables at startup.
    Implements the requirement from Phase 8 - Polish & Cross-Cutting Concerns.

    Validate that all required environment variables are set.

    Returns:
        Dictionary with validation results
    """
    required_vars = ["QDRANT_URL", "QDRANT_API_KEY", "COHERE_API_KEY"]
    optional_vars = [
        "QDRANT_COLLECTION_NAME", "TEST_DEFAULT_TIMEOUT", "TEST_MAX_CONTENT",
        "TEST_BATCH_SIZE", "TEST_RETRY_ATTEMPTS", "TEST_RETRY_DELAY",
        "TEST_BACKOFF_FACTOR", "TEST_LOG_LEVEL", "TEST_MAX_AVG_RETRIEVAL_TIME",
        "TEST_MIN_THROUGHPUT", "TEST_MIN_SUCCESS_RATE"
    ]

    results = {
        "required_vars_set": {},
        "optional_vars_set": {},
        "missing_required": [],
        "validation_passed": True
    }

    # Check required variables
    for var in required_vars:
        value = os.getenv(var)
        results["required_vars_set"][var] = value is not None
        if value is None:
            results["missing_required"].append(var)

    # Check optional variables
    for var in optional_vars:
        value = os.getenv(var)
        results["optional_vars_set"][var] = value is not None

    # Overall validation
    results["validation_passed"] = len(results["missing_required"]) == 0

    return results


def get_config_summary(config: TestConfig) -> str:
    """
    Get a summary of the current configuration.

    Args:
        config: The TestConfig object

    Returns:
        String summary of the configuration
    """
    return f"""
Testing Configuration Summary:
- Qdrant Collection: {config.qdrant_collection_name}
- Default Timeout: {config.default_timeout_seconds}s
- Max Content to Test: {config.max_content_to_test}
- Batch Size: {config.batch_size}
- Retry Attempts: {config.retry_attempts}
- Retry Delay: {config.retry_delay}s
- Backoff Factor: {config.backoff_factor}
- Log Level: {config.log_level.value}
- Max Avg Retrieval Time: {config.max_avg_retrieval_time}s
- Min Throughput: {config.min_throughput} ops/sec
- Min Success Rate: {config.min_success_rate:.1%}
"""


def create_default_config() -> TestConfig:
    """
    Create a default configuration with reasonable values.

    Returns:
        TestConfig object with default values
    """
    return TestConfig(
        qdrant_url="https://your-cluster-url.qdrant.tech:6333",
        qdrant_api_key="your-qdrant-api-key",
        cohere_api_key="your-cohere-api-key",
        default_timeout_seconds=300,
        max_content_to_test=1000,
        batch_size=25,
        retry_attempts=3,
        retry_delay=1.0,
        backoff_factor=2.0,
        max_avg_retrieval_time=0.1,
        min_throughput=10.0,
        min_success_rate=0.95
    )


# Global configuration instance
_config: Optional[TestConfig] = None


def get_config() -> TestConfig:
    """
    Get the global configuration instance, loading from environment if needed.

    Returns:
        TestConfig object
    """
    global _config
    if _config is None:
        _config = load_config_from_env()
    return _config


def set_config(config: TestConfig) -> None:
    """
    Set the global configuration instance.

    Args:
        config: The TestConfig object to set
    """
    global _config
    _config = config