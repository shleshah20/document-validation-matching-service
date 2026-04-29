from datetime import datetime, timedelta, date
from app.schemas.envelope import Envelope, ValidationResult, AuditEntry
from app.schemas.decision import DecisionRoute, ValidationStatus
from app.core.logging import get_logger

logger = get_logger()
SERVICE_NAME = "validation_service"


def validate_envelope(envelope: Envelope) -> Envelope:
    results = []
    failed_fields = []

    threshold = envelope.processing_instructions.confidence_threshold
    hitl = envelope.processing_instructions.hitl_on_failure
    extraction = envelope.extraction

    # 👉 bind envelope_id to every log automatically
    log = logger.bind(envelope_id=envelope.envelope_id)

    def validate_field(name, field, required=False):
        reasons = []

        if required and (field is None or field.value is None):
            reasons.append("missing or null")

        if field and field.confidence is not None:
            if field.confidence < threshold:
                reasons.append(f"low confidence ({field.confidence} < {threshold})")

        return reasons

    # --- Required validation ---
    if not (
        extraction.commodity_code and extraction.commodity_code.value
    ) and not (
        extraction.commodity_desc and extraction.commodity_desc.value
    ):
        log.error("commodity_missing")
        raise ValueError({
            "commodity_code": ["missing"],
            "commodity_desc": ["missing"],
            "message": "At least one of commodity_code or commodity_desc required"
        })

    # --- Field checks ---
    fields_to_check = {
        "shipment_id": (extraction.shipment_id, True),
        "recipient_name": (extraction.recipient_name, True),
        "ship_date": (extraction.ship_date, False),
        "commodity_code": (extraction.commodity_code, False),
        "commodity_desc": (extraction.commodity_desc, False),
    }

    error_map = {}

    for name, (field, required) in fields_to_check.items():
        reasons = validate_field(name, field, required)

        # Date rule
        if name == "ship_date" and field and field.value:
            try:
                ship_date = datetime.strptime(field.value, "%Y-%m-%d").date()
                today = date.today()

                if ship_date > today:
                    reasons.append("date is in the future")

                if ship_date < today - timedelta(days=365):
                    reasons.append("date older than 365 days")

            except Exception:
                reasons.append("invalid date format")

        valid = len(reasons) == 0

        if not valid:
            failed_fields.append(name)
            error_map[name] = reasons

        results.append(
            ValidationResult(
                field=name,
                valid=valid,
                reasons=reasons
            )
        )

    # --- Decision ---
    if not failed_fields:
        route = DecisionRoute.AUTO_APPROVE
        status = ValidationStatus.SUCCESS
    else:
        route = (
            DecisionRoute.HITL_REVIEW if hitl else DecisionRoute.REJECTED
        )
        status = ValidationStatus.FAILURE

    envelope.validation_results = results
    envelope.decision = {"route": route.value}

    # --- Audit ---
    audit_entry = AuditEntry(
        timestamp=datetime.utcnow().isoformat(),
        service=SERVICE_NAME,
        action="validate",
        envelope_id=envelope.envelope_id,
        result=status.value,
        details={
            "failed_fields": failed_fields,
            "errors": error_map
        },
    )

    envelope.audit.append(audit_entry)

    # --- Logging ---
    log.info(
        "validation_completed",
        status=status.value,
        route=route.value,
        failed_fields=failed_fields
    )

    return envelope