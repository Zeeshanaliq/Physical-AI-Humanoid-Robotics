"""
Logging configuration for the RAG Chatbot retrieval and pipeline testing system.

This module provides standardized logging configuration for all testing components.
"""
import logging
import logging.config
import os
from typing import Dict, Any


def setup_test_logging() -> None:
    """
    Set up logging configuration for testing.
    """
    # Determine log level from environment or default to INFO
    log_level = os.getenv('TEST_LOG_LEVEL', 'INFO').upper()

    # Define the logging configuration
    logging_config: Dict[str, Any] = {
        'version': 1,
        'disable_existing_loggers': False,
        'formatters': {
            'standard': {
                'format': '%(asctime)s [%(levelname)s] %(name)s: %(message)s'
            },
            'detailed': {
                'format': '%(asctime)s [%(levelname)s] %(name)s:%(lineno)d: %(message)s'
            }
        },
        'handlers': {
            'default': {
                'level': log_level,
                'formatter': 'standard',
                'class': 'logging.StreamHandler',
            },
            'file': {
                'level': 'DEBUG',
                'formatter': 'detailed',
                'class': 'logging.FileHandler',
                'filename': 'test_execution.log',
                'mode': 'a',
            }
        },
        'loggers': {
            '': {  # root logger
                'handlers': ['default', 'file'],
                'level': log_level,
                'propagate': False
            },
            'testing': {
                'handlers': ['default', 'file'],
                'level': log_level,
                'propagate': False
            },
            'retrieval_tester': {
                'handlers': ['default', 'file'],
                'level': log_level,
                'propagate': False
            },
            'validation': {
                'handlers': ['default', 'file'],
                'level': log_level,
                'propagate': False
            },
            'pipeline_tester': {
                'handlers': ['default', 'file'],
                'level': log_level,
                'propagate': False
            },
            'error_detection': {
                'handlers': ['default', 'file'],
                'level': log_level,
                'propagate': False
            },
            'reporting': {
                'handlers': ['default', 'file'],
                'level': log_level,
                'propagate': False
            }
        }
    }

    # Apply the logging configuration
    logging.config.dictConfig(logging_config)


def get_logger(name: str) -> logging.Logger:
    """
    Get a logger with the specified name.

    Args:
        name: The name of the logger

    Returns:
        Configured logger instance
    """
    return logging.getLogger(name)


def log_test_result(test_result: Dict[str, Any]) -> None:
    """
    Log a test result with appropriate level based on status.

    Args:
        test_result: Dictionary containing test result information
    """
    logger = get_logger('testing')

    status = test_result.get('status', 'unknown')
    test_id = test_result.get('test_id', 'unknown')
    test_type = test_result.get('test_type', 'unknown')
    execution_time = test_result.get('execution_time', 0)

    if status == 'pass':
        logger.info(f"Test {test_id} ({test_type}) PASSED in {execution_time:.3f}s")
    elif status == 'fail':
        logger.warning(f"Test {test_id} ({test_type}) FAILED in {execution_time:.3f}s")
    elif status == 'error':
        logger.error(f"Test {test_id} ({test_type}) ERROR in {execution_time:.3f}s")
    else:
        logger.info(f"Test {test_id} ({test_type}) {status.upper()} in {execution_time:.3f}s")


def log_validation_error(error: Dict[str, Any]) -> None:
    """
    Log a validation error.

    Args:
        error: Dictionary containing error information
    """
    logger = get_logger('testing')

    error_id = error.get('error_id', 'unknown')
    error_type = error.get('error_type', 'unknown')
    severity = error.get('severity', 'unknown')
    description = error.get('description', 'No description')
    context = error.get('context', {})

    # Map severity to log level
    log_level_map = {
        'critical': logging.CRITICAL,
        'high': logging.ERROR,
        'medium': logging.WARNING,
        'low': logging.INFO
    }

    log_level = log_level_map.get(severity, logging.INFO)

    # Log with contextual information
    logger.log(log_level, f"Validation Error {error_id} ({error_type}): {description}")

    # T042: Implement error logging with contextual information
    if context:
        logger.log(log_level, f"  Context: {context}")


def log_error_with_context(error_type: str, description: str, context: Dict[str, Any], severity: str = "medium") -> None:
    """
    T042: Implement error logging with contextual information.
    Implements the requirement from User Story 3 - Detect and Report Pipeline Errors.

    Args:
        error_type: Type of error
        description: Error description
        context: Contextual information about the error
        severity: Error severity level
    """
    logger = get_logger('testing')

    # Map severity to log level
    log_level_map = {
        'critical': logging.CRITICAL,
        'high': logging.ERROR,
        'medium': logging.WARNING,
        'low': logging.INFO
    }

    log_level = log_level_map.get(severity, logging.INFO)

    logger.log(log_level, f"Pipeline Error ({error_type}): {description}")

    if context:
        logger.log(log_level, f"  Context: {context}")


def log_error_event(event_type: str, message: str, details: Dict[str, Any] = None) -> None:
    """
    Log a general error event with optional details.

    Args:
        event_type: Type of event
        message: Event message
        details: Optional details about the event
    """
    logger = get_logger('testing')
    logger.error(f"{event_type}: {message}")

    if details:
        logger.error(f"  Details: {details}")


# Initialize logging when module is imported
setup_test_logging()