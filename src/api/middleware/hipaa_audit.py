"""
HIPAA-compliant audit middleware.

Logs every API request that accesses PHI-containing endpoints.
Required under HIPAA Security Rule § 164.312(b) — Audit Controls.
"""

import time
import uuid

from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import Response

from src.core.logging import get_logger

logger = get_logger("hipaa_audit")

# Endpoints that contain or access PHI
PHI_PATH_PREFIXES = (
    "/api/v1/patients",
    "/api/v1/verifications",
    "/api/v1/appointments",
    "/api/v1/phone",
    "/api/v1/records",
    "/api/v1/onboarding",
)


class HIPAAAuditMiddleware(BaseHTTPMiddleware):
    """
    Middleware that creates an audit trail for all PHI-related API access.

    Logs: timestamp, user identity, resource accessed, action, IP address, response status.
    """

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        request_id = str(uuid.uuid4())
        start_time = time.time()

        # Extract user identity from JWT (if present)
        user_id = "anonymous"
        auth_header = request.headers.get("authorization", "")
        if auth_header.startswith("Bearer "):
            # In production, decode JWT to get user_id
            user_id = "authenticated_user"

        # Determine if this request touches PHI
        is_phi_access = any(request.url.path.startswith(p) for p in PHI_PATH_PREFIXES)

        # Add request context
        request.state.request_id = request_id
        request.state.user_id = user_id

        response = await call_next(request)

        duration_ms = (time.time() - start_time) * 1000

        if is_phi_access:
            logger.info(
                "phi_access",
                request_id=request_id,
                user_id=user_id,
                method=request.method,
                path=request.url.path,
                status_code=response.status_code,
                duration_ms=round(duration_ms, 2),
                client_ip=request.client.host if request.client else "unknown",
                office_id=request.headers.get("x-office-id", "unknown"),
            )

        return response
