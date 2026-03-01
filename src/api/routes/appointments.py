"""
Appointment scheduling endpoints.

Supports AI-driven scheduling, reminder management, and waitlist operations.
"""

from datetime import date, datetime

from fastapi import APIRouter, Header, HTTPException, Query
from pydantic import BaseModel

router = APIRouter()


class AppointmentCreate(BaseModel):
    patient_id: str
    provider_id: str
    start_time: datetime
    duration_minutes: int = 60
    procedure_codes: list[str] = []
    notes: str | None = None
    source: str = "manual"  # manual, ai_phone, online, waitlist


class AppointmentResponse(BaseModel):
    id: str
    patient_id: str
    provider_id: str
    start_time: datetime
    duration_minutes: int
    status: str
    source: str


@router.get("/")
async def list_appointments(
    x_office_id: str = Header(...),
    date_from: date | None = None,
    date_to: date | None = None,
    provider_id: str | None = None,
    status: str | None = None,
):
    """List appointments with optional filtering by date range, provider, and status."""
    return {"appointments": [], "total": 0}


@router.post("/", response_model=AppointmentResponse, status_code=201)
async def create_appointment(
    appointment: AppointmentCreate,
    x_office_id: str = Header(...),
):
    """
    Book an appointment. Used by both staff and the AI phone system.

    The AI phone system passes source='ai_phone' to distinguish
    AI-booked appointments for benchmarking.
    """
    # TODO: Check schedule availability, create appointment, trigger confirmation
    raise HTTPException(status_code=501, detail="Scheduling engine not yet implemented.")


@router.patch("/{appointment_id}/status")
async def update_appointment_status(
    appointment_id: str,
    status: str = Query(..., description="confirmed, cancelled, no_show, completed"),
    x_office_id: str = Header(...),
):
    """Update appointment status (confirm, cancel, mark no-show, complete)."""
    raise HTTPException(status_code=501, detail="Not yet implemented.")


@router.get("/available-slots")
async def get_available_slots(
    x_office_id: str = Header(...),
    provider_id: str | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    duration_minutes: int = 60,
):
    """
    Find available appointment slots.

    Used by the AI phone system to offer scheduling options to callers.
    """
    return {"slots": []}


@router.post("/waitlist")
async def add_to_waitlist(
    patient_id: str,
    preferred_provider_id: str | None = None,
    preferred_days: list[str] | None = None,
    x_office_id: str = Header(...),
):
    """Add a patient to the smart waitlist for earlier appointment availability."""
    raise HTTPException(status_code=501, detail="Waitlist not yet implemented.")
