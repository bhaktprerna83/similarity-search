# TF-IDF Similarity Design

At startup, each historical ticket is transformed from `"subject subject description"` into a TF-IDF sparse vector. Resolution notes, tags, and status do not contribute to retrieval. A query uses the same subject/description representation and cosine similarity. Results are sorted descending and bounded by configurable `k` (default 3).

The top score is gated against `NO_MATCH_THRESHOLD` (default 0.55). If the top score is below the threshold, the response is `NO_STRONG_MATCH` with no matched ticket IDs. If above, matches and explainable shared-term reasons are returned. Shared-term reasons are best-effort; fallback text is used if there are no useful shared terms.
