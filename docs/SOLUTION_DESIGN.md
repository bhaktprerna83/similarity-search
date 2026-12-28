# Solution Design

## Problem

Solari support agents manually search resolved tickets and may miss relevant precedents or give inconsistent answers. The v1 prototype should surface likely resolved examples quickly and explicitly gate weak matches.

## Assumptions

- The supplied `data/tickets.json` is the historical resolved-ticket source.
- Three results is the default and the API allows configurable `k`.
- Resolution notes are display context and must not contribute to retrieval features.
- A single-process in-memory index is sufficient for the 40-ticket case study.
- Snowflake/other unseen integrations should return an explicit no-match rather than fabricated precedent.

## Architecture

React calls FastAPI `POST /similar-tickets`. FastAPI validates the request and delegates to an in-memory `SearchService`. Startup loads JSON, fits a TF-IDF vectorizer once, and stores the historical sparse matrix. Subject is repeated to give it more retrieval weight. Cosine similarity ranks candidates; the top score is compared to `NO_MATCH_THRESHOLD`, with `NO_STRONG_MATCH` returned below the threshold.

```text
React -> FastAPI -> SearchService -> TF-IDF/cosine -> gate -> JSON -> React
                   |
                   +-- startup JSON index
```

## Trade-offs

TF-IDF/cosine is fast, deterministic, explainable, and appropriate for the timebox, but weaker than embeddings for semantic paraphrases. Subject weighting improves some matches at the cost of making ranking choices less neutral. An in-memory index minimizes operational complexity but cannot serve 100k+ records or multiple replicas. Metadata filtering and LLM summaries are omitted from v1.

## Future work

With more data/time, add held-out threshold calibration, incremental/restartable indexing, stronger normalization, semantic retrieval, observability, filters, authentication, and a production data source. Qdrant/LangGraph/embeddings may then be justified if measured recall/latency gains exceed their operational cost.
