"""
Intent classification for phone calls.

Classifies caller speech into intent categories to determine:
1. What action to take (schedule, look up info, etc.)
2. Whether the call can be handled by AI or needs staff handoff
"""

from dataclasses import dataclass, field

from src.config.constants import CallIntent, HandoffReason
from src.core.logging import get_logger

logger = get_logger(__name__)

# Intents that always require human handoff
HANDOFF_INTENTS = {
    CallIntent.SPEAK_TO_STAFF,
}

# Keywords mapped to intents for fast pre-classification
INTENT_KEYWORDS: dict[CallIntent, list[str]] = {
    CallIntent.SCHEDULE_APPOINTMENT: [
        "schedule", "appointment", "book", "come in", "available", "opening",
    ],
    CallIntent.RESCHEDULE_APPOINTMENT: [
        "reschedule", "move", "change my appointment", "different time", "different day",
    ],
    CallIntent.CANCEL_APPOINTMENT: [
        "cancel", "won't be able to make", "can't come",
    ],
    CallIntent.CONFIRM_APPOINTMENT: [
        "confirm", "still on", "appointment tomorrow", "appointment today",
    ],
    CallIntent.OFFICE_HOURS: [
        "hours", "open", "close", "what time", "when do you",
    ],
    CallIntent.OFFICE_LOCATION: [
        "where", "location", "address", "directions", "find you",
    ],
    CallIntent.INSURANCE_QUESTION: [
        "insurance", "accept", "take my", "delta dental", "cigna", "aetna",
        "metlife", "united", "coverage", "in network",
    ],
    CallIntent.NEW_PATIENT_INQUIRY: [
        "new patient", "first time", "never been", "accepting new",
    ],
    CallIntent.BILLING_QUESTION: [
        "bill", "balance", "owe", "payment", "charge", "cost", "how much",
    ],
    CallIntent.PRESCRIPTION_REFILL: [
        "prescription", "refill", "medication", "antibiotic", "pain med",
    ],
    CallIntent.POST_OP_QUESTION: [
        "after my", "surgery", "extraction", "pain", "bleeding", "swelling",
        "stitches", "dry socket",
    ],
    CallIntent.EMERGENCY: [
        "emergency", "knocked out", "tooth fell out", "severe pain",
        "can't stop bleeding", "swollen", "abscess", "broken tooth",
    ],
    CallIntent.LAB_STATUS: [
        "lab", "crown ready", "denture ready", "appliance",
    ],
    CallIntent.REFERRAL_STATUS: [
        "referral", "specialist", "oral surgeon",
    ],
    CallIntent.SPEAK_TO_STAFF: [
        "speak to someone", "talk to a person", "real person", "human",
        "receptionist", "front desk", "manager",
    ],
}


@dataclass
class IntentResult:
    """Result of intent classification."""

    intent: CallIntent
    confidence: float
    requires_handoff: bool = False
    handoff_reason: HandoffReason | None = None
    extracted_entities: dict = field(default_factory=dict)


async def classify_intent(speech_text: str, context: dict | None = None) -> IntentResult:
    """
    Classify the caller's intent from their speech.

    Uses a two-stage approach:
    1. Fast keyword matching for obvious intents
    2. Claude API for ambiguous cases (when needed)
    """
    text_lower = speech_text.lower()

    # Stage 1: Keyword matching
    best_intent = CallIntent.OTHER
    best_score = 0.0

    for intent, keywords in INTENT_KEYWORDS.items():
        matches = sum(1 for kw in keywords if kw in text_lower)
        if matches > 0:
            score = matches / len(keywords)
            if score > best_score:
                best_score = score
                best_intent = intent

    # Boost confidence if multiple keywords matched
    confidence = min(0.5 + best_score, 1.0) if best_score > 0 else 0.3

    # Check if handoff is needed
    requires_handoff = best_intent in HANDOFF_INTENTS
    handoff_reason = HandoffReason.PATIENT_REQUEST if requires_handoff else None

    # Emergency always gets priority and high confidence
    if best_intent == CallIntent.EMERGENCY:
        confidence = 0.95

    # Low confidence → consider handoff
    if confidence < 0.4 and best_intent == CallIntent.OTHER:
        # TODO: Use Claude API for better classification on ambiguous input
        requires_handoff = True
        handoff_reason = HandoffReason.LOW_CONFIDENCE

    result = IntentResult(
        intent=best_intent,
        confidence=confidence,
        requires_handoff=requires_handoff,
        handoff_reason=handoff_reason,
    )

    logger.info(
        "intent_classified",
        speech_text=speech_text[:100],
        intent=result.intent.value,
        confidence=result.confidence,
        requires_handoff=result.requires_handoff,
    )

    return result
