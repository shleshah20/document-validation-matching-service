import pytest
from httpx import AsyncClient
from app.main import app


def build_envelope(low_conf=True):
    return {
        "envelope_id": "env_test",
        "schema_version": "v1",
        "extraction": {
            "shipment_id": {"value": "SHP1", "confidence": 0.95},
            "recipient_name": {"value": "ABC", "confidence": 0.95},
            "commodity_code": {
                "value": "8471",
                "confidence": 0.4 if low_conf else 0.95
            },
            "commodity_desc": {"value": "portable laptop computer", "confidence": 0.9}
        },
        "processing_instructions": {
            "workflow": "manifest-v1",
            "confidence_threshold": 0.8,
            "hitl_on_failure": True
        },
        "audit": []
    }


#  1. LLM FAILURE (API crash)
@pytest.mark.asyncio
async def test_llm_failure(monkeypatch):
    async def failing_llm(*args, **kwargs):
        raise Exception("LLM down")

    from app.services import llm_client
    monkeypatch.setattr(llm_client, "call_llm", failing_llm)

    async with AsyncClient(app=app, base_url="http://test") as ac:
        res = await ac.post("/match", json=build_envelope())

    data = res.json()

    assert data["matching_results"]["source"] == "no_match"
    assert data["decision"]["route"] == "hitl_review"


#  2. INVALID JSON RESPONSE
@pytest.mark.asyncio
async def test_invalid_json(monkeypatch):
    async def bad_llm(*args, **kwargs):
        return "NOT JSON"

    from app.services import llm_client
    monkeypatch.setattr(llm_client, "call_llm", bad_llm)

    async with AsyncClient(app=app, base_url="http://test") as ac:
        res = await ac.post("/match", json=build_envelope())

    data = res.json()

    assert data["matching_results"]["source"] == "no_match"
    assert "failure" in data["audit"][-1]["result"]


#  3. LOW CONFIDENCE MATCH → FORCE HITL
@pytest.mark.asyncio
async def test_low_confidence_override(monkeypatch):
    async def weak_llm(*args, **kwargs):
        return {
            "matched_code": "8471.30",
            "match_confidence": 0.5,
            "rationale": "uncertain",
            "source": "llm_match"
        }

    from app.services import llm_client
    monkeypatch.setattr(llm_client, "call_llm", weak_llm)

    async with AsyncClient(app=app, base_url="http://test") as ac:
        res = await ac.post("/match", json=build_envelope())

    data = res.json()

    assert data["decision"]["route"] == "hitl_review"


#  4. SUCCESS CASE
@pytest.mark.asyncio
async def test_successful_match(monkeypatch):
    async def good_llm(*args, **kwargs):
        return {
            "matched_code": "8471.30",
            "match_confidence": 0.9,
            "rationale": "strong match",
            "source": "llm_match"
        }

    from app.services import llm_client
    monkeypatch.setattr(llm_client, "call_llm", good_llm)

    async with AsyncClient(app=app, base_url="http://test") as ac:
        res = await ac.post("/match", json=build_envelope())

    data = res.json()

    assert data["matching_results"]["matched_code"] == "8471.30"
    assert data["decision"]["route"] in ["auto_approve", "hitl_review"]


#  5. SKIP MATCHING (HIGH CONFIDENCE)
@pytest.mark.asyncio
async def test_skip_matching(monkeypatch):
    async def should_not_call(*args, **kwargs):
        raise Exception("Should not be called")

    from app.services import llm_client
    monkeypatch.setattr(llm_client, "call_llm", should_not_call)

    async with AsyncClient(app=app, base_url="http://test") as ac:
        res = await ac.post("/match", json=build_envelope(low_conf=False))

    data = res.json()

    # No matching results expected
    assert data["matching_results"] is None or data["matching_results"] == {}