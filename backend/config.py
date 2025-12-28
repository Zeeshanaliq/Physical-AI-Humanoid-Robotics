import os
from pydantic import BaseModel
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class Config(BaseModel):
    """Configuration class for API keys and endpoints"""

    # OpenAI Configuration
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")

    # Qdrant Configuration
    qdrant_host: str = os.getenv("QDRANT_HOST", "localhost")
    qdrant_port: int = int(os.getenv("QDRANT_PORT", "6333"))
    qdrant_api_key: str = os.getenv("QDRANT_API_KEY", "")
    qdrant_collection_name: str = os.getenv("QDRANT_COLLECTION_NAME", "book_content")

    # Application Configuration
    app_host: str = os.getenv("APP_HOST", "0.0.0.0")
    app_port: int = int(os.getenv("APP_PORT", "8000"))
    debug: bool = os.getenv("DEBUG", "False").lower() == "true"

    # Security Configuration
    encryption_key: str = os.getenv("ENCRYPTION_KEY", "")
    max_query_length: int = int(os.getenv("MAX_QUERY_LENGTH", "1000"))
    min_query_length: int = int(os.getenv("MIN_QUERY_LENGTH", "3"))
    rate_limit_chat: str = os.getenv("RATE_LIMIT_CHAT", "50/minute")
    rate_limit_ws: str = os.getenv("RATE_LIMIT_WS", "10/hour")
    jwt_secret_key: str = os.getenv("JWT_SECRET_KEY", "your-secret-key-change-in-production")
    jwt_algorithm: str = os.getenv("JWT_ALGORITHM", "HS256")
    access_token_expire_minutes: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))
    csrf_enabled: bool = os.getenv("ENABLE_CSRF_PROTECTION", "false").lower() == "true"
    session_timeout_minutes: int = int(os.getenv("SESSION_TIMEOUT_MINUTES", "30"))

    class Config:
        # Allow environment variable validation
        pass


# Create global config instance
config = Config()


def validate_config():
    """Validate that required configuration is present"""
    errors = []

    if not config.openai_api_key:
        errors.append("OPENAI_API_KEY is required")

    if not config.qdrant_collection_name:
        errors.append("QDRANT_COLLECTION_NAME is required")

    if errors:
        raise ValueError(f"Configuration validation failed: {'; '.join(errors)}")


# Validate configuration on import
validate_config()