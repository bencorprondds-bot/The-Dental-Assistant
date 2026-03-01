"""
Core scheduling engine.

Handles appointment CRUD, availability calculation, and conflict detection.
Used by both the AI phone system and web interface.
"""

from datetime import date, datetime, timedelta

from src.core.logging import get_logger

logger = get_logger(__name__)

# Standard procedure durations (minutes) by CDT code prefix
PROCEDURE_DURATIONS = {
    "D0120": 15,   # Periodic oral exam
    "D0150": 30,   # Comprehensive oral exam
    "D0210": 30,   # Full mouth X-rays
    "D0330": 15,   # Panoramic X-ray
    "D1110": 60,   # Adult prophylaxis (cleaning)
    "D1120": 45,   # Child prophylaxis
    "D2140": 30,   # Amalgam - one surface
    "D2150": 45,   # Amalgam - two surfaces
    "D2391": 30,   # Composite - one surface
    "D2392": 45,   # Composite - two surfaces
    "D2740": 90,   # Crown - porcelain
    "D2750": 90,   # Crown - porcelain fused to metal
    "D3310": 60,   # Root canal - anterior
    "D3320": 90,   # Root canal - premolar
    "D3330": 120,  # Root canal - molar
    "D4341": 60,   # Scaling and root planing - per quadrant
    "D7140": 30,   # Extraction - erupted tooth
    "D7210": 45,   # Surgical extraction
    "D7240": 60,   # Impacted tooth extraction
    "D8080": 60,   # Orthodontic comprehensive treatment
}


def estimate_duration(procedure_codes: list[str]) -> int:
    """Estimate total appointment duration from procedure codes."""
    if not procedure_codes:
        return 60  # Default 1 hour

    total = 0
    for code in procedure_codes:
        total += PROCEDURE_DURATIONS.get(code, 30)

    return max(total, 15)  # Minimum 15 minutes


async def find_available_slots(
    office_id: str,
    provider_id: str | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    duration_minutes: int = 60,
) -> list[dict]:
    """
    Find available appointment slots for an office.

    Considers:
    - Provider schedule templates
    - Existing appointments
    - Block-out times
    - Minimum buffer between appointments
    """
    # TODO: Query provider schedules and existing appointments from database
    # TODO: Calculate available windows
    logger.info(
        "finding_available_slots",
        office_id=office_id,
        provider_id=provider_id,
        duration_minutes=duration_minutes,
    )
    return []


async def book_appointment(
    office_id: str,
    patient_id: str,
    provider_id: str,
    start_time: datetime,
    duration_minutes: int,
    procedure_codes: list[str] | None = None,
    source: str = "manual",
    notes: str | None = None,
) -> dict:
    """
    Book an appointment.

    Validates availability, creates the appointment record,
    and triggers the confirmation/reminder workflow.
    """
    # TODO: Validate no conflicts
    # TODO: Create AppointmentModel record
    # TODO: Trigger confirmation SMS/email
    logger.info(
        "booking_appointment",
        office_id=office_id,
        patient_id=patient_id,
        provider_id=provider_id,
        source=source,
    )
    return {"status": "not_implemented"}
