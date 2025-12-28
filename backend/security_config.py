"""Security configuration for the RAG Chatbot API"""

import os
from typing import Dict, Any

class SecurityConfig:
    """Security configuration settings"""

    # Rate limiting settings
    RATE_LIMIT_CHAT_ENDPOINT: str = os.getenv("RATE_LIMIT_CHAT", "50/minute")
    RATE_LIMIT_WEBSOCKET_CONNECTIONS: str = os.getenv("RATE_LIMIT_WS", "10/hour")
    RATE_LIMIT_QUERY_REQUESTS: str = os.getenv("RATE_LIMIT_QUERY", "50/minute")

    # Input validation settings
    MAX_QUERY_LENGTH: int = int(os.getenv("MAX_QUERY_LENGTH", "1000"))
    MIN_QUERY_LENGTH: int = int(os.getenv("MIN_QUERY_LENGTH", "3"))

    # Security headers
    SECURITY_HEADERS: Dict[str, str] = {
        "X-Content-Type-Options": "nosniff",
        "X-Frame-Options": "DENY",
        "X-XSS-Protection": "1; mode=block",
        "Strict-Transport-Security": "max-age=31536000; includeSubDomains"
    }

    # Encryption settings
    ENCRYPTION_KEY: str = os.getenv("ENCRYPTION_KEY", "")

    # Session security
    SESSION_TIMEOUT_MINUTES: int = int(os.getenv("SESSION_TIMEOUT_MINUTES", "30"))
    MAX_SESSION_HISTORY: int = int(os.getenv("MAX_SESSION_HISTORY", "100"))

    # Authentication settings
    JWT_ALGORITHM: str = os.getenv("JWT_ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))
    REFRESH_TOKEN_EXPIRE_DAYS: int = int(os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", "7"))

    # CORS settings
    ALLOWED_ORIGINS: list = os.getenv("ALLOWED_ORIGINS", "*").split(",")

    # Additional security settings
    ENABLE_CSRF_PROTECTION: bool = os.getenv("ENABLE_CSRF_PROTECTION", "false").lower() == "true"
    ENABLE_INPUT_SANITIZATION: bool = os.getenv("ENABLE_INPUT_SANITIZATION", "true").lower() == "true"
    ENABLE_RATE_LIMITING: bool = os.getenv("ENABLE_RATE_LIMITING", "true").lower() == "true"

    @classmethod
    def get_rate_limit_config(cls) -> Dict[str, str]:
        """Get rate limit configuration"""
        return {
            "chat_endpoint": cls.RATE_LIMIT_CHAT_ENDPOINT,
            "websocket_connections": cls.RATE_LIMIT_WEBSOCKET_CONNECTIONS,
            "query_requests": cls.RATE_LIMIT_QUERY_REQUESTS
        }

    @classmethod
    def get_security_headers(cls) -> Dict[str, str]:
        """Get security headers configuration"""
        return cls.SECURITY_HEADERS

# Global security config instance
security_config = SecurityConfig()