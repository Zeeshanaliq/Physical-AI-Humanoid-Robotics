from datetime import datetime, timedelta
from typing import Dict, Optional, List
from fastapi import Request, HTTPException, status
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
import html
import re
import logging

from .config import config

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize rate limiter
limiter = Limiter(key_func=get_remote_address)

def get_rate_limit_exceeded_handler():
    """Get the rate limit exceeded handler"""
    return _rate_limit_exceeded_handler

class SecurityMiddleware:
    """Security middleware for input sanitization and rate limiting"""

    def __init__(self):
        self.rate_limit_config = {
            "chat_endpoint": config.rate_limit_chat,
            "websocket_connections": config.rate_limit_ws,
            "query_requests": "50/minute"
        }
        self.sanitization_patterns = [
            # Remove potentially dangerous HTML tags
            (re.compile(r'<script[^>]*>.*?</script>', re.IGNORECASE), ''),
            (re.compile(r'<iframe[^>]*>.*?</iframe>', re.IGNORECASE), ''),
            (re.compile(r'<object[^>]*>.*?</object>', re.IGNORECASE), ''),
            (re.compile(r'<embed[^>]*>.*?</embed>', re.IGNORECASE), ''),
            (re.compile(r'<form[^>]*>.*?</form>', re.IGNORECASE), ''),
        ]
        self.sql_injection_patterns = [
            re.compile(r"(?i)(union\s+select|select.*from|drop\s+table|create\s+table|exec\s*\(|execute\s*\(|insert\s+into|update.*set|delete\s+from)"),
            re.compile(r"(?i)(--|\b(OR|AND)\b\s*[=<>]|';\s*(drop|exec|execute))"),
        ]

    def sanitize_input(self, text: str) -> str:
        """Sanitize input to prevent XSS and SQL injection"""
        if not text:
            return text

        # HTML escape the input
        sanitized = html.escape(text)

        # Remove potentially dangerous patterns
        for pattern, replacement in self.sanitization_patterns:
            sanitized = pattern.sub(replacement, sanitized)

        # Check for SQL injection patterns
        for sql_pattern in self.sql_injection_patterns:
            if sql_pattern.search(sanitized):
                logger.warning(f"Potential SQL injection attempt detected: {sanitized}")
                raise ValueError("Invalid input detected")

        return sanitized

    def validate_input_length(self, text: str) -> bool:
        """Validate input length to prevent buffer overflow attacks"""
        return len(text) <= config.max_query_length

    def is_valid_query_format(self, query: str) -> bool:
        """Validate query format to ensure it's a proper question or statement"""
        if not query or len(query.strip()) == 0:
            return False

        # Check for minimum length
        if len(query.strip()) < config.min_query_length:
            return False

        # Check for maximum length
        if len(query) > config.max_query_length:
            return False

        return True

class EncryptionManager:
    """Handles encryption/decryption of sensitive data"""

    def __init__(self):
        from cryptography.fernet import Fernet
        import os

        # Use the secret key from config if available, otherwise generate a new one
        secret_key = config.encryption_key
        if not secret_key or secret_key == "your-32-character-encryption-key-here":
            # Generate a proper Fernet key if not set or using default placeholder
            secret_key = Fernet.generate_key()
            logger.warning("No encryption key found in environment. Generated temporary key. Set ENCRYPTION_KEY for production.")
        else:
            # If it's a string, check if it's a valid Fernet key
            if isinstance(secret_key, str):
                try:
                    # Try to decode it to see if it's a valid Fernet key
                    decoded_key = secret_key.encode()
                    # Verify it's a valid Fernet key by trying to create a Fernet instance
                    Fernet(decoded_key)
                    secret_key = decoded_key
                except Exception:
                    # If it's not a valid key, generate a new one
                    secret_key = Fernet.generate_key()
                    logger.warning("Invalid encryption key format. Generated temporary key. Set proper ENCRYPTION_KEY for production.")

        self.cipher_suite = Fernet(secret_key)

    def encrypt_data(self, data: str) -> str:
        """Encrypt sensitive data"""
        if not data:
            return data
        encrypted_data = self.cipher_suite.encrypt(data.encode())
        return encrypted_data.decode()

    def decrypt_data(self, encrypted_data: str) -> str:
        """Decrypt sensitive data"""
        if not encrypted_data:
            return encrypted_data
        decrypted_data = self.cipher_suite.decrypt(encrypted_data.encode())
        return decrypted_data.decode()

# Global security manager instance
security_manager = SecurityMiddleware()
encryption_manager = EncryptionManager()