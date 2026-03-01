"""
Main call orchestration — entry point for all inbound calls.

Manages the full lifecycle of a phone call:
1. Greet caller with office-specific greeting
2. Gather speech input
3. Route through intent classifier → Claude → response generator
4. Handle multi-turn conversation
5. Escalate to staff when needed
"""

from fastapi.responses import Response

from src.config.settings import get_settings
from src.core.logging import get_logger
from src.services.phone.conversation_manager import ConversationManager
from src.services.phone.intent_classifier import classify_intent
from src.services.phone.voice_pipeline import generate_ai_response, twiml_gather, twiml_say

logger = get_logger(__name__)

# In-memory conversation state (production: use Redis)
_conversations: dict[str, ConversationManager] = {}


async def handle_inbound(call_sid: str, from_number: str, to_number: str) -> Response:
    """
    Handle a new inbound call.

    1. Look up which office owns this phone number
    2. Initialize conversation state
    3. Return TwiML with office greeting + speech gather
    """
    logger.info("inbound_call", call_sid=call_sid, from_number=from_number, to_number=to_number)

    # TODO: Look up office by Twilio number
    office_id = "default"
    greeting = (
        "Thank you for calling. I'm an AI assistant and I can help you with "
        "scheduling appointments, answering insurance questions, providing office "
        "information, and more. How can I help you today?"
    )

    # Initialize conversation
    conversation = ConversationManager(
        call_sid=call_sid,
        office_id=office_id,
        from_number=from_number,
    )
    _conversations[call_sid] = conversation

    # Return TwiML: say greeting, then gather speech
    twiml = twiml_say(greeting)
    twiml += twiml_gather(action_url="/api/v1/phone/gather")

    return Response(
        content=f'<?xml version="1.0" encoding="UTF-8"?><Response>{twiml}</Response>',
        media_type="application/xml",
    )


async def handle_speech(call_sid: str, speech_text: str, confidence: float) -> Response:
    """
    Process speech input from the caller.

    1. Classify intent
    2. Generate AI response via Claude
    3. Execute any actions (book appointment, look up info, etc.)
    4. Return TwiML with AI response + continue gathering
    """
    logger.info(
        "speech_input",
        call_sid=call_sid,
        speech_text=speech_text,
        confidence=confidence,
    )

    conversation = _conversations.get(call_sid)
    if not conversation:
        # Conversation state lost — gracefully handle
        twiml = twiml_say(
            "I apologize, but I lost track of our conversation. "
            "Let me connect you with a team member."
        )
        # TODO: Trigger handoff
        return Response(
            content=f'<?xml version="1.0" encoding="UTF-8"?><Response>{twiml}</Response>',
            media_type="application/xml",
        )

    # Add caller message to conversation
    conversation.add_message("caller", speech_text)

    # Classify intent
    intent = await classify_intent(speech_text, conversation.get_context())
    conversation.set_current_intent(intent)

    # Check if handoff is needed
    if intent.requires_handoff:
        from src.services.phone.handoff_manager import initiate_handoff

        result = await initiate_handoff(
            call_sid=call_sid, office_id=conversation.office_id
        )
        twiml = twiml_say(
            "I'd like to connect you with a team member who can better help with this. "
            "One moment please."
        )
        # TODO: Add <Dial> to transfer to staff
        return Response(
            content=f'<?xml version="1.0" encoding="UTF-8"?><Response>{twiml}</Response>',
            media_type="application/xml",
        )

    # Generate AI response
    ai_response = await generate_ai_response(
        conversation=conversation,
        intent=intent,
    )

    # Add AI response to conversation
    conversation.add_message("assistant", ai_response.text)

    # Build TwiML response
    twiml = twiml_say(ai_response.text)

    if ai_response.end_call:
        twiml += "<Hangup/>"
    else:
        twiml += twiml_gather(action_url="/api/v1/phone/gather")

    return Response(
        content=f'<?xml version="1.0" encoding="UTF-8"?><Response>{twiml}</Response>',
        media_type="application/xml",
    )


async def handle_call_complete(call_sid: str, status: str, duration: int) -> None:
    """
    Handle call completion — log metrics, clean up state.
    """
    logger.info(
        "call_complete",
        call_sid=call_sid,
        status=status,
        duration=duration,
    )

    conversation = _conversations.pop(call_sid, None)
    if conversation:
        # TODO: Persist call record and transcript to database
        # TODO: Emit metrics for benchmarking
        pass
