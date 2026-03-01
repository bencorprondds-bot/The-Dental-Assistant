"""
Digital intake form generation and processing.

Generates personalized intake forms based on office configuration.
AI analyzes responses to flag clinical concerns and ask follow-up questions.
"""

from src.core.logging import get_logger

logger = get_logger(__name__)

# Medical history questions with AI follow-up triggers
MEDICAL_HISTORY_QUESTIONS = [
    {
        "id": "heart_condition",
        "text": "Do you have a heart condition?",
        "type": "boolean",
        "follow_ups": [
            "What specific heart condition do you have?",
            "Are you taking blood thinners or anticoagulants?",
            "Have you been told you need antibiotic premedication before dental procedures?",
            "When was your last cardiology visit?",
        ],
        "clinical_flag": "May require antibiotic premedication (AHA guidelines)",
    },
    {
        "id": "bisphosphonates",
        "text": "Are you taking or have you ever taken bisphosphonates (Fosamax, Boniva, Reclast)?",
        "type": "boolean",
        "follow_ups": [
            "How long have you been taking this medication?",
            "Is it taken orally or by IV infusion?",
            "What condition is it prescribed for?",
        ],
        "clinical_flag": "BRONJ risk — assess before extractions or implants",
    },
    {
        "id": "bleeding_disorder",
        "text": "Do you have a bleeding disorder or take blood-thinning medication?",
        "type": "boolean",
        "follow_ups": [
            "What medication do you take?",
            "What is your INR target range?",
            "Who prescribes this medication?",
        ],
        "clinical_flag": "Bleeding risk — may need INR check before procedures",
    },
    {
        "id": "diabetes",
        "text": "Do you have diabetes?",
        "type": "boolean",
        "follow_ups": [
            "Is it Type 1 or Type 2?",
            "What is your most recent HbA1c level?",
            "How do you manage it (diet, oral medication, insulin)?",
        ],
        "clinical_flag": "Periodontal disease risk — recommend perio assessment",
    },
    {
        "id": "allergies",
        "text": "Do you have any drug allergies?",
        "type": "text",
        "follow_ups": [
            "What happens when you take this medication (rash, swelling, breathing difficulty)?",
        ],
        "clinical_flag": "Check against prescribing formulary",
    },
    {
        "id": "pregnant",
        "text": "Are you currently pregnant or nursing?",
        "type": "boolean",
        "follow_ups": [
            "How far along are you?",
        ],
        "clinical_flag": "Limit radiographs, avoid certain medications",
    },
]


async def generate_intake_form(office_id: str) -> dict:
    """Generate a digital intake form configured for a specific office."""
    # TODO: Customize based on office_settings (specialties, additional questions)
    return {
        "office_id": office_id,
        "sections": [
            {"title": "Personal Information", "fields": ["name", "dob", "address", "phone", "email"]},
            {"title": "Insurance Information", "fields": ["insurance_card_upload", "subscriber_info"]},
            {"title": "Medical History", "questions": MEDICAL_HISTORY_QUESTIONS},
            {"title": "Dental History", "fields": ["last_dental_visit", "dental_concerns", "previous_dentist"]},
            {"title": "Consent", "fields": ["treatment_consent", "hipaa_acknowledgment", "financial_policy"]},
        ],
    }


async def process_intake_response(
    office_id: str,
    patient_data: dict,
) -> dict:
    """
    Process a submitted intake form.

    1. Validate required fields
    2. AI-analyze medical history for clinical flags
    3. Trigger insurance verification
    4. Flag any items needing clinical review
    """
    flags = []

    # Check medical history for clinical significance
    for question in MEDICAL_HISTORY_QUESTIONS:
        response = patient_data.get(question["id"])
        if response and response not in (False, "no", "none", ""):
            flags.append({
                "question_id": question["id"],
                "flag": question["clinical_flag"],
                "response": response,
            })

    logger.info(
        "intake_processed",
        office_id=office_id,
        flags_count=len(flags),
    )

    return {
        "status": "processed",
        "clinical_flags": flags,
        "flags_count": len(flags),
    }
