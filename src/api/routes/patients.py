"""
Patient management endpoints.

All PHI access is logged via the HIPAA audit middleware.
Multi-tenant: patients are scoped to office_id.
"""

from fastapi import APIRouter, Header, HTTPException, Query
from pydantic import BaseModel

router = APIRouter()


class PatientCreate(BaseModel):
    first_name: str
    last_name: str
    date_of_birth: str
    email: str | None = None
    phone: str | None = None
    ssn_last_four: str | None = None


class PatientResponse(BaseModel):
    id: str
    first_name: str
    last_name: str
    date_of_birth: str
    email: str | None = None
    phone: str | None = None
    office_id: str


@router.get("/")
async def list_patients(
    x_office_id: str = Header(..., description="Office ID for multi-tenant isolation"),
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=100),
):
    """List patients for an office. PHI is decrypted at the application layer."""
    # TODO: Query database with office_id filter, decrypt PHI fields
    return {"patients": [], "total": 0, "page": page, "page_size": page_size}


@router.post("/", response_model=PatientResponse, status_code=201)
async def create_patient(
    patient: PatientCreate,
    x_office_id: str = Header(...),
):
    """Create a new patient record. PHI fields are encrypted before storage."""
    # TODO: Encrypt PHI fields, store in database
    raise HTTPException(status_code=501, detail="Patient creation not yet implemented.")


@router.get("/{patient_id}")
async def get_patient(
    patient_id: str,
    x_office_id: str = Header(...),
):
    """Get a single patient's record. Logged as PHI access."""
    # TODO: Fetch and decrypt patient record
    raise HTTPException(status_code=501, detail="Patient retrieval not yet implemented.")


@router.get("/{patient_id}/timeline")
async def get_patient_timeline(
    patient_id: str,
    x_office_id: str = Header(...),
):
    """
    Get unified patient timeline — merges medical history, dental history,
    appointments, verifications, and external records into one chronological view.
    """
    # TODO: Aggregate from all modules
    return {"patient_id": patient_id, "timeline": []}
