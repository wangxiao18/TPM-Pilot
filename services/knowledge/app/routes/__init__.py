"""Knowledge service API routes"""
from fastapi import APIRouter, HTTPException, Depends, UploadFile, File, Query
from pydantic import BaseModel
from typing import Optional
from sqlalchemy import select

from app.dependencies import get_current_user, get_current_tenant, require_role
from app.models import KnowledgeBase, Document, User, Tenant
from app.database import get_db

kb_routes = APIRouter()
document_routes = APIRouter()
search_routes = APIRouter()


# ── Schemas ──

class CreateKBRequest(BaseModel):
    name: str
    kb_type: str  # sop / template / history / equipment / defect
    description: str = ""


class UpdateKBRequest(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    is_active: Optional[bool] = None


# ── Knowledge Base Routes ──

@kb_routes.post("/")
async def create_kb(
    req: CreateKBRequest,
    db=Depends(get_db),
    user: User = Depends(get_current_user),
    tenant: Tenant = Depends(get_current_tenant),
):
    kb = KnowledgeBase(
        tenant_id=tenant.id,
        name=req.name,
        kb_type=req.kb_type,
        description=req.description,
    )
    db.add(kb)
    await db.commit()
    await db.refresh(kb)
    return {"id": kb.id, "name": kb.name, "kb_type": kb.kb_type}


@kb_routes.get("/")
async def list_kbs(
    kb_type: Optional[str] = None,
    db=Depends(get_db),
    user: User = Depends(get_current_user),
    tenant: Tenant = Depends(get_current_tenant),
):
    query = select(KnowledgeBase).where(KnowledgeBase.tenant_id == tenant.id)
    if kb_type:
        query = query.where(KnowledgeBase.kb_type == kb_type)
    result = await db.execute(query)
    return result.scalars().all()


@kb_routes.get("/{kb_id}")
async def get_kb(kb_id: str, db=Depends(get_db), user=Depends(get_current_user)):
    result = await db.execute(select(KnowledgeBase).where(KnowledgeBase.id == kb_id))
    kb = result.scalar_one_or_none()
    if not kb:
        raise HTTPException(status_code=404, detail="Knowledge base not found")
    return kb


@kb_routes.delete("/{kb_id}")
async def delete_kb(
    kb_id: str,
    db=Depends(get_db),
    user: User = Depends(require_role("admin", "tpm_manager")),
):
    result = await db.execute(select(KnowledgeBase).where(KnowledgeBase.id == kb_id))
    kb = result.scalar_one_or_none()
    if not kb:
        raise HTTPException(status_code=404, detail="Knowledge base not found")
    await db.delete(kb)
    await db.commit()
    return {"deleted": True}


# ── Document Routes ──

@document_routes.post("/upload/{kb_id}")
async def upload_document(
    kb_id: str,
    file: UploadFile = File(...),
    db=Depends(get_db),
    user: User = Depends(get_current_user),
):
    """Upload a document to a knowledge base"""
    # Validate KB exists
    result = await db.execute(select(KnowledgeBase).where(KnowledgeBase.id == kb_id))
    kb = result.scalar_one_or_none()
    if not kb:
        raise HTTPException(status_code=404, detail="Knowledge base not found")

    # Save file
    file_type = file.filename.rsplit(".", 1)[-1].lower() if file.filename else ""
    content = await file.read()

    import uuid
    doc_id = str(uuid.uuid4())
    file_path = f"kb/{kb_id}/{doc_id}.{file_type}"

    # TODO: Upload to MinIO, then parse and vectorize
    # For now, save locally
    import os
    os.makedirs(f"/tmp/tpm-uploads/{kb_id}", exist_ok=True)
    with open(f"/tmp/tpm-uploads/{kb_id}/{doc_id}.{file_type}", "wb") as f:
        f.write(content)

    doc = Document(
        kb_id=kb_id,
        filename=file.filename,
        file_type=file_type,
        file_path=file_path,
        file_size=len(content),
        uploaded_by=user.id,
    )
    db.add(doc)
    await db.commit()

    # Trigger async indexing (background task)
    # TODO: Send to indexing queue

    return {"id": doc.id, "filename": file.filename, "status": "uploaded"}


@document_routes.get("/{kb_id}")
async def list_documents(kb_id: str, db=Depends(get_db), user=Depends(get_current_user)):
    result = await db.execute(
        select(Document).where(Document.kb_id == kb_id).order_by(Document.uploaded_at.desc())
    )
    return result.scalars().all()


# ── Search Routes ──

@search_routes.post("/")
async def search_knowledge(
    query: str,
    tenant_id: str,
    kb_type: Optional[str] = None,
    kb_id: Optional[str] = None,
    top_k: int = 5,
    db=Depends(get_db),
):
    """Search knowledge base using vector similarity"""
    # TODO: Implement Milvus vector search
    # For now, return empty results
    return {"results": [], "query": query, "total": 0}
