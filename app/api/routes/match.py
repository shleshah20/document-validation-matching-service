from fastapi import APIRouter
from app.schemas.envelope import Envelope
from app.services.matching_service import match_commodity

router = APIRouter()


@router.post("/match", response_model=Envelope)
async def match(envelope: Envelope):
    return await match_commodity(envelope)