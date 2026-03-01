"""
Insurance verification endpoints.

Wraps the existing verification engine (EDI + scraping) as REST APIs.
"""

from fastapi import APIRouter, Header, HTTPException
from pydantic import BaseModel

router = APIRouter()


class VerificationRequest(BaseModel):
    patient_id: str
    insurance_plan_id: str
    service_date: str | None = None


class VerificationResponse(BaseModel):
    id: str
    patient_id: str
    status: str
    eligibility_status: str
    source: str
    benefits_summary: dict | None = None


@router.post("/", response_model=VerificationResponse, status_code=201)
async def create_verification(
    request: VerificationRequest,
    x_office_id: str = Header(...),
):
    """
    Trigger an insurance verification for a patient.

    Uses the hybrid engine: EDI 270/271 first, falls back to portal scraping.
    """
    # TODO: Wire up to existing VerificationRepository and EDI/scraping services
    raise HTTPException(status_code=501, detail="Verification engine not yet wired up.")


@router.get("/{verification_id}")
async def get_verification(
    verification_id: str,
    x_office_id: str = Header(...),
):
    """Get verification results including detailed benefits."""
    # TODO: Fetch from database
    raise HTTPException(status_code=501, detail="Not yet implemented.")


@router.get("/patient/{patient_id}")
async def get_patient_verifications(
    patient_id: str,
    x_office_id: str = Header(...),
):
    """Get all verifications for a patient, most recent first."""
    return {"patient_id": patient_id, "verifications": []}
