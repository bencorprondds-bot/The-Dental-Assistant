"""
Record acquisition — orchestrates gathering records from previous providers.

Flow:
1. Patient authorizes record release during onboarding
2. System identifies previous providers and preferred transfer method
3. Sends automated record requests (FHIR > email > fax)
4. Monitors for incoming records
5. Routes received records to parser for AI extraction
"""

from src.core.logging import get_logger

logger = get_logger(__name__)


async def request_records(
    office_id: str,
    patient_id: str,
    previous_provider_name: str,
    previous_provider_fax: str | None = None,
    previous_provider_email: str | None = None,
    previous_provider_fhir_endpoint: str | None = None,
) -> dict:
    """
    Send a record request to a previous provider.

    Priority: FHIR API > Secure Email > Fax
    """
    method = "manual"

    if previous_provider_fhir_endpoint:
        # Preferred: Pull directly via FHIR API
        method = "fhir"
        # TODO: Use fhir_client to pull patient records
    elif previous_provider_email:
        method = "email"
        # TODO: Send HIPAA-compliant secure email with release form
    elif previous_provider_fax:
        method = "fax"
        # TODO: Send automated fax with release form

    logger.info(
        "record_request_sent",
        office_id=office_id,
        patient_id=patient_id,
        method=method,
        provider=previous_provider_name,
    )

    return {
        "status": "sent",
        "method": method,
        "provider": previous_provider_name,
    }


async def process_incoming_record(
    office_id: str,
    patient_id: str,
    record_data: bytes,
    source_format: str,
    source_provider: str,
) -> dict:
    """
    Process an incoming record from a previous provider.

    1. Detect format (PDF, CCD, FHIR, DICOM)
    2. Parse and extract structured data using AI
    3. Flag critical items (drug interactions, premedication needs, etc.)
    4. Merge into patient's unified timeline
    """
    # TODO: Route to appropriate parser based on format
    # TODO: Use Claude to extract structured data from unstructured PDFs
    # TODO: Flag clinical concerns

    logger.info(
        "record_received",
        office_id=office_id,
        patient_id=patient_id,
        format=source_format,
        provider=source_provider,
    )

    return {
        "status": "processed",
        "format": source_format,
        "extracted_items": [],
        "flags": [],
    }
