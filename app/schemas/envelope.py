from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import date

class ValidationResult(BaseModel):
    field: str
    valid: bool
    reasons: List[str] = []

class ExtractedField(BaseModel):
    value: Optional[str]
    confidence: Optional[float]


class Extraction(BaseModel):
    shipment_id: Optional[ExtractedField]
    ship_date: Optional[ExtractedField]
    recipient_name: Optional[ExtractedField]
    commodity_code: Optional[ExtractedField]
    commodity_desc: Optional[ExtractedField]


class ProcessingInstructions(BaseModel):
    workflow: str
    confidence_threshold: float
    hitl_on_failure: bool


class ValidationResult(BaseModel):
    field: str
    valid: bool
    reasons: List[str]


class Decision(BaseModel):
    route: Optional[str] = None


class AuditEntry(BaseModel):
    timestamp: str
    service: str
    action: str
    envelope_id: str
    result: str
    details: Dict[str, Any]


class Envelope(BaseModel):
    envelope_id: str
    schema_version: str
    extraction: Extraction
    processing_instructions: ProcessingInstructions

    validation_results: Optional[List[ValidationResult]] = None
    matching_results: Optional[Dict] = None
    decision: Optional[Decision] = None
    audit: List[AuditEntry] = []