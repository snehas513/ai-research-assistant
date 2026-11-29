from uuid import UUID
from pydantic import BaseModel, Field


class SearchRequest(BaseModel):
    query: str = Field(min_length=1)
    limit: int = Field(default=5, ge=1, le=20)
    document_id: UUID | None = None
    top_k: int = Field(default=2, ge=1, le=10)


class ConversationCreate(BaseModel):
    title: str = Field(default="New conversation", max_length=255)
    document_id: UUID


class ChatMessageRequest(BaseModel):
    query: str = Field(min_length=1)