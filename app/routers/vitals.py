from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..dependencies import current_user
from ..models import User, Vital
from ..schemas import VitalIn, VitalOut

router = APIRouter(prefix="/api/vitals", tags=["Constantes"])

@router.get("", response_model=list[VitalOut])
def list_vitals(user: User = Depends(current_user), db: Session = Depends(get_db)):
    return db.query(Vital).filter(Vital.user_id == user.id).order_by(Vital.measured_at.desc()).all()

@router.post("", response_model=VitalOut, status_code=201)
def create_vital(payload: VitalIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    values = payload.model_dump()
    if all(v is None for k, v in values.items() if k not in ("measured_at", "notes")):
        raise HTTPException(422, "Saisissez au moins une constante")
    values["measured_at"] = values["measured_at"].replace(tzinfo=None)
    vital = Vital(user_id=user.id, **values)
    db.add(vital)
    db.commit()
    db.refresh(vital)
    return vital

@router.delete("/{vital_id}", status_code=204)
def delete_vital(vital_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    vital = db.query(Vital).filter(Vital.id == vital_id, Vital.user_id == user.id).first()
    if not vital:
        raise HTTPException(404, "Mesure introuvable")
    db.delete(vital)
    db.commit()
