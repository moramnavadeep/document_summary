"""
Pydantic Request & Response Schemas.
"""

from typing import List, Dict, Any, Optional
from pydantic import BaseModel, EmailStr
from datetime import datetime
import uuid


class UserCreate(BaseModel):
    email: EmailStr
    password: str
    full_name: Optional[str] = None


class UserResponse(BaseModel):
    id: uuid.UUID
    email: str
    full_name: Optional[str] = None
    is_active: bool
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class DocumentResponse(BaseModel):
    id: uuid.UUID
    title: str
    filename: str
    status: str
    page_count: int
    token_count: int
    document_domain: str
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class DocumentPageResponse(BaseModel):
    id: uuid.UUID
    page_number: int
    text_content: Optional[str] = None
    has_tables: bool
    has_figures: bool
    has_equations: bool
    is_scanned: bool

    class Config:
        from_attributes = True


class ChatMessageRequest(BaseModel):
    content: str
    document_ids: Optional[List[str]] = []
    model_id: Optional[str] = "docmind-m"


class ChatMessageResponse(BaseModel):
    id: uuid.UUID
    role: str
    content: str
    evidence_citations: List[Any] = []
    tokens_used: int
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class SearchRequest(BaseModel):
    query: str
    document_ids: Optional[List[str]] = []
    top_k: int = 5


class SearchResponseItem(BaseModel):
    chunk_id: str
    document_id: str
    page_number: int
    content: str
    score: float
    citation_label: str


class SummaryRequest(BaseModel):
    document_id: str
    summary_type: str = "executive"  # executive, technical, risks


class SummaryResponse(BaseModel):
    document_id: str
    title: str
    summary_markdown: str
    key_findings: List[str]
    citations: List[str]
