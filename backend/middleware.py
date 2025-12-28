"""Security middleware for the RAG Chatbot API"""

from fastapi import Request, HTTPException, status
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response
from starlette.types import ASGIApp
import time
import logging

from .config import config

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """Middleware to add security headers to all responses"""

    def __init__(self, app: ASGIApp):
        super().__init__(app)

    async def dispatch(self, request: Request, call_next):
        response = await call_next(request)

        # Add security headers
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"

        # Remove server header to prevent information disclosure
        if "server" in response.headers:
            del response.headers["server"]

        return response

class RateLimitMiddleware(BaseHTTPMiddleware):
    """Basic rate limiting middleware for additional protection"""

    def __init__(self, app: ASGIApp):
        super().__init__(app)
        self.requests = {}
        self.window_size = 60  # 60 seconds window

    async def dispatch(self, request: Request, call_next):
        # Get client IP
        client_ip = request.client.host

        # Current time
        current_time = time.time()

        # Clean old requests
        if client_ip in self.requests:
            self.requests[client_ip] = [
                req_time for req_time in self.requests[client_ip]
                if current_time - req_time < self.window_size
            ]
        else:
            self.requests[client_ip] = []

        # Add current request
        self.requests[client_ip].append(current_time)

        # Check rate limit (max 100 requests per minute)
        if len(self.requests[client_ip]) > 100:
            logger.warning(f"Rate limit exceeded for IP: {client_ip}")
            return Response(
                content="Rate limit exceeded. Please try again later.",
                status_code=status.HTTP_429_TOO_MANY_REQUESTS
            )

        response = await call_next(request)
        return response

def add_security_middleware(app):
    """Add security middleware to the FastAPI app"""
    if config.csrf_enabled:
        # Add CSRF protection if enabled
        # For now, we'll just add the security headers middleware
        app.add_middleware(SecurityHeadersMiddleware)

    # Always add security headers
    if not any(isinstance(mw.cls, type) and mw.cls.__name__ == "SecurityHeadersMiddleware"
               for mw in app.user_middleware):
        app.add_middleware(SecurityHeadersMiddleware)