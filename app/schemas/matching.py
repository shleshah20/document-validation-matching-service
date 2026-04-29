from pydantic import BaseModel
from typing import Literal


class MatchingResult(BaseModel):
    matched_code: str | None
    match_confidence: float
    rationale: str
    fallback_used: bool
    source: Literal["catalog_exact", "llm_match", "no_match"]