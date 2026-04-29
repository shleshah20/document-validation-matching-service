from fastapi import APIRouter, HTTPException
from app.schemas.envelope import Envelope
from app.services.validation_service import validate_envelope

router = APIRouter()


@router.post("/validate", response_model=Envelope)
async def validate(envelope: Envelope):
    try:
        return validate_envelope(envelope)

    except ValueError as e:
        raise HTTPException(
            status_code=422,
            detail={
                "type": "validation_error",
                "errors": e.args[0] if isinstance(e.args[0], dict) else str(e)
            }
        )