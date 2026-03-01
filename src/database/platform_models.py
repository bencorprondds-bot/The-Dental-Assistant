"""
Expanded ORM models for the full dental practice management platform.

These models cover: multi-tenant offices, phone system, scheduling,
onboarding, records, education, outcomes, marketing, website, and benchmarking.

All PHI fields are encrypted at the application layer via EncryptionService.
"""

from datetime import date, datetime
from decimal import Decimal
from typing import List, Optional

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    LargeBinary,
    Numeric,
    String,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.database.models import Base, generate_uuid


# =============================================================================
# Multi-Tenant: Offices
# =============================================================================


class OfficeModel(Base):
    """
    Dental office / practice. The top-level tenant for multi-tenant isolation.

    Every other entity is scoped to an office_id.
    """

    __tablename__ = "offices"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    slug: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)

    # Location
    address_line1: Mapped[str] = mapped_column(String(200), nullable=False)
    address_line2: Mapped[Optional[str]] = mapped_column(String(200))
    city: Mapped[str] = mapped_column(String(100), nullable=False)
    state: Mapped[str] = mapped_column(String(2), nullable=False)
    zip_code: Mapped[str] = mapped_column(String(10), nullable=False)
    phone: Mapped[str] = mapped_column(String(20), nullable=False)
    email: Mapped[Optional[str]] = mapped_column(String(200))
    website_url: Mapped[Optional[str]] = mapped_column(String(500))
    timezone: Mapped[str] = mapped_column(String(50), default="America/Chicago")

    # Practice profile
    practice_type: Mapped[str] = mapped_column(
        String(50), default="general"
    )  # general, pediatric, ortho, perio, endo, oral_surgery, cosmetic, multi_specialty
    npi_number: Mapped[Optional[str]] = mapped_column(String(20))
    tax_id_encrypted: Mapped[Optional[bytes]] = mapped_column(LargeBinary)

    # AI personality configuration
    ai_personality: Mapped[str] = mapped_column(
        String(50), default="warm_professional"
    )  # warm_professional, clinical, friendly_casual, high_tech
    ai_greeting: Mapped[Optional[str]] = mapped_column(Text)
    ai_voice_id: Mapped[str] = mapped_column(String(100), default="Polly.Joanna")

    # Twilio phone number for this office
    twilio_phone_number: Mapped[Optional[str]] = mapped_column(String(20))

    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=func.now(), onupdate=func.now(), nullable=False
    )

    # Relationships
    providers: Mapped[List["ProviderModel"]] = relationship(
        back_populates="office", cascade="all, delete-orphan"
    )
    staff_members: Mapped[List["StaffModel"]] = relationship(
        back_populates="office", cascade="all, delete-orphan"
    )
    office_settings: Mapped[Optional["OfficeSettingsModel"]] = relationship(
        back_populates="office", uselist=False, cascade="all, delete-orphan"
    )


class OfficeSettingsModel(Base):
    """Per-office configuration: hours, procedures offered, insurance plans accepted, etc."""

    __tablename__ = "office_settings"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    office_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("offices.id", ondelete="CASCADE"), nullable=False, unique=True
    )

    # Operating hours (JSON string: {"monday": {"open": "08:00", "close": "17:00"}, ...})
    operating_hours_json: Mapped[Optional[str]] = mapped_column(Text)

    # Accepted insurance plans (JSON array of payer IDs)
    accepted_insurance_json: Mapped[Optional[str]] = mapped_column(Text)

    # Procedures offered (JSON array of CDT code ranges/categories)
    procedures_offered_json: Mapped[Optional[str]] = mapped_column(Text)

    # Financial policies
    accepts_cash_patients: Mapped[bool] = mapped_column(Boolean, default=True)
    offers_payment_plans: Mapped[bool] = mapped_column(Boolean, default=True)
    payment_plan_provider: Mapped[Optional[str]] = mapped_column(String(100))

    # Emergency handling
    after_hours_message: Mapped[Optional[str]] = mapped_column(Text)
    emergency_contact_number: Mapped[Optional[str]] = mapped_column(String(20))
    on_call_provider_id: Mapped[Optional[str]] = mapped_column(String(36))

    # Referral preferences (JSON: {"oral_surgery": "Dr. Smith", ...})
    referral_preferences_json: Mapped[Optional[str]] = mapped_column(Text)

    office: Mapped["OfficeModel"] = relationship(back_populates="office_settings")


class ProviderModel(Base):
    """Dentists and hygienists within an office."""

    __tablename__ = "providers"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    office_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("offices.id", ondelete="CASCADE"), nullable=False
    )

    first_name: Mapped[str] = mapped_column(String(100), nullable=False)
    last_name: Mapped[str] = mapped_column(String(100), nullable=False)
    credentials: Mapped[str] = mapped_column(String(50), default="DDS")
    npi_number: Mapped[Optional[str]] = mapped_column(String(20))
    specialty: Mapped[str] = mapped_column(String(50), default="general")
    bio: Mapped[Optional[str]] = mapped_column(Text)

    # Schedule configuration
    default_appointment_duration: Mapped[int] = mapped_column(Integer, default=60)
    schedule_template_json: Mapped[Optional[str]] = mapped_column(Text)

    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now(), nullable=False)

    office: Mapped["OfficeModel"] = relationship(back_populates="providers")

    __table_args__ = (Index("idx_providers_office", "office_id"),)


class StaffModel(Base):
    """Front desk and administrative staff members."""

    __tablename__ = "staff"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    office_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("offices.id", ondelete="CASCADE"), nullable=False
    )

    first_name: Mapped[str] = mapped_column(String(100), nullable=False)
    last_name: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str] = mapped_column(String(200), nullable=False)
    phone: Mapped[Optional[str]] = mapped_column(String(20))
    role: Mapped[str] = mapped_column(String(50), default="front_desk")
    extension: Mapped[Optional[str]] = mapped_column(String(10))

    # Handoff configuration
    can_receive_handoffs: Mapped[bool] = mapped_column(Boolean, default=True)
    handoff_priority: Mapped[int] = mapped_column(Integer, default=1)

    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now(), nullable=False)

    office: Mapped["OfficeModel"] = relationship(back_populates="staff_members")

    __table_args__ = (Index("idx_staff_office", "office_id"),)


# =============================================================================
# Phone System
# =============================================================================


class PhoneCallModel(Base):
    """Phone call records — both AI-handled and staff-handled."""

    __tablename__ = "phone_calls"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    office_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("offices.id", ondelete="CASCADE"), nullable=False
    )
    call_sid: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)

    direction: Mapped[str] = mapped_column(
        String(10),
        CheckConstraint("direction IN ('inbound', 'outbound')"),
        nullable=False,
    )
    from_number: Mapped[str] = mapped_column(String(20), nullable=False)
    to_number: Mapped[str] = mapped_column(String(20), nullable=False)

    # Patient identification (may be NULL if caller not yet identified)
    patient_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("patients.id"))

    # Call handling
    status: Mapped[str] = mapped_column(String(20), default="in_progress")
    disposition: Mapped[Optional[str]] = mapped_column(
        String(30),
        CheckConstraint(
            "disposition IN ('ai_resolved', 'handoff_to_staff', 'voicemail', "
            "'abandoned', 'callback_scheduled')"
        ),
    )
    primary_intent: Mapped[Optional[str]] = mapped_column(String(50))

    # Timing
    started_at: Mapped[datetime] = mapped_column(DateTime, default=func.now(), nullable=False)
    ended_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
    duration_seconds: Mapped[Optional[int]] = mapped_column(Integer)

    # Recording (HIPAA: encrypted path reference)
    recording_url_encrypted: Mapped[Optional[bytes]] = mapped_column(LargeBinary)

    # AI conversation summary
    conversation_summary: Mapped[Optional[str]] = mapped_column(Text)

    # Quality
    satisfaction_score: Mapped[Optional[int]] = mapped_column(Integer)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now(), nullable=False)

    # Relationships
    transcript: Mapped[Optional["CallTranscriptModel"]] = relationship(
        back_populates="phone_call", uselist=False, cascade="all, delete-orphan"
    )
    handoff: Mapped[Optional["CallHandoffModel"]] = relationship(
        back_populates="phone_call", uselist=False, cascade="all, delete-orphan"
    )

    __table_args__ = (
        Index("idx_calls_office", "office_id"),
        Index("idx_calls_patient", "patient_id"),
        Index("idx_calls_started", "started_at"),
    )


class CallTranscriptModel(Base):
    """Full call transcript with speaker diarization."""

    __tablename__ = "call_transcripts"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    phone_call_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("phone_calls.id", ondelete="CASCADE"), nullable=False, unique=True
    )

    # Encrypted transcript (contains PHI)
    transcript_encrypted: Mapped[bytes] = mapped_column(LargeBinary, nullable=False)

    # Intent classifications detected during the call
    intents_json: Mapped[Optional[str]] = mapped_column(Text)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now(), nullable=False)

    phone_call: Mapped["PhoneCallModel"] = relationship(back_populates="transcript")


class CallHandoffModel(Base):
    """Records of call handoffs from AI to staff."""

    __tablename__ = "call_handoffs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    phone_call_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("phone_calls.id", ondelete="CASCADE"), nullable=False, unique=True
    )

    reason: Mapped[str] = mapped_column(String(50), nullable=False)
    context_summary: Mapped[str] = mapped_column(Text, nullable=False)
    suggested_action: Mapped[Optional[str]] = mapped_column(Text)

    # Staff handling
    staff_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("staff.id"))
    accepted_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
    resolved_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
    resolution_notes: Mapped[Optional[str]] = mapped_column(Text)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now(), nullable=False)

    phone_call: Mapped["PhoneCallModel"] = relationship(back_populates="handoff")

    __table_args__ = (Index("idx_handoffs_staff", "staff_id"),)


# =============================================================================
# Scheduling
# =============================================================================


class AppointmentModel(Base):
    """Appointment records."""

    __tablename__ = "appointments"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    office_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("offices.id", ondelete="CASCADE"), nullable=False
    )
    patient_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("patients.id", ondelete="CASCADE"), nullable=False
    )
    provider_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("providers.id"), nullable=False
    )

    start_time: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    end_time: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    duration_minutes: Mapped[int] = mapped_column(Integer, nullable=False)

    status: Mapped[str] = mapped_column(
        String(20),
        CheckConstraint(
            "status IN ('scheduled', 'confirmed', 'checked_in', 'in_progress', "
            "'completed', 'cancelled', 'no_show', 'rescheduled')"
        ),
        default="scheduled",
    )

    # Procedure info
    procedure_codes_json: Mapped[Optional[str]] = mapped_column(Text)
    notes: Mapped[Optional[str]] = mapped_column(Text)

    # Source tracking (how was this booked?)
    source: Mapped[str] = mapped_column(
        String(20),
        CheckConstraint("source IN ('manual', 'ai_phone', 'online', 'waitlist', 'recall')"),
        default="manual",
    )

    # Reminders
    reminder_sent: Mapped[bool] = mapped_column(Boolean, default=False)
    confirmation_received: Mapped[bool] = mapped_column(Boolean, default=False)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=func.now(), onupdate=func.now(), nullable=False
    )

    __table_args__ = (
        Index("idx_appointments_office_date", "office_id", "start_time"),
        Index("idx_appointments_patient", "patient_id"),
        Index("idx_appointments_provider", "provider_id"),
        Index("idx_appointments_status", "status"),
    )


class WaitlistEntryModel(Base):
    """Smart waitlist for patients wanting earlier appointments."""

    __tablename__ = "waitlist_entries"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    office_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("offices.id", ondelete="CASCADE"), nullable=False
    )
    patient_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("patients.id", ondelete="CASCADE"), nullable=False
    )

    preferred_provider_id: Mapped[Optional[str]] = mapped_column(
        String(36), ForeignKey("providers.id")
    )
    preferred_days_json: Mapped[Optional[str]] = mapped_column(Text)
    preferred_time_range: Mapped[Optional[str]] = mapped_column(String(50))
    procedure_codes_json: Mapped[Optional[str]] = mapped_column(Text)

    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now(), nullable=False)

    __table_args__ = (Index("idx_waitlist_office", "office_id"),)


# =============================================================================
# Patient Onboarding
# =============================================================================


class IntakeFormModel(Base):
    """Digital intake form submissions."""

    __tablename__ = "intake_forms"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    office_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("offices.id", ondelete="CASCADE"), nullable=False
    )
    patient_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("patients.id"))

    form_type: Mapped[str] = mapped_column(String(50), nullable=False)
    form_data_encrypted: Mapped[bytes] = mapped_column(LargeBinary, nullable=False)
    status: Mapped[str] = mapped_column(
        String(20),
        CheckConstraint("status IN ('pending', 'submitted', 'reviewed', 'archived')"),
        default="pending",
    )

    submitted_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
    reviewed_by: Mapped[Optional[str]] = mapped_column(String(100))
    reviewed_at: Mapped[Optional[datetime]] = mapped_column(DateTime)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now(), nullable=False)

    __table_args__ = (Index("idx_intake_office", "office_id"),)


class ConsentRecordModel(Base):
    """Digital consent forms with e-signatures."""

    __tablename__ = "consent_records"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    office_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("offices.id", ondelete="CASCADE"), nullable=False
    )
    patient_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("patients.id", ondelete="CASCADE"), nullable=False
    )

    consent_type: Mapped[str] = mapped_column(String(100), nullable=False)
    consent_text: Mapped[str] = mapped_column(Text, nullable=False)
    signature_data_encrypted: Mapped[Optional[bytes]] = mapped_column(LargeBinary)

    signed_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
    ip_address: Mapped[Optional[str]] = mapped_column(String(50))

    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now(), nullable=False)

    __table_args__ = (Index("idx_consent_patient", "patient_id"),)


# =============================================================================
# Medical/Dental Records Centralization
# =============================================================================


class RecordRequestModel(Base):
    """Track record requests sent to previous providers."""

    __tablename__ = "record_requests"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    office_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("offices.id", ondelete="CASCADE"), nullable=False
    )
    patient_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("patients.id", ondelete="CASCADE"), nullable=False
    )

    previous_provider_name: Mapped[str] = mapped_column(String(200), nullable=False)
    previous_provider_fax: Mapped[Optional[str]] = mapped_column(String(20))
    previous_provider_email: Mapped[Optional[str]] = mapped_column(String(200))
    previous_provider_fhir_endpoint: Mapped[Optional[str]] = mapped_column(String(500))

    request_method: Mapped[str] = mapped_column(
        String(20),
        CheckConstraint("request_method IN ('fax', 'email', 'fhir', 'manual')"),
    )
    status: Mapped[str] = mapped_column(
        String(20),
        CheckConstraint("status IN ('sent', 'received', 'failed', 'partial')"),
        default="sent",
    )

    sent_at: Mapped[datetime] = mapped_column(DateTime, default=func.now(), nullable=False)
    received_at: Mapped[Optional[datetime]] = mapped_column(DateTime)

    __table_args__ = (Index("idx_record_requests_patient", "patient_id"),)


class ExternalRecordModel(Base):
    """Ingested records from external sources."""

    __tablename__ = "external_records"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    office_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("offices.id", ondelete="CASCADE"), nullable=False
    )
    patient_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("patients.id", ondelete="CASCADE"), nullable=False
    )
    record_request_id: Mapped[Optional[str]] = mapped_column(
        String(36), ForeignKey("record_requests.id")
    )

    record_type: Mapped[str] = mapped_column(String(50), nullable=False)
    source_provider: Mapped[str] = mapped_column(String(200), nullable=False)
    source_format: Mapped[str] = mapped_column(
        String(20),
        CheckConstraint("source_format IN ('pdf', 'ccd', 'fhir', 'dicom', 'other')"),
    )

    # Raw document (encrypted)
    raw_content_encrypted: Mapped[Optional[bytes]] = mapped_column(LargeBinary)

    # AI-extracted structured data (encrypted JSON)
    parsed_data_encrypted: Mapped[Optional[bytes]] = mapped_column(LargeBinary)

    # Flags raised during parsing
    flags_json: Mapped[Optional[str]] = mapped_column(Text)

    ingested_at: Mapped[datetime] = mapped_column(DateTime, default=func.now(), nullable=False)

    __table_args__ = (Index("idx_external_records_patient", "patient_id"),)


class MedicalHistoryItemModel(Base):
    """Structured medical history items (conditions, medications, allergies)."""

    __tablename__ = "medical_history_items"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    patient_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("patients.id", ondelete="CASCADE"), nullable=False
    )

    category: Mapped[str] = mapped_column(
        String(30),
        CheckConstraint("category IN ('condition', 'medication', 'allergy', 'surgery', 'other')"),
        nullable=False,
    )
    description_encrypted: Mapped[bytes] = mapped_column(LargeBinary, nullable=False)
    icd_code: Mapped[Optional[str]] = mapped_column(String(20))
    onset_date: Mapped[Optional[date]] = mapped_column(Date)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    source: Mapped[str] = mapped_column(String(50), default="patient_reported")
    clinical_significance: Mapped[Optional[str]] = mapped_column(
        String(20)
    )  # high, medium, low

    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now(), nullable=False)

    __table_args__ = (Index("idx_medical_history_patient", "patient_id"),)


# =============================================================================
# Patient Education
# =============================================================================


class EducationContentModel(Base):
    """Library of educational materials."""

    __tablename__ = "education_content"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)

    title: Mapped[str] = mapped_column(String(200), nullable=False)
    content_type: Mapped[str] = mapped_column(
        String(30),
        CheckConstraint(
            "content_type IN ('procedure_info', 'post_op_care', 'condition_info', "
            "'preventive_care', 'pre_visit', 'financial')"
        ),
    )
    procedure_codes_json: Mapped[Optional[str]] = mapped_column(Text)
    content_body: Mapped[str] = mapped_column(Text, nullable=False)
    language: Mapped[str] = mapped_column(String(10), default="en")
    literacy_level: Mapped[str] = mapped_column(
        String(20), default="standard"
    )  # simple, standard, clinical

    is_ai_generated: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now(), nullable=False)


class EducationSessionModel(Base):
    """Tracks what education was sent to which patient."""

    __tablename__ = "education_sessions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    office_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("offices.id", ondelete="CASCADE"), nullable=False
    )
    patient_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("patients.id", ondelete="CASCADE"), nullable=False
    )
    content_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("education_content.id"), nullable=False
    )

    delivery_method: Mapped[str] = mapped_column(
        String(20),
        CheckConstraint("delivery_method IN ('sms', 'email', 'portal', 'in_office', 'phone')"),
    )
    delivered_at: Mapped[datetime] = mapped_column(DateTime, default=func.now(), nullable=False)
    opened_at: Mapped[Optional[datetime]] = mapped_column(DateTime)

    __table_args__ = (Index("idx_education_sessions_patient", "patient_id"),)


# =============================================================================
# Outcome Optimization
# =============================================================================


class TreatmentOutcomeModel(Base):
    """Track treatment outcomes over time."""

    __tablename__ = "treatment_outcomes"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    office_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("offices.id", ondelete="CASCADE"), nullable=False
    )
    patient_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("patients.id", ondelete="CASCADE"), nullable=False
    )
    provider_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("providers.id"), nullable=False
    )

    procedure_code: Mapped[str] = mapped_column(String(10), nullable=False)
    tooth_number: Mapped[Optional[str]] = mapped_column(String(10))
    treatment_date: Mapped[date] = mapped_column(Date, nullable=False)

    outcome_status: Mapped[str] = mapped_column(
        String(20),
        CheckConstraint(
            "outcome_status IN ('success', 'complication', 'retreatment', 'monitoring', 'unknown')"
        ),
        default="unknown",
    )
    follow_up_date: Mapped[Optional[date]] = mapped_column(Date)
    notes: Mapped[Optional[str]] = mapped_column(Text)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now(), nullable=False)

    __table_args__ = (
        Index("idx_outcomes_patient", "patient_id"),
        Index("idx_outcomes_provider", "provider_id"),
    )


class SatisfactionSurveyModel(Base):
    """Post-visit patient satisfaction surveys."""

    __tablename__ = "satisfaction_surveys"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    office_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("offices.id", ondelete="CASCADE"), nullable=False
    )
    patient_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("patients.id", ondelete="CASCADE"), nullable=False
    )
    appointment_id: Mapped[Optional[str]] = mapped_column(
        String(36), ForeignKey("appointments.id")
    )

    overall_score: Mapped[int] = mapped_column(Integer, nullable=False)  # 1-10
    nps_score: Mapped[Optional[int]] = mapped_column(Integer)  # -100 to 100
    feedback_text: Mapped[Optional[str]] = mapped_column(Text)
    feedback_sentiment: Mapped[Optional[str]] = mapped_column(String(20))

    submitted_at: Mapped[datetime] = mapped_column(DateTime, default=func.now(), nullable=False)

    __table_args__ = (Index("idx_surveys_office", "office_id"),)


# =============================================================================
# Marketing & SEO
# =============================================================================


class ReviewModel(Base):
    """Aggregated patient reviews from external platforms."""

    __tablename__ = "reviews"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    office_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("offices.id", ondelete="CASCADE"), nullable=False
    )

    platform: Mapped[str] = mapped_column(String(50), nullable=False)  # google, yelp, healthgrades
    external_review_id: Mapped[Optional[str]] = mapped_column(String(200))
    reviewer_name: Mapped[Optional[str]] = mapped_column(String(200))
    rating: Mapped[int] = mapped_column(Integer, nullable=False)
    review_text: Mapped[Optional[str]] = mapped_column(Text)
    review_date: Mapped[date] = mapped_column(Date, nullable=False)

    # AI-generated response
    response_text: Mapped[Optional[str]] = mapped_column(Text)
    response_posted: Mapped[bool] = mapped_column(Boolean, default=False)
    response_posted_at: Mapped[Optional[datetime]] = mapped_column(DateTime)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now(), nullable=False)

    __table_args__ = (Index("idx_reviews_office", "office_id"),)


class MarketingCampaignModel(Base):
    """Marketing campaign records (recall, reactivation, promotional)."""

    __tablename__ = "marketing_campaigns"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    office_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("offices.id", ondelete="CASCADE"), nullable=False
    )

    name: Mapped[str] = mapped_column(String(200), nullable=False)
    campaign_type: Mapped[str] = mapped_column(
        String(30),
        CheckConstraint(
            "campaign_type IN ('recall', 'reactivation', 'new_patient', 'seasonal', 'referral')"
        ),
    )
    channel: Mapped[str] = mapped_column(
        String(20), CheckConstraint("channel IN ('sms', 'email', 'both')"), default="both"
    )
    message_template: Mapped[str] = mapped_column(Text, nullable=False)

    # Targeting
    target_criteria_json: Mapped[Optional[str]] = mapped_column(Text)
    recipients_count: Mapped[int] = mapped_column(Integer, default=0)

    # Performance
    sent_count: Mapped[int] = mapped_column(Integer, default=0)
    opened_count: Mapped[int] = mapped_column(Integer, default=0)
    clicked_count: Mapped[int] = mapped_column(Integer, default=0)
    converted_count: Mapped[int] = mapped_column(Integer, default=0)

    status: Mapped[str] = mapped_column(String(20), default="draft")
    scheduled_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
    sent_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now(), nullable=False)

    __table_args__ = (Index("idx_campaigns_office", "office_id"),)


# =============================================================================
# Website Builder
# =============================================================================


class WebsiteConfigModel(Base):
    """Website configuration for an office."""

    __tablename__ = "website_configs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    office_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("offices.id", ondelete="CASCADE"), nullable=False, unique=True
    )

    domain: Mapped[Optional[str]] = mapped_column(String(200))
    template_id: Mapped[str] = mapped_column(String(50), default="modern_dental")
    color_primary: Mapped[str] = mapped_column(String(7), default="#2563eb")
    color_secondary: Mapped[str] = mapped_column(String(7), default="#1e40af")
    logo_url: Mapped[Optional[str]] = mapped_column(String(500))

    # SEO
    meta_title: Mapped[Optional[str]] = mapped_column(String(200))
    meta_description: Mapped[Optional[str]] = mapped_column(String(500))
    google_business_id: Mapped[Optional[str]] = mapped_column(String(200))

    deployment_status: Mapped[str] = mapped_column(String(20), default="draft")
    last_deployed_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now(), nullable=False)


class WebsitePageModel(Base):
    """Individual website pages (generated + editable)."""

    __tablename__ = "website_pages"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    website_config_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("website_configs.id", ondelete="CASCADE"), nullable=False
    )

    slug: Mapped[str] = mapped_column(String(100), nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    content_html: Mapped[str] = mapped_column(Text, nullable=False)
    is_ai_generated: Mapped[bool] = mapped_column(Boolean, default=True)
    is_published: Mapped[bool] = mapped_column(Boolean, default=False)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=func.now(), onupdate=func.now(), nullable=False
    )


# =============================================================================
# Per-Office Knowledge Base (RAG)
# =============================================================================


class KnowledgeDocumentModel(Base):
    """Source documents for the per-office RAG knowledge base."""

    __tablename__ = "knowledge_documents"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    office_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("offices.id", ondelete="CASCADE"), nullable=False
    )

    title: Mapped[str] = mapped_column(String(200), nullable=False)
    document_type: Mapped[str] = mapped_column(
        String(30),
        CheckConstraint(
            "document_type IN ('sop', 'faq', 'call_script', 'fee_schedule', "
            "'insurance_info', 'office_policy', 'provider_bio', 'procedure_info', 'other')"
        ),
    )
    content: Mapped[str] = mapped_column(Text, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=func.now(), onupdate=func.now(), nullable=False
    )

    __table_args__ = (Index("idx_knowledge_docs_office", "office_id"),)


# =============================================================================
# Benchmarking & Metrics
# =============================================================================


class BenchmarkMetricModel(Base):
    """Time-series metrics for platform performance tracking."""

    __tablename__ = "benchmark_metrics"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    office_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("offices.id", ondelete="CASCADE"), nullable=False
    )

    metric_name: Mapped[str] = mapped_column(String(100), nullable=False)
    metric_value: Mapped[float] = mapped_column(Float, nullable=False)
    metric_unit: Mapped[Optional[str]] = mapped_column(String(30))
    dimension: Mapped[Optional[str]] = mapped_column(String(100))

    recorded_at: Mapped[datetime] = mapped_column(DateTime, default=func.now(), nullable=False)

    __table_args__ = (
        Index("idx_metrics_office_name", "office_id", "metric_name"),
        Index("idx_metrics_recorded", "recorded_at"),
    )


class AlertModel(Base):
    """Triggered alerts when metrics cross thresholds."""

    __tablename__ = "alerts"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    office_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("offices.id", ondelete="CASCADE"), nullable=False
    )

    alert_type: Mapped[str] = mapped_column(String(50), nullable=False)
    severity: Mapped[str] = mapped_column(
        String(20),
        CheckConstraint("severity IN ('info', 'warning', 'critical')"),
        default="warning",
    )
    message: Mapped[str] = mapped_column(Text, nullable=False)
    metric_name: Mapped[Optional[str]] = mapped_column(String(100))
    metric_value: Mapped[Optional[float]] = mapped_column(Float)
    threshold_value: Mapped[Optional[float]] = mapped_column(Float)

    acknowledged: Mapped[bool] = mapped_column(Boolean, default=False)
    acknowledged_by: Mapped[Optional[str]] = mapped_column(String(100))
    acknowledged_at: Mapped[Optional[datetime]] = mapped_column(DateTime)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now(), nullable=False)

    __table_args__ = (Index("idx_alerts_office", "office_id"),)
