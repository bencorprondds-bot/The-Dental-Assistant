"""
SQLAlchemy ORM models for the dental verification platform.

These models define the database schema. PHI fields are stored as encrypted
BLOBs and decrypted at the application layer via the EncryptedField type.
"""

import uuid
from datetime import date, datetime
from decimal import Decimal
from typing import List, Optional

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    LargeBinary,
    Numeric,
    String,
    Text,
    func,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    """Base class for all ORM models."""
    pass


def generate_uuid() -> str:
    """Generate a UUID string for primary keys."""
    return str(uuid.uuid4())


# =============================================================================
# Core Tables
# =============================================================================


class PatientModel(Base):
    """
    Patient records with encrypted PHI fields.

    PHI fields (name, DOB, SSN) are stored as encrypted BLOBs.
    """

    __tablename__ = "patients"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    external_id: Mapped[Optional[str]] = mapped_column(String(50), index=True)

    # Encrypted PHI fields
    first_name_encrypted: Mapped[bytes] = mapped_column(LargeBinary, nullable=False)
    last_name_encrypted: Mapped[bytes] = mapped_column(LargeBinary, nullable=False)
    dob_encrypted: Mapped[bytes] = mapped_column(LargeBinary, nullable=False)
    ssn_last_four_encrypted: Mapped[Optional[bytes]] = mapped_column(LargeBinary)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=func.now(), onupdate=func.now(), nullable=False
    )

    # Relationships
    insurance_plans: Mapped[List["InsurancePlanModel"]] = relationship(
        back_populates="patient", cascade="all, delete-orphan"
    )
    verifications: Mapped[List["VerificationModel"]] = relationship(
        back_populates="patient", cascade="all, delete-orphan"
    )

    __table_args__ = (
        Index("idx_patients_external_id", "external_id"),
    )


class PayerModel(Base):
    """
    Insurance payers (carriers) and their configuration.
    """

    __tablename__ = "payers"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    payer_id_edi: Mapped[Optional[str]] = mapped_column(String(50), index=True)
    portal_url: Mapped[Optional[str]] = mapped_column(String(500))

    verification_method: Mapped[str] = mapped_column(
        String(20),
        CheckConstraint("verification_method IN ('edi', 'scrape', 'hybrid', 'manual')"),
        default="manual",
    )
    edi_reliability_score: Mapped[int] = mapped_column(Integer, default=50)
    requires_mfa: Mapped[bool] = mapped_column(Boolean, default=False)
    mfa_type: Mapped[str] = mapped_column(
        String(20),
        CheckConstraint("mfa_type IN ('totp', 'email', 'sms', 'none')"),
        default="none",
    )
    notes: Mapped[Optional[str]] = mapped_column(Text)

    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=func.now(), nullable=False
    )

    # Relationships
    insurance_plans: Mapped[List["InsurancePlanModel"]] = relationship(
        back_populates="payer"
    )
    portal_credentials: Mapped[Optional["PortalCredentialsModel"]] = relationship(
        back_populates="payer", uselist=False
    )


class InsurancePlanModel(Base):
    """
    Patient insurance plans with encrypted subscriber information.
    """

    __tablename__ = "insurance_plans"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    patient_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("patients.id", ondelete="CASCADE"), nullable=False
    )
    payer_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("payers.id"), nullable=False
    )

    # Encrypted fields
    subscriber_id_encrypted: Mapped[bytes] = mapped_column(LargeBinary, nullable=False)
    group_number_encrypted: Mapped[Optional[bytes]] = mapped_column(LargeBinary)

    relationship: Mapped[str] = mapped_column(
        String(20),
        CheckConstraint("relationship IN ('self', 'spouse', 'child', 'other')"),
        default="self",
    )
    is_primary: Mapped[bool] = mapped_column(Boolean, default=True)
    effective_date: Mapped[Optional[date]] = mapped_column(Date)
    termination_date: Mapped[Optional[date]] = mapped_column(Date)

    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=func.now(), nullable=False
    )

    # Relationships
    patient: Mapped["PatientModel"] = relationship(back_populates="insurance_plans")
    payer: Mapped["PayerModel"] = relationship(back_populates="insurance_plans")
    verifications: Mapped[List["VerificationModel"]] = relationship(
        back_populates="insurance_plan"
    )

    __table_args__ = (
        Index("idx_insurance_plans_patient", "patient_id"),
        Index("idx_insurance_plans_payer", "payer_id"),
    )


class VerificationModel(Base):
    """
    Insurance verification records.

    Each record is a point-in-time snapshot of verified benefits.
    """

    __tablename__ = "verifications"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    patient_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("patients.id", ondelete="CASCADE"), nullable=False
    )
    insurance_plan_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("insurance_plans.id", ondelete="CASCADE"), nullable=False
    )

    verification_date: Mapped[datetime] = mapped_column(
        DateTime, default=func.now(), nullable=False
    )
    status: Mapped[str] = mapped_column(
        String(20),
        CheckConstraint(
            "status IN ('pending', 'in_progress', 'verified', 'partial', 'inactive', 'error', 'manual_required')"
        ),
        default="pending",
    )
    source: Mapped[str] = mapped_column(
        String(20),
        CheckConstraint("source IN ('edi', 'scraper', 'manual', 'hybrid')"),
        default="manual",
    )
    eligibility_status: Mapped[str] = mapped_column(
        String(20),
        CheckConstraint("eligibility_status IN ('active', 'inactive', 'unknown')"),
        default="unknown",
    )

    coverage_effective_date: Mapped[Optional[date]] = mapped_column(Date)
    coverage_termination_date: Mapped[Optional[date]] = mapped_column(Date)

    # Encrypted raw response for audit trail
    raw_response_encrypted: Mapped[Optional[bytes]] = mapped_column(LargeBinary)

    error_message: Mapped[Optional[str]] = mapped_column(Text)
    verified_by: Mapped[str] = mapped_column(String(100), default="system")

    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=func.now(), nullable=False
    )

    # Relationships
    patient: Mapped["PatientModel"] = relationship(back_populates="verifications")
    insurance_plan: Mapped["InsurancePlanModel"] = relationship(
        back_populates="verifications"
    )
    benefits: Mapped[Optional["BenefitsModel"]] = relationship(
        back_populates="verification", uselist=False, cascade="all, delete-orphan"
    )

    __table_args__ = (
        Index("idx_verifications_patient", "patient_id"),
        Index("idx_verifications_date", "verification_date"),
        Index("idx_verifications_status", "status"),
    )


class BenefitsModel(Base):
    """
    Detailed benefit information from a verification.
    """

    __tablename__ = "benefits"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    verification_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("verifications.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
    )

    plan_year_start: Mapped[Optional[date]] = mapped_column(Date)
    plan_year_end: Mapped[Optional[date]] = mapped_column(Date)

    # Deductibles
    deductible_individual_total: Mapped[Optional[Decimal]] = mapped_column(
        Numeric(10, 2)
    )
    deductible_individual_remaining: Mapped[Optional[Decimal]] = mapped_column(
        Numeric(10, 2)
    )
    deductible_individual_met: Mapped[Optional[Decimal]] = mapped_column(Numeric(10, 2))
    deductible_family_total: Mapped[Optional[Decimal]] = mapped_column(Numeric(10, 2))
    deductible_family_remaining: Mapped[Optional[Decimal]] = mapped_column(
        Numeric(10, 2)
    )
    deductible_applies_to_preventive: Mapped[bool] = mapped_column(
        Boolean, default=False
    )

    # Annual Maximums
    annual_max_total: Mapped[Optional[Decimal]] = mapped_column(Numeric(10, 2))
    annual_max_remaining: Mapped[Optional[Decimal]] = mapped_column(Numeric(10, 2))
    annual_max_used: Mapped[Optional[Decimal]] = mapped_column(Numeric(10, 2))

    # Orthodontic Benefits
    ortho_lifetime_max: Mapped[Optional[Decimal]] = mapped_column(Numeric(10, 2))
    ortho_lifetime_remaining: Mapped[Optional[Decimal]] = mapped_column(Numeric(10, 2))
    ortho_coverage_percent: Mapped[Optional[int]] = mapped_column(Integer)
    ortho_age_limit: Mapped[Optional[int]] = mapped_column(Integer)

    # Coverage Percentages
    coverage_preventive: Mapped[Optional[int]] = mapped_column(Integer)
    coverage_basic: Mapped[Optional[int]] = mapped_column(Integer)
    coverage_major: Mapped[Optional[int]] = mapped_column(Integer)
    coverage_periodontics: Mapped[Optional[int]] = mapped_column(Integer)
    coverage_endodontics: Mapped[Optional[int]] = mapped_column(Integer)
    coverage_oral_surgery: Mapped[Optional[int]] = mapped_column(Integer)
    coverage_implants: Mapped[Optional[int]] = mapped_column(Integer)

    # Important Clauses
    missing_tooth_clause: Mapped[bool] = mapped_column(Boolean, default=False)
    waiting_period_basic_months: Mapped[Optional[int]] = mapped_column(Integer)
    waiting_period_major_months: Mapped[Optional[int]] = mapped_column(Integer)
    waiting_period_ortho_months: Mapped[Optional[int]] = mapped_column(Integer)

    # Network
    in_network: Mapped[Optional[bool]] = mapped_column(Boolean)
    ppo_fee_schedule: Mapped[Optional[str]] = mapped_column(String(100))

    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=func.now(), nullable=False
    )

    # Relationships
    verification: Mapped["VerificationModel"] = relationship(back_populates="benefits")
    limitations: Mapped[List["BenefitLimitationModel"]] = relationship(
        back_populates="benefits", cascade="all, delete-orphan"
    )


class BenefitLimitationModel(Base):
    """
    Frequency and coverage limitations for specific procedures.
    """

    __tablename__ = "benefit_limitations"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    benefit_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("benefits.id", ondelete="CASCADE"), nullable=False
    )

    category: Mapped[str] = mapped_column(String(50), nullable=False)
    cdt_code_pattern: Mapped[Optional[str]] = mapped_column(String(100))

    frequency_rule: Mapped[str] = mapped_column(String(100), nullable=False)
    frequency_type: Mapped[str] = mapped_column(String(30), default="per_calendar_year")
    frequency_months: Mapped[Optional[int]] = mapped_column(Integer)
    frequency_count: Mapped[int] = mapped_column(Integer, default=1)

    age_limit_min: Mapped[Optional[int]] = mapped_column(Integer)
    age_limit_max: Mapped[Optional[int]] = mapped_column(Integer)
    tooth_specific: Mapped[bool] = mapped_column(Boolean, default=False)

    last_service_date: Mapped[Optional[date]] = mapped_column(Date)
    next_eligible_date: Mapped[Optional[date]] = mapped_column(Date)
    notes: Mapped[Optional[str]] = mapped_column(Text)

    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=func.now(), nullable=False
    )

    # Relationships
    benefits: Mapped["BenefitsModel"] = relationship(back_populates="limitations")

    __table_args__ = (Index("idx_limitations_benefit", "benefit_id"),)


class ServiceHistoryModel(Base):
    """
    Historical procedure/service records from verification or PMS.
    """

    __tablename__ = "service_history"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    patient_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("patients.id", ondelete="CASCADE"), nullable=False
    )
    insurance_plan_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("insurance_plans.id", ondelete="CASCADE"), nullable=False
    )

    cdt_code: Mapped[str] = mapped_column(String(10), nullable=False)
    service_date: Mapped[date] = mapped_column(Date, nullable=False)
    tooth_number: Mapped[Optional[str]] = mapped_column(String(10))
    quadrant: Mapped[Optional[str]] = mapped_column(String(10))
    provider_name: Mapped[Optional[str]] = mapped_column(String(200))
    claim_status: Mapped[Optional[str]] = mapped_column(String(50))

    source: Mapped[str] = mapped_column(
        String(20),
        CheckConstraint("source IN ('edi', 'scraper', 'manual', 'pms')"),
        default="manual",
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=func.now(), nullable=False
    )

    __table_args__ = (
        Index("idx_service_history_patient", "patient_id"),
        Index("idx_service_history_date", "service_date"),
    )


# =============================================================================
# Audit & Security Tables
# =============================================================================


class AuditLogModel(Base):
    """
    HIPAA-compliant audit log for all PHI access.

    This table should be append-only in production.
    """

    __tablename__ = "audit_log"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    timestamp: Mapped[datetime] = mapped_column(
        DateTime, default=func.now(), nullable=False, index=True
    )
    user_id: Mapped[str] = mapped_column(String(100), nullable=False)
    action: Mapped[str] = mapped_column(String(50), nullable=False)
    resource_type: Mapped[Optional[str]] = mapped_column(String(50))
    resource_id: Mapped[Optional[str]] = mapped_column(String(36))
    ip_address: Mapped[Optional[str]] = mapped_column(String(50))
    details_encrypted: Mapped[Optional[bytes]] = mapped_column(LargeBinary)
    success: Mapped[bool] = mapped_column(Boolean, default=True)

    __table_args__ = (
        Index("idx_audit_timestamp", "timestamp"),
        Index("idx_audit_resource", "resource_type", "resource_id"),
        Index("idx_audit_user", "user_id"),
    )


class PortalCredentialsModel(Base):
    """
    Encrypted portal login credentials.

    NOTE: Passwords should be stored in OS keyring, not here.
    Only username and TOTP secret are stored.
    """

    __tablename__ = "portal_credentials"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    payer_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("payers.id", ondelete="CASCADE"), nullable=False, unique=True
    )

    username_encrypted: Mapped[bytes] = mapped_column(LargeBinary, nullable=False)
    totp_secret_encrypted: Mapped[Optional[bytes]] = mapped_column(LargeBinary)

    last_login: Mapped[Optional[datetime]] = mapped_column(DateTime)
    login_failures: Mapped[int] = mapped_column(Integer, default=0)
    is_locked: Mapped[bool] = mapped_column(Boolean, default=False)
    notes: Mapped[Optional[str]] = mapped_column(Text)

    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=func.now(), nullable=False
    )

    # Relationships
    payer: Mapped["PayerModel"] = relationship(back_populates="portal_credentials")


class ScraperSessionModel(Base):
    """
    Tracks browser scraping sessions for debugging and monitoring.
    """

    __tablename__ = "scraper_sessions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    payer_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("payers.id"), nullable=False
    )

    session_start: Mapped[datetime] = mapped_column(
        DateTime, default=func.now(), nullable=False
    )
    session_end: Mapped[Optional[datetime]] = mapped_column(DateTime)
    status: Mapped[str] = mapped_column(
        String(20),
        CheckConstraint("status IN ('active', 'completed', 'failed', 'timeout')"),
        default="active",
    )

    verifications_attempted: Mapped[int] = mapped_column(Integer, default=0)
    verifications_successful: Mapped[int] = mapped_column(Integer, default=0)
    error_log: Mapped[Optional[str]] = mapped_column(Text)
    cookies_path: Mapped[Optional[str]] = mapped_column(String(500))


# =============================================================================
# Fee Schedule Tables (for reimbursement calculation)
# =============================================================================


class FeeScheduleModel(Base):
    """
    Fee schedules (UCR or payer-specific).
    """

    __tablename__ = "fee_schedules"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    payer_id: Mapped[Optional[str]] = mapped_column(
        String(36), ForeignKey("payers.id")
    )  # NULL for UCR/office fees

    effective_date: Mapped[Optional[date]] = mapped_column(Date)
    expiration_date: Mapped[Optional[date]] = mapped_column(Date)

    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=func.now(), nullable=False
    )

    # Relationships
    entries: Mapped[List["FeeScheduleEntryModel"]] = relationship(
        back_populates="fee_schedule", cascade="all, delete-orphan"
    )


class FeeScheduleEntryModel(Base):
    """
    Individual fee entries within a fee schedule.
    """

    __tablename__ = "fee_schedule_entries"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    fee_schedule_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("fee_schedules.id", ondelete="CASCADE"), nullable=False
    )

    cdt_code: Mapped[str] = mapped_column(String(10), nullable=False)
    fee: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)

    # Relationships
    fee_schedule: Mapped["FeeScheduleModel"] = relationship(back_populates="entries")

    __table_args__ = (
        Index("idx_fee_entries_schedule", "fee_schedule_id"),
        Index("idx_fee_entries_code", "cdt_code"),
    )
