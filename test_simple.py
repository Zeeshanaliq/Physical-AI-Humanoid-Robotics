from datetime import datetime
from typing import List, Optional

# Simple models without Pydantic for testing basic functionality
class SimpleQueryRequest:
    def __init__(self, query: str, max_results: Optional[int] = 5, similarity_threshold: Optional[float] = 0.5):
        self.query = query
        self.max_results = max_results
        self.similarity_threshold = similarity_threshold

class SimpleRetrievedContent:
    def __init__(self, id: str, content: str, metadata: dict, similarity_score: float):
        self.id = id
        self.content = content
        self.metadata = metadata
        self.similarity_score = similarity_score

class SimpleAgentResponse:
    def __init__(self, query: str, answer: str, retrieved_content: List[SimpleRetrievedContent], timestamp: datetime):
        self.query = query
        self.answer = answer
        self.retrieved_content = retrieved_content
        self.timestamp = timestamp

class SimpleHealthCheck:
    def __init__(self, status: str = "healthy", timestamp: datetime = None):
        self.status = status
        self.timestamp = timestamp or datetime.now()

# Test if we can import FastAPI without issues
try:
    from fastapi import FastAPI
    print("FastAPI imported successfully")

    app = FastAPI(title="Test RAG API", description="Test API without problematic models")

    @app.get("/")
    def read_root():
        return {"message": "Test server running"}

    @app.get("/health")
    def health_check():
        return SimpleHealthCheck().status

    if __name__ == "__main__":
        import uvicorn
        uvicorn.run(app, host="0.0.0.0", port=8000)

except Exception as e:
    print(f"Error: {e}")