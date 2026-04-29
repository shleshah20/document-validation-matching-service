# 📦 Document Intelligence Pipeline

A minimal, production-shaped document processing service built with **FastAPI**, **Pydantic v2**, and **LLM-assisted matching**.

It processes structured document data through a configurable pipeline:

```
Ingest → Validate → Match → Decide → Deliver
```

---

# 🚀 Quick Start (≤ 3 commands)

```bash
pip install -r requirements.txt
python -m uvicorn app.main:app --reload
open http://127.0.0.1:8000/docs
```

---

# 🌐 API Endpoints

| Endpoint         | Description                      |
| ---------------- | -------------------------------- |
| `POST /validate` | Run validation only              |
| `POST /match`    | Run LLM matching only            |
| `POST /process`  | Full pipeline (validate → match) |
| `GET /health`    | Service health check             |

---

# 🧱 Project Structure

```
app/
├── api/routes/
│   ├── validate.py
│   ├── match.py
│   ├── process.py
│   └── health.py
│
├── services/
│   ├── validation_service.py
│   ├── matching_service.py
│   ├── pipeline_service.py
│   └── llm_client.py
│
├── schemas/
│   ├── envelope.py
│   ├── matching.py
│   └── decision.py
│
├── data/
│   └── commodity_catalog.py
│
tests/
```

---

# ✅ What’s Implemented

### 🔹 Validation Service

- Required field validation (shipment_id, recipient_name, commodity)
- Confidence threshold evaluation (config-driven)
- Business rules:
  - ship_date not in future
  - ship_date within 365 days

- Decision routing:
  - `auto_approve`
  - `hitl_review`
  - `rejected`

- Structured audit trail

---

### 🔹 LLM-Assisted Matching

- Triggered when `commodity_code.confidence < threshold`
- Uses commodity description as fallback
- Prompt-engineered for deterministic JSON output
- JSON-safe parsing (handles malformed responses)
- Retry + exponential backoff
- Graceful degradation on failure

---

### 🔹 End-to-End Pipeline

- `/process` runs:

  ```
  validate → match (if needed)
  ```

- Returns fully enriched envelope
- Maintains full audit trail

---

### 🔹 Reliability Features

- No crashes on bad input or LLM failure
- Structured error responses (HTTP 422)
- All decisions are explainable via audit logs

---

# 🤖 LLM Configuration

Create `.env`:

```
OPENAI_API_KEY=your_key
GROQ_API_KEY=your_key
LLM_PROVIDER=openai   # or "groq"
```

---

# 🧪 Running Tests

```bash
pytest -v
```

### Covered Scenarios:

- ✅ Happy path → auto_approve
- ⚠️ Low confidence → hitl_review
- 🤖 LLM matching triggered
- ❌ Invalid input → HTTP 422
- 💥 LLM failure → graceful fallback

---

# 🧠 Key Design Decisions

### 1. Non-Destructive Envelope Enrichment

Each stage appends results without modifying upstream data.

### 2. Separation of Concerns

- Routes → HTTP layer
- Services → business logic
- Schemas → data contracts
- LLM client → external integration

### 3. Config-Driven Behavior

All thresholds and rules come from the input envelope (not hardcoded).

### 4. Resilience First

- LLM failures handled gracefully
- Automatic fallback to HITL
- Retry + timeout handling

### 5. Observability

- Structured audit trail per stage
- Traceable via `envelope_id`

---

# ⚠️ What’s Skipped (Trade-offs)

- No database (uses in-memory catalog)
- No authentication/authorization
- No async queue (Celery/Kafka)
- Limited schema validation (can be extended)

---

# 🔧 What I Would Improve Next

Replace catalog matching with a **retrieval-augmented approach (RAG)**:

- Store catalog in vector database (FAISS / Pinecone)
- Retrieve top-k candidates via embeddings
- Pass only relevant items to LLM

### Benefits:

- Better accuracy
- Reduced token usage
- Scales to large datasets

---

# 🧾 Example Flow

```
POST /process
↓
Validation Service
↓
Matching Service (if needed)
↓
Decision Routing
↓
Audit Trail Updated
↓
Return enriched envelope
```

---

# 🧠 Summary

This project demonstrates:

- Clean, extensible service architecture
- Practical LLM integration patterns
- Robust failure handling
- Clear audit-driven decision making

---

# 👨‍💻 Notes

The focus was on:

- reliability over complexity
- clear separation of responsibilities
- explainability of every decision

---
