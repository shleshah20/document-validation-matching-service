import pytest
from httpx import AsyncClient
from app.main import app


@pytest.mark.asyncio
async def test_full_pipeline_auto_approve():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        res = await ac.post("/process", json={
            "envelope_id": "env1",
            "schema_version": "v1",
            "extraction": {
                "shipment_id": {"value": "SHP1", "confidence": 0.95},
                "recipient_name": {"value": "ABC", "confidence": 0.95},
                "commodity_code": {"value": "8471", "confidence": 0.95},
                "commodity_desc": {"value": "laptop", "confidence": 0.9}
            },
            "processing_instructions": {
                "workflow": "manifest-v1",
                "confidence_threshold": 0.8,
                "hitl_on_failure": True
            },
            "audit": []
        })

        data = res.json()
        assert data["decision"]["route"] == "auto_approve"


@pytest.mark.asyncio
async def test_pipeline_triggers_matching(monkeypatch):
    async def fake_llm(*args, **kwargs):
        return {
            "matched_code": "8471.30",
            "match_confidence": 0.9,
            "rationale": "match",
            "source": "llm_match"
        }

    from app.services import llm_client
    monkeypatch.setattr(llm_client, "call_llm", fake_llm)

    async with AsyncClient(app=app, base_url="http://test") as ac:
        res = await ac.post("/process", json={
            "envelope_id": "env2",
            "schema_version": "v1",
            "extraction": {
                "shipment_id": {"value": "SHP1", "confidence": 0.95},
                "recipient_name": {"value": "ABC", "confidence": 0.95},
                "commodity_code": {"value": "8471", "confidence": 0.4},
                "commodity_desc": {"value": "portable laptop", "confidence": 0.9}
            },
            "processing_instructions": {
                "workflow": "manifest-v1",
                "confidence_threshold": 0.8,
                "hitl_on_failure": True
            },
            "audit": []
        })

        data = res.json()

        assert data["matching_results"]["matched_code"] == "8471.30"


@pytest.mark.asyncio
async def test_pipeline_invalid_envelope():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        res = await ac.post("/process", json={
            "envelope_id": "env3",
            "schema_version": "v1",
            "extraction": {},
            "processing_instructions": {
                "workflow": "manifest-v1",
                "confidence_threshold": 0.8,
                "hitl_on_failure": True
            },
            "audit": []
        })

        assert res.status_code == 422


@pytest.mark.asyncio
async def test_pipeline_llm_failure(monkeypatch):
    async def failing_llm(*args, **kwargs):
        raise Exception("LLM failure")

    from app.services import llm_client
    monkeypatch.setattr(llm_client, "call_llm", failing_llm)

    async with AsyncClient(app=app, base_url="http://test") as ac:
        res = await ac.post("/process", json={
            "envelope_id": "env4",
            "schema_version": "v1",
            "extraction": {
                "shipment_id": {"value": "SHP1", "confidence": 0.95},
                "recipient_name": {"value": "ABC", "confidence": 0.95},
                "commodity_code": {"value": "8471", "confidence": 0.4},
                "commodity_desc": {"value": "laptop", "confidence": 0.9}
            },
            "processing_instructions": {
                "workflow": "manifest-v1",
                "confidence_threshold": 0.8,
                "hitl_on_failure": True
            },
            "audit": []
        })

        data = res.json()
        assert data["decision"]["route"] == "hitl_review"