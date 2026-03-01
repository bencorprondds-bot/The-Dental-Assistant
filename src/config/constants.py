"""
Application constants and enumerations.

These values should not change during runtime.
"""

from enum import Enum, auto


# =============================================================================
# Verification Status
# =============================================================================


class VerificationStatus(str, Enum):
    """Status of a verification request."""

    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    VERIFIED = "verified"
    PARTIAL = "partial"  # Some data retrieved, but not complete
    INACTIVE = "inactive"  # Coverage not active
    ERROR = "error"
    MANUAL_REQUIRED = "manual_required"


class EligibilityStatus(str, Enum):
    """Patient eligibility status from payer."""

    ACTIVE = "active"
    INACTIVE = "inactive"
    UNKNOWN = "unknown"


class VerificationSource(str, Enum):
    """Source of verification data."""

    EDI = "edi"
    SCRAPER = "scraper"
    MANUAL = "manual"
    HYBRID = "hybrid"  # EDI + Scraper combined


# =============================================================================
# Payer Configuration
# =============================================================================


class VerificationMethod(str, Enum):
    """Preferred method for verifying with a payer."""

    EDI = "edi"
    SCRAPE = "scrape"
    HYBRID = "hybrid"
    MANUAL = "manual"


class MFAType(str, Enum):
    """Type of multi-factor authentication used by portal."""

    NONE = "none"
    TOTP = "totp"  # Google Authenticator style
    EMAIL = "email"
    SMS = "sms"
    SECURITY_QUESTIONS = "security_questions"


# =============================================================================
# Insurance Relationships
# =============================================================================


class SubscriberRelationship(str, Enum):
    """Relationship of patient to subscriber."""

    SELF = "self"
    SPOUSE = "spouse"
    CHILD = "child"
    OTHER = "other"


# =============================================================================
# Dental Procedure Categories
# =============================================================================


class ProcedureCategory(str, Enum):
    """Categories of dental procedures for coverage mapping."""

    DIAGNOSTIC = "diagnostic"  # D0xxx
    PREVENTIVE = "preventive"  # D1xxx
    RESTORATIVE = "restorative"  # D2xxx
    ENDODONTICS = "endodontics"  # D3xxx
    PERIODONTICS = "periodontics"  # D4xxx
    PROSTHODONTICS_REMOVABLE = "prosthodontics_removable"  # D5xxx
    PROSTHODONTICS_FIXED = "prosthodontics_fixed"  # D6xxx (implants, bridges)
    ORAL_SURGERY = "oral_surgery"  # D7xxx
    ORTHODONTICS = "orthodontics"  # D8xxx
    ADJUNCTIVE = "adjunctive"  # D9xxx


# =============================================================================
# EDI Service Type Codes (270/271)
# =============================================================================


class EDIServiceTypeCode(str, Enum):
    """ANSI X12 Service Type Codes for dental benefits."""

    DENTAL_CARE = "35"  # General dental coverage
    DIAGNOSTIC = "23"
    PERIODONTICS = "24"
    RESTORATIVE = "25"
    ENDODONTICS = "26"
    PROSTHODONTICS = "27"
    ORTHODONTICS = "36"
    DENTAL_ACCIDENT = "37"
    DENTAL_CROWNS = "38"


# =============================================================================
# Frequency Limitation Types
# =============================================================================


class FrequencyType(str, Enum):
    """Common frequency limitation patterns."""

    PER_CALENDAR_YEAR = "per_calendar_year"
    PER_BENEFIT_YEAR = "per_benefit_year"
    PER_MONTHS = "per_months"
    PER_LIFETIME = "per_lifetime"
    PER_TOOTH = "per_tooth"
    PER_QUADRANT = "per_quadrant"


# =============================================================================
# Common CDT Code Patterns
# =============================================================================

# These are approximate ranges - actual categorization should use the first digit
CDT_CATEGORY_RANGES = {
    ProcedureCategory.DIAGNOSTIC: (0, 999),
    ProcedureCategory.PREVENTIVE: (1000, 1999),
    ProcedureCategory.RESTORATIVE: (2000, 2999),
    ProcedureCategory.ENDODONTICS: (3000, 3999),
    ProcedureCategory.PERIODONTICS: (4000, 4999),
    ProcedureCategory.PROSTHODONTICS_REMOVABLE: (5000, 5899),
    ProcedureCategory.PROSTHODONTICS_FIXED: (6000, 6999),
    ProcedureCategory.ORAL_SURGERY: (7000, 7999),
    ProcedureCategory.ORTHODONTICS: (8000, 8999),
    ProcedureCategory.ADJUNCTIVE: (9000, 9999),
}

# Common procedures tracked for frequency limitations
TRACKED_PROCEDURES = {
    "exam_periodic": ["D0120"],
    "exam_comprehensive": ["D0150"],
    "exam_limited": ["D0140"],
    "prophy_adult": ["D1110"],
    "prophy_child": ["D1120"],
    "fluoride": ["D1206", "D1208"],
    "sealants": ["D1351"],
    "bitewings": ["D0270", "D0272", "D0274"],
    "pano": ["D0330"],
    "fmx": ["D0210"],
    "perio_maintenance": ["D4910"],
    "scaling_root_planing": ["D4341", "D4342"],
    "crown": ["D2740", "D2750", "D2751", "D2752", "D2790", "D2791", "D2792"],
}

# =============================================================================
# Audit Action Types
# =============================================================================


class AuditAction(str, Enum):
    """Types of auditable actions for compliance logging."""

    LOGIN = "login"
    LOGOUT = "logout"
    VIEW_PATIENT = "view_patient"
    CREATE_PATIENT = "create_patient"
    UPDATE_PATIENT = "update_patient"
    VERIFY_ELIGIBILITY = "verify_eligibility"
    EXPORT_DATA = "export_data"
    PRINT_REPORT = "print_report"
    MODIFY_SETTINGS = "modify_settings"
    SCRAPE_PORTAL = "scrape_portal"
    API_CALL = "api_call"
    # Phone system
    PHONE_CALL_INBOUND = "phone_call_inbound"
    PHONE_CALL_OUTBOUND = "phone_call_outbound"
    PHONE_HANDOFF = "phone_handoff"
    PHONE_CALL_RECORDED = "phone_call_recorded"
    # Scheduling
    APPOINTMENT_CREATED = "appointment_created"
    APPOINTMENT_CANCELLED = "appointment_cancelled"
    APPOINTMENT_CONFIRMED = "appointment_confirmed"
    APPOINTMENT_COMPLETED = "appointment_completed"
    # Records
    RECORD_REQUESTED = "record_requested"
    RECORD_RECEIVED = "record_received"
    RECORD_VIEWED = "record_viewed"
    # Onboarding
    INTAKE_FORM_SUBMITTED = "intake_form_submitted"
    CONSENT_SIGNED = "consent_signed"


class CallIntent(str, Enum):
    """Phone call intent categories for AI classification."""

    SCHEDULE_APPOINTMENT = "schedule_appointment"
    RESCHEDULE_APPOINTMENT = "reschedule_appointment"
    CANCEL_APPOINTMENT = "cancel_appointment"
    CONFIRM_APPOINTMENT = "confirm_appointment"
    OFFICE_HOURS = "office_hours"
    OFFICE_LOCATION = "office_location"
    INSURANCE_QUESTION = "insurance_question"
    NEW_PATIENT_INQUIRY = "new_patient_inquiry"
    BILLING_QUESTION = "billing_question"
    PRESCRIPTION_REFILL = "prescription_refill"
    POST_OP_QUESTION = "post_op_question"
    EMERGENCY = "emergency"
    LAB_STATUS = "lab_status"
    REFERRAL_STATUS = "referral_status"
    SPEAK_TO_STAFF = "speak_to_staff"
    OTHER = "other"


class CallDisposition(str, Enum):
    """How a call was resolved."""

    AI_RESOLVED = "ai_resolved"
    HANDOFF_TO_STAFF = "handoff_to_staff"
    VOICEMAIL = "voicemail"
    ABANDONED = "abandoned"
    CALLBACK_SCHEDULED = "callback_scheduled"


class AppointmentStatus(str, Enum):
    """Appointment lifecycle states."""

    SCHEDULED = "scheduled"
    CONFIRMED = "confirmed"
    CHECKED_IN = "checked_in"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    NO_SHOW = "no_show"
    RESCHEDULED = "rescheduled"


class HandoffReason(str, Enum):
    """Reason the AI escalated a call to staff."""

    COMPLEX_CLINICAL = "complex_clinical"
    PATIENT_REQUEST = "patient_request"
    LOW_CONFIDENCE = "low_confidence"
    EMERGENCY_HIGH_URGENCY = "emergency_high_urgency"
    COMPLAINT = "complaint"
    INSURANCE_DISPUTE = "insurance_dispute"
    FINANCIAL_NEGOTIATION = "financial_negotiation"
    COMPREHENSION_ISSUE = "comprehension_issue"
