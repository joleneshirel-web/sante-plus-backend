from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..database import get_db
from ..dependencies import current_user
from ..models import User, HealthEntry
from ..schemas import DashboardOut

router = APIRouter(prefix="/api/dashboard", tags=["Tableau de bord"])

@router.get("", response_model=DashboardOut)
def dashboard(user: User = Depends(current_user), db: Session = Depends(get_db)):
    counts = {
        category: db.query(HealthEntry).filter(HealthEntry.user_id == user.id, HealthEntry.category == category).count()
        for category in ("history", "vaccines", "consultations", "treatments")
    }
    recent = db.query(HealthEntry).filter(HealthEntry.user_id == user.id).order_by(HealthEntry.created_at.desc()).limit(5).all()
    return DashboardOut(history_count=counts["history"], vaccine_count=counts["vaccines"],
                         consultation_count=counts["consultations"], treatment_count=counts["treatments"],
                         recent_activities=recent)
