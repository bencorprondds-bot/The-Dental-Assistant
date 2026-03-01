"""
Office profile management — configure each office's AI personality and settings.

The office profile drives:
- AI voice and personality (greeting style, formality, humor)
- Phone behavior (how calls are answered, hold music, transfer messages)
- Knowledge base scope (what the AI knows about this specific office)
- Scheduling rules (provider preferences, procedure durations, buffer times)
"""

from src.core.logging import get_logger

logger = get_logger(__name__)

# Personality presets
PERSONALITY_PRESETS = {
    "warm_professional": {
        "description": "Warm, caring, and professional. Like a trusted friend who happens to be great at dentistry.",
        "greeting_style": "warm",
        "formality": "moderate",
        "uses_first_names": True,
        "humor": "light",
        "example_greeting": (
            "Good morning! Thank you for calling {office_name}, this is your AI assistant. "
            "How can I help you today?"
        ),
    },
    "clinical": {
        "description": "Professional and precise. Emphasizes expertise and clinical excellence.",
        "greeting_style": "professional",
        "formality": "high",
        "uses_first_names": False,
        "humor": "none",
        "example_greeting": (
            "Thank you for calling {office_name}. "
            "I'm the office AI assistant. How may I assist you?"
        ),
    },
    "friendly_casual": {
        "description": "Very approachable and casual. Great for family and pediatric practices.",
        "greeting_style": "casual",
        "formality": "low",
        "uses_first_names": True,
        "humor": "moderate",
        "example_greeting": (
            "Hey there! Thanks for calling {office_name}! "
            "I'm the AI helper here. What can I do for you?"
        ),
    },
    "high_tech": {
        "description": "Modern and tech-forward. Emphasizes innovation and cutting-edge treatment.",
        "greeting_style": "modern",
        "formality": "moderate",
        "uses_first_names": True,
        "humor": "light",
        "example_greeting": (
            "Welcome to {office_name}. I'm your AI dental concierge. "
            "I can help with scheduling, questions, and more. What do you need?"
        ),
    },
}


async def create_office_profile(
    office_id: str,
    name: str,
    personality: str = "warm_professional",
    **kwargs,
) -> dict:
    """
    Create or update an office profile.

    This configures how the AI behaves for this specific office.
    """
    preset = PERSONALITY_PRESETS.get(personality, PERSONALITY_PRESETS["warm_professional"])

    profile = {
        "office_id": office_id,
        "name": name,
        "personality": personality,
        "personality_config": preset,
        "greeting": preset["example_greeting"].format(office_name=name),
        **kwargs,
    }

    # TODO: Persist to OfficeModel and OfficeSettingsModel
    logger.info(
        "office_profile_created",
        office_id=office_id,
        personality=personality,
    )

    return profile


async def onboard_office(
    office_id: str,
    documents: list[dict] | None = None,
) -> dict:
    """
    Full office onboarding flow.

    1. Create office profile
    2. Import practice data (providers, schedules, fee schedules)
    3. Ingest documents into RAG knowledge base
    4. Configure AI personality and phone behavior
    5. Generate initial website content
    """
    steps_completed = []

    # Step 1: Import documents into knowledge base
    if documents:
        from src.services.customization.rag_manager import ingest_document

        for doc in documents:
            await ingest_document(
                office_id=office_id,
                title=doc.get("title", "Untitled"),
                content=doc.get("content", ""),
                document_type=doc.get("type", "other"),
            )
        steps_completed.append("documents_ingested")

    # TODO: Step 2: Import provider schedules
    # TODO: Step 3: Import fee schedules
    # TODO: Step 4: Import accepted insurance list
    # TODO: Step 5: Generate website
    # TODO: Step 6: Configure Twilio phone number
    # TODO: Step 7: Test call flow

    logger.info(
        "office_onboarded",
        office_id=office_id,
        steps=steps_completed,
    )

    return {
        "office_id": office_id,
        "status": "onboarded",
        "steps_completed": steps_completed,
    }
