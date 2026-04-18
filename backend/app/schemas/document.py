"""文档相关 Pydantic Schemas"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class DocumentBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    file_type: str
    category: Optional[str] = None
    tags: Optional[List[str]] = []


class DocumentCreate(DocumentBase):
    content: Optional[str] = None
    file_path: Optional[str] = None


class DocumentUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None
    tags: Optional[List[str]] = None
    content: Optional[str] = None


class DocumentResponse(DocumentBase):
    id: int
    owner_id: int
    file_path: Optional[str]
    file_size: Optional[int]
    version: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class DocumentListResponse(BaseModel):
    total: int
    items: List[DocumentResponse]