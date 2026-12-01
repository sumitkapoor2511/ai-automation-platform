from datetime import datetime
from typing import List
from pydantic import BaseModel, Field


class DocumentUploadResponse(BaseModel):
    filename: str
    pages_processed: int
    chunks_indexed: int
    message: str


class DocumentSummary(BaseModel):
    filename: str
    chunk_count: int
    uploaded_at: datetime


class DocumentSearchRequest(BaseModel):
    query: str = Field(..., min_length=2, description="Natural language search query")
    top_k: int = Field(default=3, ge=1, le=10)


class DocumentSearchResult(BaseModel):
    filename: str
    page_number: int
    chunk_index: int
    similarity_score: float
    content: str
