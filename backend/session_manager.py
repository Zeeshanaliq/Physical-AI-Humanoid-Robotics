from typing import Dict, Optional, Any
from datetime import datetime, timedelta
import asyncio
import json
from dataclasses import dataclass, asdict
from backend.config import config


@dataclass
class SessionData:
    """Data class to represent session information"""
    client_id: str
    created_at: datetime
    last_activity: datetime
    conversation_history: list
    user_id: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None


class ServerSessionManager:
    """Manages server-side session storage and persistence"""

    def __init__(self):
        self.sessions: Dict[str, SessionData] = {}
        # Don't start cleanup task during initialization
        # It will be started when the application starts running
        self._cleanup_task = None

    async def create_session(self, client_id: str, user_id: Optional[str] = None) -> SessionData:
        """Create a new session for a client"""
        now = datetime.now()
        session_data = SessionData(
            client_id=client_id,
            created_at=now,
            last_activity=now,
            conversation_history=[],
            user_id=user_id,
            metadata={}
        )
        self.sessions[client_id] = session_data
        return session_data

    async def get_session(self, client_id: str) -> Optional[SessionData]:
        """Get session data for a client"""
        if client_id in self.sessions:
            # Update last activity
            self.sessions[client_id].last_activity = datetime.now()
            return self.sessions[client_id]
        return None

    async def update_session(self, client_id: str, **kwargs) -> bool:
        """Update session data"""
        if client_id in self.sessions:
            session = self.sessions[client_id]
            for key, value in kwargs.items():
                if hasattr(session, key):
                    setattr(session, key, value)
            session.last_activity = datetime.now()
            return True
        return False

    async def add_message_to_history(self, client_id: str, message: Dict[str, Any]) -> bool:
        """Add a message to the conversation history"""
        if client_id in self.sessions:
            session = self.sessions[client_id]
            session.conversation_history.append(message)
            session.last_activity = datetime.now()
            # Limit history to prevent memory issues
            if len(session.conversation_history) > 50:  # Keep last 50 messages
                session.conversation_history = session.conversation_history[-50:]
            return True
        return False

    async def get_conversation_history(self, client_id: str) -> list:
        """Get conversation history for a client"""
        session = await self.get_session(client_id)
        if session:
            return session.conversation_history
        return []

    async def delete_session(self, client_id: str) -> bool:
        """Delete a session"""
        if client_id in self.sessions:
            del self.sessions[client_id]
            return True
        return False

    async def _cleanup_expired_sessions(self):
        """Background task to clean up expired sessions"""
        while True:
            try:
                now = datetime.now()
                expired_sessions = []

                for client_id, session in self.sessions.items():
                    # Session expires after 24 hours of inactivity
                    if now - session.last_activity > timedelta(hours=24):
                        expired_sessions.append(client_id)

                for client_id in expired_sessions:
                    del self.sessions[client_id]
                    print(f"Cleaned up expired session for client: {client_id}")

                # Run cleanup every hour
                await asyncio.sleep(3600)
            except Exception as e:
                print(f"Error in session cleanup: {e}")
                await asyncio.sleep(3600)  # Continue even if there's an error


# Global session manager instance
session_manager = ServerSessionManager()