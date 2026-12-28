# Architecture & Design: Support Ticket Similarity Assistant

## 1. Selected Stack
* **API Layer:** Python + FastAPI (async, Pydantic schemas)
* **Orchestration:** LangGraph (explicit 4-node workflow)
* **Search & Vector DB:** Qdrant (dense + sparse BM25 hybrid search + payload filters)
* **Embeddings:** `fastembed` (local dense + sparse encoders for zero external API dependency in v1)
* **Frontend:** React + Vite + TypeScript

## 2. High-Level Flow (LangGraph State Graph)
```text
[Incoming Ticket]
       │
       ▼
1. normalize_and_embed   ──► clean text, compute dense + sparse vectors
       │
       ▼
2. hybrid_retrieve       ──► Qdrant RRF fusion search + optional category/tag filters
       │
       ▼
3. confidence_gate       ──► top_score >= MIN_CONFIDENCE_THRESHOLD ?
       ├── YES ──► 4a. format_matches (optional LLM summary if flag enabled)
       └── NO  ──► 4b. no_match_fallback (status=NO_STRONG_MATCH + escalation tip)

API Contract

POST /api/tickets/similar
Request:

{
  "subject": "Snowflake warehouse sync fails with auth error",
  "description": "Connector throws invalid JWT token when pulling daily retail tables from Snowflake.",
  "category": "sync",
  "tags": ["snowflake", "connector"],
  "top_k": 5
}

Response:
{
  "status": "NO_STRONG_MATCH",
  "top_score": 0.31,
  "threshold": 0.55,
  "matches": [],
  "summary": null,
  "guidance": "No strong historical precedent found. Escalate to Integrations Engineering and log as a new issue."
}