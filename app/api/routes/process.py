from fastapi import APIRouter
from app.schemas.envelope import Envelope
from app.services.pipeline_service import process_envelope

router = APIRouter()


@router.post("/process", response_model=Envelope)
async def process(envelope: Envelope):
    return await process_envelope(envelope)