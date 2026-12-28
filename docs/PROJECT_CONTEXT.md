# Project Context

Solari Analytics support-ticket similarity v1 is a local read-only prototype for agents to find resolved historical precedents.

- Dataset: `data/tickets.json`, supplied case-study ticket records.
- Stack: Python/FastAPI, scikit-learn TF-IDF/cosine, React/Vite.
- Retrieval features: subject plus description; subject weighted by repetition.
- Display fields: ticket ID, category, subject, resolution notes, tags, created date, score, reasons.
- Non-goals: Jira ingestion, authentication/RBAC, automatic replies, embeddings/vector databases, microservices, autonomous agents, and mandatory LLM output.
