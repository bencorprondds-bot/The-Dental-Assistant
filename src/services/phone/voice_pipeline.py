"""
Voice AI pipeline: STT → Claude → TTS

Orchestrates the conversion between voice and text,
and generates AI responses using Anthropic Claude.
"""

from dataclasses import dataclass

from src.config.settings import get_settings
from src.core.logging import get_logger
from src.services.phone.intent_classifier import IntentResult

logger = get_logger(__name__)


@dataclass
class AIResponse:
    """Response from the AI model."""

    text: str
    action: str | None = None  # e.g., "book_appointment", "lookup_insurance"
    action_params: dict | None = None
    end_call: bool = False
    confidence: float = 1.0


def twiml_say(text: str) -> str:
    """Generate TwiML <Say> verb with configured voice."""
    settings = get_settings()
    voice = settings.twilio_tts_voice
    return f'<Say voice="{voice}">{_escape_xml(text)}</Say>'


def twiml_gather(
    action_url: str,
    timeout: int = 5,
    speech_timeout: str = "auto",
) -> str:
    """Generate TwiML <Gather> verb for speech input."""
    settings = get_settings()
    return (
        f'<Gather input="speech" action="{action_url}" '
        f'timeout="{timeout}" speechTimeout="{speech_timeout}" '
        f'language="{settings.twilio_stt_language}">'
        f"</Gather>"
    )


async def generate_ai_response(
    conversation: "ConversationManager",
    intent: IntentResult,
) -> AIResponse:
    """
    Generate an AI response using Anthropic Claude.

    Uses the conversation history, classified intent, and office knowledge base
    to produce a contextually appropriate response.
    """
    settings = get_settings()

    if not settings.anthropic_api_key:
        logger.warning("anthropic_api_key_not_set")
        return AIResponse(
            text="I apologize, but I'm unable to process your request right now. "
            "Let me connect you with our team.",
            end_call=False,
        )

    # Build the system prompt with office-specific context
    system_prompt = _build_system_prompt(conversation.office_id, intent)

    # Build conversation messages
    messages = []
    for msg in conversation.messages:
        role = "user" if msg["role"] == "caller" else "assistant"
        messages.append({"role": role, "content": msg["content"]})

    try:
        import anthropic

        client = anthropic.AsyncAnthropic(
            api_key=settings.anthropic_api_key.get_secret_value()
        )

        response = await client.messages.create(
            model=settings.anthropic_model,
            max_tokens=settings.anthropic_max_tokens,
            system=system_prompt,
            messages=messages,
        )

        response_text = response.content[0].text

        # Check if Claude suggests ending the call
        end_call = any(
            phrase in response_text.lower()
            for phrase in ["goodbye", "have a great day", "thank you for calling"]
        )

        return AIResponse(text=response_text, end_call=end_call)

    except Exception as e:
        logger.error("claude_api_error", error=str(e))
        return AIResponse(
            text="I apologize, I'm having a technical issue. "
            "Let me connect you with our team for assistance.",
            end_call=False,
        )


def _build_system_prompt(office_id: str, intent: IntentResult) -> str:
    """
    Build the system prompt for Claude with office-specific context.

    In production, this retrieves from the per-office RAG knowledge base.
    """
    # TODO: Replace with actual RAG retrieval from office knowledge base
    return (
        "You are a friendly, professional AI dental office assistant handling a phone call. "
        "You help patients with scheduling appointments, answering questions about insurance, "
        "providing office information, and general dental inquiries.\n\n"
        "Guidelines:\n"
        "- Be warm, empathetic, and professional\n"
        "- Keep responses concise — this is a phone conversation, not a text chat\n"
        "- If you're unsure about something clinical, say you'll have the dental team follow up\n"
        "- Never provide specific medical advice or diagnoses\n"
        "- If the patient seems to be in pain or having an emergency, treat it urgently\n"
        "- Confirm key details by repeating them back (dates, times, names)\n"
        f"\nDetected caller intent: {intent.intent}\n"
        f"Confidence: {intent.confidence}\n"
    )


def _escape_xml(text: str) -> str:
    """Escape special characters for TwiML XML."""
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
        .replace("'", "&apos;")
    )
