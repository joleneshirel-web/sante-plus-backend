from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_
from ..database import get_db
from ..dependencies import current_user
from ..models import User, HealthEntry
from ..schemas import EntryIn, EntryUpdate, EntryOut, Category

router = APIRouter(prefix="/api/entries", tags=["Dossier de santé"])

@router.get("", response_model=list[EntryOut])
def list_entries(category: Category | None = None, q: str | None = Query(default=None, max_length=100),
                 user: User = Depends(current_user), db: Session = Depends(get_db)):
    query = db.query(HealthEntry).filter(HealthEntry.user_id == user.id)
    if category:
        query = query.filter(HealthEntry.category == category)
    if q:
        term = f"%{q}%"
        query = query.filter(or_(HealthEntry.title.ilike(term), HealthEntry.description.ilike(term),
                                 HealthEntry.notes.ilike(term), HealthEntry.reason.ilike(term)))
    return query.order_by(HealthEntry.created_at.desc()).all()

@router.post("", response_model=EntryOut, status_code=201)
def create_entry(payload: EntryIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    entry = HealthEntry(user_id=user.id, **payload.model_dump())
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry

@router.get("/{entry_id}", response_model=EntryOut)
def get_entry(entry_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    entry = db.query(HealthEntry).filter(HealthEntry.id == entry_id, HealthEntry.user_id == user.id).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Entrée introuvable")
    return entry

@router.patch("/{entry_id}", response_model=EntryOut)
def update_entry(entry_id: int, payload: EntryUpdate, user: User = Depends(current_user), db: Session = Depends(get_db)):
    entry = db.query(HealthEntry).filter(HealthEntry.id == entry_id, HealthEntry.user_id == user.id).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Entrée introuvable")
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(entry, key, value)
    db.commit()
    db.refresh(entry)
    return entry

@router.delete("/{entry_id}", status_code=204)
def delete_entry(entry_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    entry = db.query(HealthEntry).filter(HealthEntry.id == entry_id, HealthEntry.user_id == user.id).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Entrée introuvable")
    db.delete(entry)
    db.commit()
