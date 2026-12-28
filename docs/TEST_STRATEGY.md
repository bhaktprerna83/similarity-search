# Test Strategy

## Approach
- Unit tests for backend endpoints using pytest.
- API tests for `/similar-tickets` and `/health`.
- Frontend tests for UI components.

## Evaluation Metrics
- Recall@3: Measures the percentage of relevant tickets in the top-3 matches.
- Mean Reciprocal Rank (MRR): Evaluates ranking quality.
- Latency: Ensures response time is under 500ms.

## Tools
- pytest for backend testing.
- React Testing Library for frontend testing.

## Test Cases
1. Backend:
   - Verify `/health` returns status.
   - Validate `/similar-tickets` returns correct matches.
2. Frontend:
   - Ensure ticket entry form functions correctly.
   - Confirm ranked results display properly.