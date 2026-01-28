"""
Verification data models.

Represents insurance verification requests and results.
"""

from datetime import date, datetime
from typing import Any, Optional

from pydantic import BaseModel, ConfigDict, Field

from src.config.constants import EligibilityStatus, VerificationSource, VerificationStatus
from src.models.benefits import Benefits


class VerificationBase(BaseModel):
    """Base verification fields."""

    pass


class VerificationCreate(VerificationBase):
    """Fields required to create a new verification request."""

    patient_id: str
    insurance_plan_id: str
    service_date: Optional[date] = Field(
        default=None,
        description="Date of service for verification (defaults to today)",
    )


class Verification(VerificationBase):
    """
    Complete verification record from the database.

    Represents a point-in-time snapshot of a patient's insurance status.
    """

    model_config = ConfigDict(from_attributes=True)

    id: str
    patient_id: str
    insurance_plan_id: str
    verification_date: datetime
    status: VerificationStatus
    source: VerificationSource
    eligibility_status: EligibilityStatus
    coverage_effective_date: Optional[date] = None
    coverage_termination_date: Optional[date] = None
    error_message: Optional[str] = None
    verified_by: str = "system"
    created_at: datetime

    # Related data (populated via joins)
    benefits: Optional[Benefits] = None
    raw_response: Optional[bytes] = None  # Encrypted in DB

    def is_verified(self) -> bool:
        """Check if verification completed successfully."""
        return self.status == VerificationStatus.VERIFIED

    def is_active(self) -> bool:
        """Check if coverage is active."""
        return self.eligibility_status == EligibilityStatus.ACTIVE

    def needs_manual_review(self) -> bool:
        """Check if verification needs manual review."""
        return self.status in (
            VerificationStatus.PARTIAL,
            VerificationStatus.ERROR,
            VerificationStatus.MANUAL_REQUIRED,
        )


class VerificationResult(BaseModel):
    """
    Result of a verification attempt.

    Returned by EDI client or scraper, before being saved to database.
    """

    status: VerificationStatus
    source: VerificationSource
    eligibility_status: EligibilityStatus = EligibilityStatus.UNKNOWN

    # Coverage dates
    coverage_effective_date: Optional[date] = None
    coverage_termination_date: Optional[date] = None

    # Benefit details
    benefits: Optional[Benefits] = None

    # Service history (from scraping)
    service_history: list["ServiceHistoryItem"] = Field(default_factory=list)

    # Raw response for audit/debugging
    raw_response: Optional[str] = None
    raw_html: Optional[str] = None

    # Error information
    error_message: Optional[str] = None
    error_code: Optional[str] = None

    # Metadata
    response_time_ms: Optional[int] = None
    payer_response_code: Optional[str] = None

    def is_success(self) -> bool:
        """Check if verification was successful."""
        return self.status == VerificationStatus.VERIFIED

    def is_active(self) -> bool:
        """Check if coverage is active."""
        return self.eligibility_status == EligibilityStatus.ACTIVE

    def get_remaining_benefits(self) -> Optional[float]:
        """Get remaining annual maximum if available."""
        if self.benefits:
            return self.benefits.annual_max_remaining
        return None


class ServiceHistoryItem(BaseModel):
    """A single service/procedure from history."""

    service_date: date
    cdt_code: str
    description: Optional[str] = None
    tooth_number: Optional[str] = None
    quadrant: Optional[str] = None
    provider_name: Optional[str] = None
    claim_status: Optional[str] = None


class VerificationRequest(BaseModel):
    """
    Request to verify insurance for a patient.

    Used to queue verification jobs.
    """

    id: str = Field(default_factory=lambda: str(__import__("uuid").uuid4()))
    patient_id: str
    insurance_plan_id: str

    # Patient info (for EDI/scraping)
    subscriber_id: str
    patient_first_name: str
    patient_last_name: str
    patient_dob: date

    # Payer info
    payer_id: str
    payer_name: str
    payer_edi_id: Optional[str] = None

    # Optional
    group_number: Optional[str] = None
    service_date: Optional[date] = None
    provider_npi: Optional[str] = None

    # Queue metadata
    priority: int = Field(default=0, description="Higher = higher priority")
    retries: int = 0
    max_retries: int = 3
    created_at: datetime = Field(default_factory=datetime.utcnow)


class VerificationBatch(BaseModel):
    """A batch of verification requests (e.g., tomorrow's schedule)."""

    id: str = Field(default_factory=lambda: str(__import__("uuid").uuid4()))
    name: str = Field(default="Batch Verification")
    requests: list[VerificationRequest] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Progress tracking
    total: int = 0
    completed: int = 0
    successful: int = 0
    failed: int = 0

    @property
    def pending(self) -> int:
        """Number of pending verifications."""
        return self.total - self.completed

    @property
    def success_rate(self) -> float:
        """Success rate as percentage."""
        if self.completed == 0:
            return 0.0
        return (self.successful / self.completed) * 100

    def add_request(self, request: VerificationRequest) -> None:
        """Add a request to the batch."""
        self.requests.append(request)
        self.total = len(self.requests)


# Update forward references
VerificationResult.model_rebuild()
