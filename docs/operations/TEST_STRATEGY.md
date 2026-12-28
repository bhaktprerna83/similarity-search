# Test Strategy

- Loader/search unit tests validate schema failures and representative retrieval behavior.
- API tests cover health and `/similar-tickets`.
- Golden evaluation cases cover Recall@3, MRR, no-match behavior, and local lookup latency.
- Manual frontend checks cover presets, configurable result count, match cards, and no-match guidance.
- Frontend build verification uses `npm run build`.

Known limitations: the case-study golden set is small, threshold calibration is heuristic, and lexical tests may not generalize to semantic paraphrases.
