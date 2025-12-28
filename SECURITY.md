# Security Implementation for RAG Chatbot

This document outlines the security measures implemented in the RAG Chatbot system.

## Security Features

### 1. Rate Limiting
- API endpoints are protected with rate limiting using `slowapi`
- Chat endpoint: 50 requests per minute per IP
- WebSocket connections: 10 connections per hour per IP
- Configurable via environment variables

### 2. Input Sanitization
- All user inputs are sanitized to prevent XSS attacks
- HTML escaping is performed on all user-generated content
- Dangerous HTML tags are removed (script, iframe, object, embed, form)
- SQL injection patterns are detected and blocked

### 3. Input Validation
- Query length validation (max 1000 characters by default)
- Minimum query length validation (min 3 characters by default)
- Format validation to ensure proper question/statement structure

### 4. Authentication & Authorization
- JWT-based authentication for WebSocket connections
- Token validation for each WebSocket connection
- Support for both query parameter and header-based tokens
- Configurable token expiration (30 minutes by default)

### 5. Security Headers
- X-Content-Type-Options: nosniff
- X-Frame-Options: DENY
- X-XSS-Protection: 1; mode=block
- Strict-Transport-Security: max-age=31536000; includeSubDomains

### 6. Session Security
- Server-side session management with automatic cleanup
- Session timeout configuration (30 minutes by default)
- Conversation history limiting to prevent memory exhaustion

## Configuration

Security settings can be configured via environment variables:

```bash
# Rate limiting
RATE_LIMIT_CHAT=50/minute
RATE_LIMIT_WS=10/hour

# Input validation
MAX_QUERY_LENGTH=1000
MIN_QUERY_LENGTH=3

# Authentication
JWT_SECRET_KEY=your-super-secret-key-here
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Encryption
ENCRYPTION_KEY=your-32-character-encryption-key-here

# Session management
SESSION_TIMEOUT_MINUTES=30
MAX_SESSION_HISTORY=100

# Security features
ENABLE_CSRF_PROTECTION=false
```

## Security Best Practices

1. **Production Deployment**:
   - Set strong, unique values for all secret keys
   - Use HTTPS in production
   - Configure specific allowed origins instead of wildcard CORS

2. **Monitoring**:
   - Monitor rate limit violations
   - Log authentication failures
   - Track suspicious input patterns

3. **Regular Updates**:
   - Keep dependencies updated
   - Review security configurations regularly
   - Audit logs for security events

## Dependencies Added

- `cryptography==41.0.7` - For data encryption
- `slowapi==0.1.9` - For rate limiting
- Enhanced security middleware for additional protection