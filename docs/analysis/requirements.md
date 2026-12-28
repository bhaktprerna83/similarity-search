# Requirements Specification

## 1. Functional Requirements
* **FR-1 (Ticket Input):** Accept a new ticket payload with `subject` (required), `description` (required), and optional `category` and `tags`.
* **FR-2 (Hybrid Retrieval):** Return the top-k (default `k=5`) similar historical resolved tickets using combined dense semantic similarity and sparse lexical (BM25) matching.
* **FR-3 (Metadata Filtering):** Allow optional filtering by `category`, `status`, or `tags`.
* **FR-4 (Confidence Gating):** Compare the top fused similarity score against a configurable `MIN_CONFIDENCE_THRESHOLD`. If below threshold, return status `NO_STRONG_MATCH` with escalation guidance rather than low-quality matches (explicitly validated with the Snowflake integration failure case).
* **FR-5 (Resolution Context):** Each returned match must include `ticket_id`, `category`, `subject`, `resolution_notes`, `tags`, `created_at`, and normalized `score`.
* **FR-6 (Optional Summarization):** When `ENABLE_LLM_SUMMARY=true`, generate a concise 1–2 sentence resolution hint citing matched `ticket_id`s.
* **FR-7 (Agent UI):** Provide a React split-pane interface with a ticket form, preset demo buttons (including Snowflake), match cards, score badges, and empty-state messaging.

## 2. Non-Functional Requirements
* **NFR-1 (Performance):** P95 retrieval latency < 500 ms (excluding optional LLM summarization).
* **NFR-2 (Determinism):** Scoring and threshold gating must be deterministic and reproducible across identical inputs.
* **NFR-3 (Scalability):** Vector/sparse index must support horizontal scaling and payload filtering as ticket volume grows past 100k+ records.
* **NFR-4 (Observability):** Log query latency, top score, confidence gate decision, and matched IDs in structured JSON logs.
* **NFR-5 (Local Reproducibility):** Entire v1 stack must boot locally via `docker-compose up` plus a single seed command.

## 3. Acceptance Criteria
1. Submitting a query mirroring an existing issue (e.g., UTC/local timezone sync discrepancy) returns the relevant historical ticket (`T-1104` / `T-1401`) in the top 3 results.
2. Submitting the unseen **Snowflake integration failure** fixture returns `status: "NO_STRONG_MATCH"` and displays escalation guidance in the UI.
3. All unit/integration tests pass in CI (`pytest`) and frontend builds cleanly (`npm run build`).