"""
Patient data models.

PHI fields are stored encrypted in the database.
These models represent the decrypted, application-layer view.
"""

from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class PatientBase(BaseModel):
    """Base patient fields (shared between create/update/read)."""

    external_id: Optional[str] = Field(
        default=None,
        description="Patient ID from the Practice Management System",
    )


class PatientCreate(PatientBase):
    """Fields required to create a new patient."""

    first_name: str = Field(..., min_length=1, max_length=100)
    last_name: str = Field(..., min_length=1, max_length=100)
    date_of_birth: date = Field(..., description="Patient date of birth")
    ssn_last_four: Optional[str] = Field(
        default=None,
        min_length=4,
        max_length=4,
        pattern=r"^\d{4}$",
        description="Last 4 digits of SSN (optional)",
    )


class PatientUpdate(BaseModel):
    """Fields that can be updated on an existing patient."""

    first_name: Optional[str] = Field(default=None, min_length=1, max_length=100)
    last_name: Optional[str] = Field(default=None, min_length=1, max_length=100)
    date_of_birth: Optional[date] = None
    ssn_last_four: Optional[str] = Field(
        default=None,
        min_length=4,
        max_length=4,
        pattern=r"^\d{4}$",
    )
    external_id: Optional[str] = None


class Patient(PatientBase):
    """
    Complete patient record as returned from the database.

    PHI fields have been decrypted by the data access layer.
    """

    model_config = ConfigDict(from_attributes=True)

    id: str = Field(..., description="Unique patient identifier (UUID)")
    first_name: str
    last_name: str
    date_of_birth: date
    ssn_last_four: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    @property
    def full_name(self) -> str:
        """Get patient's full name."""
        return f"{self.first_name} {self.last_name}"

    @property
    def age(self) -> int:
        """Calculate patient's current age."""
        today = date.today()
        return (
            today.year
            - self.date_of_birth.year
            - (
                (today.month, today.day)
                < (self.date_of_birth.month, self.date_of_birth.day)
            )
        )

    def format_dob(self, format_str: str = "%m/%d/%Y") -> str:
        """Format date of birth for display."""
        return self.date_of_birth.strftime(format_str)


class PatientWithInsurance(Patient):
    """Patient with their insurance information included."""

    insurance_plans: list["InsurancePlanSummary"] = Field(default_factory=list)

    @property
    def primary_insurance(self) -> Optional["InsurancePlanSummary"]:
        """Get the primary insurance plan."""
        for plan in self.insurance_plans:
            if plan.is_primary:
                return plan
        return self.insurance_plans[0] if self.insurance_plans else None


class InsurancePlanSummary(BaseModel):
    """Summary of insurance plan for patient display."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    payer_name: str
    subscriber_id: str
    group_number: Optional[str] = None
    is_primary: bool = True
    relationship: str = "self"


# Update forward reference
PatientWithInsurance.model_rebuild()
