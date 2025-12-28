from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
from pydantic import Field


class QueryRequest(BaseModel):
    """Request model for querying the RAG agent"""
    query: str
    max_results: Optional[int] = 5
    similarity_threshold: Optional[float] = 0.5


class RetrievedContent(BaseModel):
    """Model for retrieved content from vector database"""
    id: str
    content: str
    metadata: dict
    similarity_score: float


class AgentResponse(BaseModel):
    """Response model for the RAG agent"""
    query: str
    answer: str
    retrieved_content: List[RetrievedContent]
    timestamp: datetime = Field(default_factory=datetime.now)


class HealthCheck(BaseModel):
    """Health check response model"""
    status: str = "healthy"
    timestamp: datetime = Field(default_factory=datetime.now)