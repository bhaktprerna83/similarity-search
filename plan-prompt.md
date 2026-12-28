Act as a Senior Forward Deployed Engineer and Solution Architect.

We are starting from an empty GitHub repository for the Solari Analytics Support Ticket Similarity Assistant case study. First inspect case-study-brief.md, tickets.json, README.md and any available starter utilities. Do not invent missing files. Do not write code or create files until I approve the plan.

Design a lean, working full-stack solution within the 3-4 hour case-study expectation.

MANDATORY STACK:
- frontend/: React + Vite, with a simple ticket entry form and ranked results UI.
- backend/: Python + FastAPI, exposing POST /similar-tickets and GET /health.
- TF-IDF and cosine similarity using subject and description, excluding historical resolution notes from retrieval features.
- Precomputed in-memory TF-IDF vectorizer and historical sparse matrix initialized once at startup.
- Ranked top-3 matches with scores, explainable match reasons, original historical resolution notes, and configurable no-match threshold.
- pytest unit and API tests.
- evals/: small human-labeled golden dataset with Recall@3, MRR, no-match checks and latency observations.

MONOREPO STRUCTURE:
frontend/, backend/, data/, docs/, evals/, presentation/, starter_kit/.
Preserve original supplied materials.

ESSENTIAL DOCUMENTS:
README.md, SOLUTION_DESIGN.md (mandatory 1-2 pages), PROJECT_CONTEXT.md, SIMILARITY_SEARCH_DESIGN.md, TEST_STRATEGY.md, AGENTS.md.
Document assumptions, architecture, risks, tradeoffs, setup, test commands and limitations. Other design documents can be future enhancements; do not generate repetitive or empty documentation.

Do not implement LLMs, embeddings, vector databases, Redis, microservices or an autonomous multi-agent framework in v1. Use a simple Python search service instead.

PLAN OUTPUT:
1. Exact project file tree
2. Architecture and request/response data flow
3. Phased implementation plan with time budget
4. Acceptance criteria for frontend, backend and evaluations
5. Exact Windows PowerShell setup, test and run commands
6. Risks, assumptions and tradeoffs
7. Demo script and what to cut if time runs short

Stop after producing the plan and wait for my approval.
