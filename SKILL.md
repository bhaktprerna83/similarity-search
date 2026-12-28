---

### 4. `skills/ticket-similarity/SKILL.md`
```markdown
---
name: ticket-similarity-dev
description: Phased development skill for building the Solari Ticket Similarity Assistant using FastAPI, LangGraph, Qdrant, and React.
---

# Ticket Similarity Development Skill

## Instructions
1. Always inspect `context/project-context.md` and `context/tickets-schema.md` before writing code or tests.
2. Build in strict phase order:
   - **Phase A:** `docker-compose.yml` (Qdrant) + idempotent seed script for `tickets.json`.
   - **Phase B:** FastAPI service + LangGraph 4-node graph (`normalize_and_embed`, `hybrid_retrieve`, `confidence_gate`, `format_or_fallback`).
   - **Phase C:** Pytest suite verifying top-k recall on known issues and `NO_STRONG_MATCH` on the Snowflake fixture.
   - **Phase D:** React + Vite + TypeScript split-pane agent UI.
3. Keep scoring thresholds configurable via environment variables (`MIN_CONFIDENCE_THRESHOLD`, `ENABLE_LLM_SUMMARY`, `QDRANT_URL`).
4. Never fabricate historical `ticket_id`s or `resolution_notes` in fallback or summary responses.
5. Keep changes minimal, typed (Pydantic / TypeScript), and runnable locally without external API keys.