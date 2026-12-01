from datetime import datetime
from typing import Any, Optional
from pgvector.sqlalchemy import Vector
from sqlalchemy import Column
from sqlmodel import Field, SQLModel


class DocumentChunk(SQLModel, table=True):
    __tablename__ = "document_chunks"

    id: Optional[int] = Field(default=None, primary_key=True)
    filename: str = Field(index=True)
    page_number: int = Field(default=1)
    chunk_index: int = Field(default=0)
    content: str
    embedding: Any = Field(sa_column=Column(Vector(768)))
    created_at: datetime = Field(default_factory=datetime.utcnow)
