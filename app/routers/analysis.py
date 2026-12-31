import json, os, urllib.request
from datetime import date, datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..dependencies import current_user
from ..models import User, Profile, Vital

router = APIRouter(prefix="/api/analysis", tags=["Analyse"])
FIELDS = ["temperature", "weight", "height", "systolic", "diastolic", "heart_rate", "spo2", "glucose"]
last_call = {}

def alerts(v, age):
    out = []
    def add(cond, level, msg):
        if cond:
            out.append({"level": level, "message": msg})
    t, s, d, p, o, g = (v.get(k) for k in ("temperature", "systolic", "diastolic", "heart_rate", "spo2", "glucose"))
    add(o is not None and o < 92, "urgent", "Oxygène très bas : consultez en urgence.")
    add(t is not None and (t >= 39.5 or t < 35), "urgent", "Température dangereuse : consultez en urgence.")
    add(t is not None and 38 <= t < 39.5, "urgent" if age < 1 else "attention", "Fièvre : faites un test du paludisme dans un centre de santé.")
    if age < 18:
        return out
    add((s or 0) >= 180 or (d or 0) >= 110, "urgent", "Tension très élevée : consultez en urgence.")
    add((140 <= (s or 0) < 180 and (d or 0) < 110) or (90 <= (d or 0) < 110 and (s or 0) < 180), "attention", "Tension élevée : refaites la mesure au repos et consultez.")
    add(s is not None and s < 90, "attention", "Tension basse : consultez, en urgence si malaise.")
    add(g is not None and (g < 0.7 or g >= 2.5), "urgent", "Glycémie dangereuse : consultez en urgence (si basse et personne consciente, donnez du sucre).")
    add(g is not None and 1.26 <= g < 2.5, "attention", "Glycémie élevée : à contrôler à jeun par un soignant.")
    add(p is not None and (p < 50 or p > 120), "attention", "Pouls inhabituel au repos : consultez.")
    add(o is not None and 92 <= o < 95, "attention", "Oxygène un peu bas : recontrôlez et consultez.")
    return out

def ask_ai(age, history):
    key = os.getenv("GROQ_API_KEY")
    if not key:
        return None
    body = {"model": os.getenv("GROQ_MODEL", "openai/gpt-oss-120b"), "temperature": 0.2, "messages": [
        {"role": "system", "content": "Tu commentes des constantes de santé en français simple, en 120 mots au maximum, sans Markdown. Pas de diagnostic, aucun médicament ni dose. Décris l'évolution et quand consulter. Ne dis jamais que la personne est en bonne santé."},
        {"role": "user", "content": json.dumps({"age": age, "mesures": history})}]}
    req = urllib.request.Request("https://api.groq.com/openai/v1/chat/completions", json.dumps(body).encode(),
        {"Authorization": f"Bearer {key}", "Content-Type": "application/json", "User-Agent": "sante-plus/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=30) as res:
            return json.load(res)["choices"][0]["message"]["content"]
    except Exception as error:
        print("Erreur IA :", error)
        return None

@router.post("")
def analyse(user: User = Depends(current_user), db: Session = Depends(get_db)):
    profile = db.query(Profile).filter(Profile.user_id == user.id).first()
    if not profile or not profile.birth_date:
        raise HTTPException(422, "Renseignez d'abord votre date de naissance dans Mon profil")
    now = datetime.now()
    if user.id in last_call and now - last_call[user.id] < timedelta(seconds=30):
        raise HTTPException(429, "Attendez 30 secondes avant une nouvelle analyse")
    last_call[user.id] = now
    rows = db.query(Vital).filter(Vital.user_id == user.id).order_by(Vital.measured_at.desc()).limit(10).all()
    if not rows:
        raise HTTPException(422, "Ajoutez d'abord une mesure")
    age = (date.today() - profile.birth_date).days // 365
    history = [{"date": r.measured_at.date().isoformat(), **{k: getattr(r, k) for k in FIELDS if getattr(r, k) is not None}} for r in rows]
    latest = {}
    for r in rows:
        if now - r.measured_at <= timedelta(days=7):
            for k in FIELDS:
                if getattr(r, k) is not None:
                    latest.setdefault(k, getattr(r, k))
    return {"alerts": alerts(latest, age), "recent": bool(latest), "ai": ask_ai(age, history)}
