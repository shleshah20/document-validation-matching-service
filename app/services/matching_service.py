from datetime import datetime
from app.schemas.matching import MatchingResult
from app.schemas.decision import DecisionRoute
from app.schemas.envelope import AuditEntry
from app.services.llm_client import call_llm
from app.data.commodity_catalog import CATALOG


SERVICE_NAME = "matching_service"


async def match_commodity(envelope):
    extraction = envelope.extraction
    threshold = envelope.processing_instructions.confidence_threshold

    commodity_code = extraction.commodity_code
    commodity_desc = extraction.commodity_desc

    # Skip if high confidence
    if commodity_code and commodity_code.confidence >= threshold:
        return envelope

    if not commodity_desc or not commodity_desc.value:
        return envelope

    try:
        llm_output = await call_llm(commodity_desc.value, CATALOG)

        result = MatchingResult(
            matched_code=llm_output.get("matched_code"),
            match_confidence=float(llm_output.get("match_confidence", 0)),
            rationale=llm_output.get("rationale", ""),
            fallback_used=True,
            source=llm_output.get("source", "llm_match")
        )

    except Exception as e:
        result = MatchingResult(
            matched_code=None,
            match_confidence=0.0,
            rationale=f"LLM failure: {str(e)}",
            fallback_used=False,
            source="no_match"
        )

        envelope.decision.route = DecisionRoute.HITL_REVIEW.value

        envelope.audit.append(
            AuditEntry(
                timestamp=datetime.utcnow().isoformat(),
                service=SERVICE_NAME,
                action="match",
                envelope_id=envelope.envelope_id,
                result="failure",
                details={"error": str(e)}
            )
        )

        envelope.matching_results = result
        return envelope

    # Apply result
    envelope.matching_results = result

    # Override decision
    if result.match_confidence < 0.70:
        envelope.decision.route = DecisionRoute.HITL_REVIEW.value

    envelope.audit.append(
        AuditEntry(
            timestamp=datetime.utcnow().isoformat(),
            service=SERVICE_NAME,
            action="match",
            envelope_id=envelope.envelope_id,
            result="success",
            details=result.dict()
        )
    )

    return envelope