"""
AI Phone System — handles 80-90% of inbound calls autonomously.

Pipeline: Twilio (telephony) → STT → Claude (intent + response) → TTS → Twilio
Handoff: When AI can't resolve → context package → staff notification → warm transfer
"""
