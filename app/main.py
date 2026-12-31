import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .database import Base, engine
from .routers import auth, profile, entries, dashboard, vitals, analysis, documents
from sqlalchemy import inspect, text

@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    existing = {c["name"] for c in inspect(engine).get_columns("profiles")}
    with engine.begin() as conn:  # ajoute les colonnes manquantes sans effacer les données
        for name in ['country', 'sex', 'birth_place', 'district', 'chronic_diseases', 'emergency_contact_name', 'emergency_contact_relationship', 'emergency_contact_phone']:
            if name not in existing:
                conn.execute(text(f"ALTER TABLE profiles ADD COLUMN {name} VARCHAR(150)"))
    yield

app = FastAPI(
    title="SANTÉ+ API",
    description="API du carnet de santé numérique SANTÉ+.",
    version="1.0.0",
    lifespan=lifespan,
)

origins = os.getenv("CORS_ORIGINS", "http://localhost:5500,http://127.0.0.1:5500").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in origins],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)

@app.get("/")
def root():
    return {"message": "Bienvenue sur l'API SANTÉ+", "docs": "/docs"}

@app.get("/health")
def health():
    return {"status": "ok"}

app.include_router(auth.router)
app.include_router(profile.router)
app.include_router(entries.router)
app.include_router(dashboard.router)
app.include_router(vitals.router)
app.include_router(analysis.router)
app.include_router(documents.router)
