"""
Insurance and payer data models.

Represents insurance plans, payers, and their configurations.
"""

from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, HttpUrl

from src.config.constants import MFAType, VerificationMethod


class PayerBase(BaseModel):
    """Base payer fields."""

    name: str = Field(..., min_length=1, max_length=200)
    payer_id_edi: Optional[str] = Field(
        default=None,
        description="EDI payer identifier for 270/271 transactions",
    )
    portal_url: Optional[str] = Field(
        default=None,
        description="URL of the payer's provider portal",
    )
    verification_method: VerificationMethod = Field(
        default=VerificationMethod.MANUAL,
        description="Preferred verification method for this payer",
    )
    edi_reliability_score: int = Field(
        default=50,
        ge=0,
        le=100,
        description="0-100 score of EDI data completeness",
    )
    requires_mfa: bool = Field(
        default=False,
        description="Whether portal login requires MFA",
    )
    mfa_type: MFAType = Field(
        default=MFAType.NONE,
        description="Type of MFA used by the portal",
    )
    notes: Optional[str] = None


class PayerCreate(PayerBase):
    """Fields required to create a new payer."""

    pass


class PayerUpdate(BaseModel):
    """Fields that can be updated on a payer."""

    name: Optional[str] = None
    payer_id_edi: Optional[str] = None
    portal_url: Optional[str] = None
    verification_method: Optional[VerificationMethod] = None
    edi_reliability_score: Optional[int] = Field(default=None, ge=0, le=100)
    requires_mfa: Optional[bool] = None
    mfa_type: Optional[MFAType] = None
    notes: Optional[str] = None


class Payer(PayerBase):
    """Complete payer record."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    created_at: datetime

    def supports_edi(self) -> bool:
        """Check if payer supports EDI verification."""
        return self.payer_id_edi is not None and self.verification_method in (
            VerificationMethod.EDI,
            VerificationMethod.HYBRID,
        )

    def supports_scraping(self) -> bool:
        """Check if payer supports portal scraping."""
        return self.portal_url is not None and self.verification_method in (
            VerificationMethod.SCRAPE,
            VerificationMethod.HYBRID,
        )


class InsurancePlanBase(BaseModel):
    """Base insurance plan fields."""

    relationship: str = Field(
        default="self",
        description="Relationship of patient to subscriber",
    )
    is_primary: bool = Field(
        default=True,
        description="Whether this is the primary insurance",
    )
    effective_date: Optional[date] = None
    termination_date: Optional[date] = None


class InsurancePlanCreate(InsurancePlanBase):
    """Fields required to create a new insurance plan."""

    patient_id: str
    payer_id: str
    subscriber_id: str = Field(..., min_length=1, description="Subscriber/Member ID")
    group_number: Optional[str] = None


class InsurancePlanUpdate(BaseModel):
    """Fields that can be updated on an insurance plan."""

    subscriber_id: Optional[str] = None
    group_number: Optional[str] = None
    relationship: Optional[str] = None
    is_primary: Optional[bool] = None
    effective_date: Optional[date] = None
    termination_date: Optional[date] = None


class InsurancePlan(InsurancePlanBase):
    """
    Complete insurance plan record.

    Subscriber ID and group number are decrypted from the database.
    """

    model_config = ConfigDict(from_attributes=True)

    id: str
    patient_id: str
    payer_id: str
    subscriber_id: str
    group_number: Optional[str] = None
    created_at: datetime

    # Joined fields (populated when fetching with payer)
    payer: Optional[Payer] = None

    @property
    def payer_name(self) -> str:
        """Get payer name if payer is loaded."""
        return self.payer.name if self.payer else "Unknown"

    def is_active(self, check_date: Optional[date] = None) -> bool:
        """
        Check if the plan is active on a given date.

        Args:
            check_date: Date to check. Defaults to today.

        Returns:
            True if coverage is active on the check date.
        """
        check_date = check_date or date.today()

        if self.effective_date and check_date < self.effective_date:
            return False

        if self.termination_date and check_date > self.termination_date:
            return False

        return True


class PortalCredentials(BaseModel):
    """
    Portal login credentials for a payer.

    SECURITY: Password is stored in OS keyring, not in this model or database.
    """

    model_config = ConfigDict(from_attributes=True)

    id: str
    payer_id: str
    username: str
    totp_secret: Optional[str] = Field(
        default=None,
        description="TOTP secret for MFA automation (encrypted in DB)",
    )
    last_login: Optional[datetime] = None
    login_failures: int = 0
    is_locked: bool = False
    notes: Optional[str] = None
    created_at: datetime

    def is_usable(self) -> bool:
        """Check if credentials can be used for login."""
        return not self.is_locked and self.login_failures < 5
