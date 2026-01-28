"""
Dental benefits and coverage data models.

Represents the detailed benefit information extracted from EDI or scraping.
"""

from datetime import date
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field

from src.config.constants import FrequencyType, ProcedureCategory


class BenefitLimitation(BaseModel):
    """
    A frequency or coverage limitation for a procedure category.

    Examples:
    - Prophy: 2 per calendar year
    - FMX: 1 per 60 months
    - Crowns: 1 per tooth per 60 months
    """

    model_config = ConfigDict(from_attributes=True)

    id: Optional[str] = None
    category: str = Field(..., description="Procedure category (e.g., 'prophy', 'fmx')")
    cdt_code_pattern: Optional[str] = Field(
        default=None,
        description="CDT code(s) this limitation applies to",
    )

    # Frequency rule
    frequency_rule: str = Field(
        ...,
        description="Human-readable frequency (e.g., '2 per calendar year')",
    )
    frequency_type: FrequencyType = FrequencyType.PER_CALENDAR_YEAR
    frequency_months: Optional[int] = Field(
        default=None,
        description="Frequency period in months (e.g., 12 for annual)",
    )
    frequency_count: int = Field(
        default=1,
        description="Number allowed in frequency period",
    )

    # Age limits
    age_limit_min: Optional[int] = None
    age_limit_max: Optional[int] = None

    # Tooth/quadrant specific
    tooth_specific: bool = False
    quadrant_specific: bool = False

    # History tracking
    last_service_date: Optional[date] = None
    services_used: int = 0
    next_eligible_date: Optional[date] = None

    notes: Optional[str] = None

    def is_eligible(self, check_date: Optional[date] = None, patient_age: Optional[int] = None) -> bool:
        """
        Check if patient is eligible for this service.

        Args:
            check_date: Date to check eligibility for (defaults to today).
            patient_age: Patient's age for age-limited benefits.

        Returns:
            True if eligible for this service.
        """
        check_date = check_date or date.today()

        # Check age limits
        if patient_age is not None:
            if self.age_limit_min and patient_age < self.age_limit_min:
                return False
            if self.age_limit_max and patient_age > self.age_limit_max:
                return False

        # Check frequency
        if self.next_eligible_date and check_date < self.next_eligible_date:
            return False

        return True


class Benefits(BaseModel):
    """
    Complete dental benefits information for a patient.

    Represents a point-in-time snapshot of coverage.
    """

    model_config = ConfigDict(from_attributes=True)

    id: Optional[str] = None
    verification_id: Optional[str] = None

    # Plan year
    plan_year_start: Optional[date] = None
    plan_year_end: Optional[date] = None

    # ==========================================================================
    # Deductibles
    # ==========================================================================
    deductible_individual_total: Optional[Decimal] = Field(
        default=None,
        description="Individual deductible amount",
    )
    deductible_individual_remaining: Optional[Decimal] = Field(
        default=None,
        description="Remaining individual deductible",
    )
    deductible_individual_met: Optional[Decimal] = Field(
        default=None,
        description="Amount of deductible already met",
    )
    deductible_family_total: Optional[Decimal] = None
    deductible_family_remaining: Optional[Decimal] = None
    deductible_applies_to_preventive: bool = Field(
        default=False,
        description="Whether deductible applies to preventive services",
    )

    # ==========================================================================
    # Annual Maximums
    # ==========================================================================
    annual_max_total: Optional[Decimal] = Field(
        default=None,
        description="Annual maximum benefit amount",
    )
    annual_max_remaining: Optional[Decimal] = Field(
        default=None,
        description="Remaining annual maximum (CRITICAL FIELD)",
    )
    annual_max_used: Optional[Decimal] = Field(
        default=None,
        description="Amount of annual max already used",
    )

    # ==========================================================================
    # Orthodontic Benefits
    # ==========================================================================
    ortho_lifetime_max: Optional[Decimal] = None
    ortho_lifetime_remaining: Optional[Decimal] = None
    ortho_coverage_percent: Optional[int] = None
    ortho_age_limit: Optional[int] = Field(
        default=None,
        description="Maximum age for orthodontic coverage",
    )

    # ==========================================================================
    # Coverage Percentages by Category
    # ==========================================================================
    coverage_preventive: Optional[int] = Field(
        default=None,
        ge=0,
        le=100,
        description="Coverage % for preventive (D0100-D1999)",
    )
    coverage_basic: Optional[int] = Field(
        default=None,
        ge=0,
        le=100,
        description="Coverage % for basic (D2000-D2999)",
    )
    coverage_major: Optional[int] = Field(
        default=None,
        ge=0,
        le=100,
        description="Coverage % for major (D5000-D6999)",
    )
    coverage_periodontics: Optional[int] = Field(
        default=None,
        ge=0,
        le=100,
        description="Coverage % for perio (D4000-D4999)",
    )
    coverage_endodontics: Optional[int] = Field(
        default=None,
        ge=0,
        le=100,
        description="Coverage % for endo (D3000-D3999)",
    )
    coverage_oral_surgery: Optional[int] = Field(
        default=None,
        ge=0,
        le=100,
        description="Coverage % for oral surgery (D7000-D7999)",
    )
    coverage_implants: Optional[int] = Field(
        default=None,
        ge=0,
        le=100,
        description="Coverage % for implants",
    )

    # ==========================================================================
    # Important Clauses and Flags
    # ==========================================================================
    missing_tooth_clause: bool = Field(
        default=False,
        description="If True, pre-existing missing teeth not covered",
    )
    waiting_period_basic_months: Optional[int] = None
    waiting_period_major_months: Optional[int] = None
    waiting_period_ortho_months: Optional[int] = None

    # ==========================================================================
    # Network Information
    # ==========================================================================
    in_network: Optional[bool] = None
    ppo_fee_schedule: Optional[str] = None

    # ==========================================================================
    # Frequency Limitations
    # ==========================================================================
    limitations: list[BenefitLimitation] = Field(default_factory=list)

    def get_coverage_percent(self, category: ProcedureCategory) -> Optional[int]:
        """Get coverage percentage for a procedure category."""
        mapping = {
            ProcedureCategory.DIAGNOSTIC: self.coverage_preventive,
            ProcedureCategory.PREVENTIVE: self.coverage_preventive,
            ProcedureCategory.RESTORATIVE: self.coverage_basic,
            ProcedureCategory.ENDODONTICS: self.coverage_endodontics or self.coverage_major,
            ProcedureCategory.PERIODONTICS: self.coverage_periodontics or self.coverage_basic,
            ProcedureCategory.PROSTHODONTICS_REMOVABLE: self.coverage_major,
            ProcedureCategory.PROSTHODONTICS_FIXED: self.coverage_major,
            ProcedureCategory.ORAL_SURGERY: self.coverage_oral_surgery or self.coverage_major,
            ProcedureCategory.ORTHODONTICS: self.ortho_coverage_percent,
        }
        return mapping.get(category)

    def get_limitation(self, category: str) -> Optional[BenefitLimitation]:
        """Get limitation for a specific category."""
        for limit in self.limitations:
            if limit.category.lower() == category.lower():
                return limit
        return None

    def has_remaining_benefits(self) -> bool:
        """Check if there are any remaining benefits."""
        if self.annual_max_remaining is not None:
            return self.annual_max_remaining > 0
        return True  # Assume yes if unknown


class ServiceHistory(BaseModel):
    """Historical service/procedure record."""

    model_config = ConfigDict(from_attributes=True)

    id: Optional[str] = None
    patient_id: str
    insurance_plan_id: str
    cdt_code: str
    service_date: date
    tooth_number: Optional[str] = None
    quadrant: Optional[str] = None
    provider_name: Optional[str] = None
    claim_status: Optional[str] = None
    source: str = "manual"  # 'edi', 'scraper', 'manual', 'pms'
    created_at: Optional[date] = None


class ProcedureEstimate(BaseModel):
    """Cost estimate for a single procedure."""

    cdt_code: str
    description: str
    fee: Decimal
    coverage_percent: int
    deductible_applied: Decimal = Decimal("0")
    insurance_pays: Decimal
    patient_pays: Decimal

    @property
    def total_cost(self) -> Decimal:
        """Total cost (should equal fee)."""
        return self.insurance_pays + self.patient_pays


class TreatmentEstimate(BaseModel):
    """Complete treatment plan cost estimate."""

    patient_id: str
    procedures: list[ProcedureEstimate] = Field(default_factory=list)
    total_fee: Decimal = Decimal("0")
    insurance_estimate: Decimal = Decimal("0")
    patient_estimate: Decimal = Decimal("0")
    deductible_applies: Decimal = Decimal("0")

    # Warnings
    exceeds_annual_max: bool = False
    annual_max_remaining_after: Optional[Decimal] = None
    warnings: list[str] = Field(default_factory=list)

    def add_warning(self, message: str) -> None:
        """Add a warning message."""
        if message not in self.warnings:
            self.warnings.append(message)
