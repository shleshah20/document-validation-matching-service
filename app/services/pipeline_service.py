from app.schemas.envelope import Envelope
from app.services.validation_service import validate_envelope
from app.services.matching_service import match_commodity


async def process_envelope(envelope: Envelope) -> Envelope:
    """
    Full pipeline:
    1. Validate
    2. Match (only if needed)
    """

    # Step 1 — Validation
    envelope = validate_envelope(envelope)

    # Step 2 — Matching (only if low confidence)
    extraction = envelope.extraction
    threshold = envelope.processing_instructions.confidence_threshold

    if (
        extraction.commodity_code
        and extraction.commodity_code.confidence is not None
        and extraction.commodity_code.confidence < threshold
    ):
        envelope = await match_commodity(envelope)

    return envelope