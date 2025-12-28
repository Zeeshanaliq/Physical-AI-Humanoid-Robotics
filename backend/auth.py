from datetime import datetime, timedelta
from typing import Optional, Dict, Any
import jwt
import secrets
from passlib.context import CryptContext
from fastapi import WebSocket, HTTPException, status
from backend.config import config


class AuthenticationManager:
    """Manages authentication for the RAG chatbot system"""

    def __init__(self):
        # Use the configured JWT secret key, fallback to OpenAI API key, then generate a random one
        if config.jwt_secret_key and config.jwt_secret_key != "your-secret-key-change-in-production":
            self.secret_key = config.jwt_secret_key
        elif config.openai_api_key:
            self.secret_key = config.openai_api_key
        else:
            self.secret_key = secrets.token_urlsafe(32)
            print("WARNING: Using generated secret key. Set JWT_SECRET_KEY for production.")

        self.algorithm = config.jwt_algorithm
        self.access_token_expire_minutes = config.access_token_expire_minutes
        self.refresh_token_expire_days = 7

        # Password hashing context
        self.pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

    def create_access_token(self, data: Dict[str, Any], expires_delta: Optional[timedelta] = None) -> str:
        """Create an access token with optional expiration"""
        to_encode = data.copy()
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=self.access_token_expire_minutes)

        to_encode.update({"exp": expire, "type": "access"})
        encoded_jwt = jwt.encode(to_encode, self.secret_key, algorithm=self.algorithm)
        return encoded_jwt

    def create_refresh_token(self, data: Dict[str, Any]) -> str:
        """Create a refresh token"""
        to_encode = data.copy()
        expire = datetime.utcnow() + timedelta(days=self.refresh_token_expire_days)
        to_encode.update({"exp": expire, "type": "refresh"})
        encoded_jwt = jwt.encode(to_encode, self.secret_key, algorithm=self.algorithm)
        return encoded_jwt

    def verify_token(self, token: str) -> Optional[Dict[str, Any]]:
        """Verify and decode a JWT token"""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            return payload
        except jwt.ExpiredSignatureError:
            return None
        except jwt.JWTError:
            return None

    def hash_password(self, password: str) -> str:
        """Hash a password"""
        return self.pwd_context.hash(password)

    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """Verify a password against its hash"""
        return self.pwd_context.verify(plain_password, hashed_password)

    async def authenticate_websocket_connection(self, websocket: WebSocket) -> Optional[str]:
        """Authenticate a WebSocket connection using query parameters or headers"""
        try:
            # Check for token in query parameters
            token = websocket.query_params.get("token")
            if not token:
                # Check for token in headers
                auth_header = websocket.headers.get("authorization")
                if auth_header and auth_header.startswith("Bearer "):
                    token = auth_header[7:]  # Remove "Bearer " prefix

            if not token:
                return None

            # Verify the token
            payload = self.verify_token(token)
            if payload and payload.get("type") == "access":
                return payload.get("sub")  # Return user ID or identifier
            else:
                return None
        except Exception:
            return None


# Global authentication manager instance
auth_manager = AuthenticationManager()