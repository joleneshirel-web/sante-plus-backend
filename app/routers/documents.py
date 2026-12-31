import base64, binascii
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import func
from sqlalchemy.orm import Session, defer
from ..database import get_db
from ..dependencies import current_user
from ..models import User, Document

router = APIRouter(prefix="/api/documents", tags=["Documents"])
MAX_FILE, MAX_USER = 4_000_000, 30_000_000
TYPES = {"application/pdf": b"%PDF", "image/jpeg": b"\xff\xd8\xff", "image/png": b"\x89PNG"}

class DocumentIn(BaseModel):
    title: str = Field(min_length=1, max_length=150)
    kind: str = Field(max_length=50)
    mime: str
    content: str = Field(max_length=5_400_000)

def info(d):
    return {"id": d.id, "title": d.title, "kind": d.kind, "mime": d.mime, "created_at": d.created_at}

def owned(db, user, doc_id):
    doc = db.query(Document).filter(Document.id == doc_id, Document.user_id == user.id).first()
    if not doc:
        raise HTTPException(404, "Document introuvable")
    return doc

@router.get("")
def list_documents(user: User = Depends(current_user), db: Session = Depends(get_db)):
    rows = db.query(Document).options(defer(Document.content)).filter(Document.user_id == user.id).order_by(Document.id.desc())
    return [info(d) for d in rows]

@router.post("", status_code=201)
def add_document(payload: DocumentIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    try:
        raw = base64.b64decode(payload.content, validate=True)
    except (binascii.Error, ValueError):
        raise HTTPException(422, "Fichier illisible")
    if payload.mime not in TYPES or not raw.startswith(TYPES[payload.mime]):
        raise HTTPException(422, "Formats acceptés : PDF, JPG ou PNG")
    used = db.query(func.coalesce(func.sum(Document.size), 0)).filter(Document.user_id == user.id).scalar()
    if len(raw) > MAX_FILE or used + len(raw) > MAX_USER:
        raise HTTPException(413, "Limite : 4 Mo par fichier et 30 Mo par compte")
    doc = Document(user_id=user.id, size=len(raw), **payload.model_dump())
    db.add(doc)
    db.commit()
    db.refresh(doc)
    return info(doc)

@router.get("/{doc_id}")
def get_document(doc_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    doc = owned(db, user, doc_id)
    return {**info(doc), "content": doc.content}

@router.delete("/{doc_id}", status_code=204)
def delete_document(doc_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    db.delete(owned(db, user, doc_id))
    db.commit()
