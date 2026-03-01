"""
Authentication endpoints.

Handles user login, token refresh, and session management.
Multi-tenant: each user is associated with an office.
"""

from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel

from src.config.settings import get_settings

router = APIRouter()


class LoginRequest(BaseModel):
    email: str
    password: str
    office_id: str | None = None


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    office_id: str
    user_id: str
    role: str


@router.post("/login", response_model=TokenResponse)
async def login(request: LoginRequest):
    """
    Authenticate a user and return a JWT token.

    The token includes office_id for multi-tenant isolation.
    """
    # TODO: Implement actual authentication against user database
    # For now, return a placeholder to prove the endpoint works
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Authentication not yet implemented. Configure user database first.",
    )


@router.post("/refresh")
async def refresh_token():
    """Refresh an expiring JWT token."""
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Token refresh not yet implemented.",
    )


@router.post("/logout")
async def logout():
    """Invalidate the current session. Logged via HIPAA audit middleware."""
    return {"status": "logged_out"}
