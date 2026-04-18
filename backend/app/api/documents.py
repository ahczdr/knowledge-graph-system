"""文档管理 API 路由"""
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_
from typing import Optional
import json
import aiofiles
import os

from backend.app.core.database import get_db
from backend.app.api.users import get_current_user
from backend.app.models.user import User
from backend.app.models.document import Document
from backend.app.schemas.document import DocumentCreate, DocumentUpdate, DocumentResponse, DocumentListResponse

router = APIRouter(prefix="/documents", tags=["文档管理"])

UPLOAD_DIR = "./uploads"


@router.post("/", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
async def create_document(
    title: str = Form(...),
    description: Optional[str] = Form(None),
    file_type: str = Form(...),
    category: Optional[str] = Form(None),
    tags: Optional[str] = Form("[]"),
    content: Optional[str] = Form(None),
    file: Optional[UploadFile] = File(None),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    file_path = None
    file_size = None
    
    if file:
        os.makedirs(UPLOAD_DIR, exist_ok=True)
        file_path = os.path.join(UPLOAD_DIR, f"{current_user.id}_{file.filename}")
        async with aiofiles.open(file_path, 'wb') as f:
            content = await file.read()
            await f.write(content)
        file_size = len(content)
    
    try:
        tags_list = json.loads(tags) if tags else []
    except json.JSONDecodeError:
        tags_list = []
    
    db_document = Document(
        title=title,
        description=description,
        file_type=file_type,
        category=category,
        tags=json.dumps(tags_list),
        file_path=file_path,
        file_size=file_size,
        content=content,
        owner_id=current_user.id
    )
    
    db.add(db_document)
    await db.commit()
    await db.refresh(db_document)
    return db_document


@router.get("/", response_model=DocumentListResponse)
async def list_documents(
    skip: int = 0,
    limit: int = 20,
    category: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    query = select(Document).where(Document.owner_id == current_user.id)
    if category:
        query = query.where(Document.category == category)
    
    total_result = await db.execute(query)
    total = len(total_result.scalars().all())
    
    query = query.offset(skip).limit(limit).order_by(Document.created_at.desc())
    result = await db.execute(query)
    documents = result.scalars().all()
    
    items = []
    for doc in documents:
        doc_data = DocumentResponse.model_validate(doc)
        doc_data.tags = json.loads(doc.tags) if doc.tags else []
        items.append(doc_data)
    
    return DocumentListResponse(total=total, items=items)


@router.get("/{document_id}", response_model=DocumentResponse)
async def get_document(document_id: int, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Document).where(Document.id == document_id, Document.owner_id == current_user.id))
    document = result.scalar_one_or_none()
    if not document:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="文档不存在")
    response = DocumentResponse.model_validate(document)
    response.tags = json.loads(document.tags) if document.tags else []
    return response


@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_document(document_id: int, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Document).where(Document.id == document_id, Document.owner_id == current_user.id))
    document = result.scalar_one_or_none()
    if not document:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="文档不存在")
    if document.file_path and os.path.exists(document.file_path):
        os.remove(document.file_path)
    await db.delete(document)
    await db.commit()


@router.get("/search/", response_model=DocumentListResponse)
async def search_documents(q: str, category: Optional[str] = None, skip: int = 0, limit: int = 20, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    query = select(Document).where(
        Document.owner_id == current_user.id,
        or_(Document.title.ilike(f"%{q}%"), Document.description.ilike(f"%{q}%"), Document.content.ilike(f"%{q}%"))
    )
    if category:
        query = query.where(Document.category == category)
    
    total_result = await db.execute(query)
    total = len(total_result.scalars().all())
    
    query = query.offset(skip).limit(limit).order_by(Document.created_at.desc())
    result = await db.execute(query)
    documents = result.scalars().all()
    
    items = []
    for doc in documents:
        doc_data = DocumentResponse.model_validate(doc)
        doc_data.tags = json.loads(doc.tags) if doc.tags else []
        items.append(doc_data)
    
    return DocumentListResponse(total=total, items=items)