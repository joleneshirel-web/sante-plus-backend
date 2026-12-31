import datetime as dt
from datetime import date, datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, field_validator

Category = Literal["history", "vaccines", "consultations", "treatments"]

class RegisterIn(BaseModel):
    username: str = Field(min_length=3, max_length=80)
    password: str = Field(min_length=10, max_length=128)
    email: str | None = None

class LoginIn(BaseModel):
    username: str
    password: str

class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"

class ProfileIn(BaseModel):
    first_name: str | None = Field(default=None, max_length=100)
    last_name: str | None = Field(default=None, max_length=100)
    birth_date: dt.date | None = None
    country: str | None = Field(default=None, max_length=150)
    sex: str | None = Field(default=None, max_length=150)
    birth_place: str | None = Field(default=None, max_length=150)
    district: str | None = Field(default=None, max_length=150)
    chronic_diseases: str | None = Field(default=None, max_length=150)
    blood_group: str | None = None
    allergies: str | None = None
    emergency_contact: str | None = Field(default=None, max_length=150)
    emergency_contact_name: str | None = Field(default=None, max_length=150)
    emergency_contact_relationship: str | None = Field(default=None, max_length=150)
    emergency_contact_phone: str | None = Field(default=None, max_length=150)

    @field_validator("blood_group")
    @classmethod
    def valid_blood_group(cls, value):
        allowed = {"", "A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"}
        if value is not None and value not in allowed:
            raise ValueError("Groupe sanguin invalide")
        return value

class ProfileOut(ProfileIn):
    model_config = ConfigDict(from_attributes=True)
    id: int

class EntryIn(BaseModel):
    category: Category
    title: str = Field(min_length=1, max_length=200)
    date: dt.date | None = None
    next_date: dt.date | None = None
    description: str | None = None
    notes: str | None = None
    professional: str | None = None
    reason: str | None = None
    observations: str | None = None
    dosage: str | None = None
    start_date: dt.date | None = None
    end_date: dt.date | None = None

class EntryUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    date: dt.date | None = None
    next_date: dt.date | None = None
    description: str | None = None
    notes: str | None = None
    professional: str | None = None
    reason: str | None = None
    observations: str | None = None
    dosage: str | None = None
    start_date: dt.date | None = None
    end_date: dt.date | None = None

class EntryOut(EntryIn):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: datetime
    updated_at: datetime

class DashboardOut(BaseModel):
    history_count: int
    vaccine_count: int
    consultation_count: int
    treatment_count: int
    recent_activities: list[EntryOut]

class VitalIn(BaseModel):
    measured_at: dt.datetime
    temperature: float | None = Field(default=None, ge=30, le=45)
    weight: float | None = Field(default=None, ge=0.5, le=400)
    height: float | None = Field(default=None, ge=30, le=260)
    systolic: float | None = Field(default=None, ge=50, le=260)
    diastolic: float | None = Field(default=None, ge=30, le=180)
    heart_rate: float | None = Field(default=None, ge=25, le=250)
    spo2: float | None = Field(default=None, ge=50, le=100)
    glucose: float | None = Field(default=None, ge=0.2, le=8)
    notes: str | None = Field(default=None, max_length=500)

class VitalOut(VitalIn):
    model_config = ConfigDict(from_attributes=True)
    id: int
