import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.search_service import SearchService


service = SearchService(ROOT / "data" / "tickets.json")
cases = json.loads((ROOT / "evals" / "golden.json").read_text(encoding="utf-8"))["cases"]

recall_hits = 0
reciprocal_ranks = []
no_match_correct = 0
match_cases = 0
latencies = []

for case in cases:
    start = time.perf_counter()
    result = service.search(case["subject"], case["description"], k=3)
    latencies.append((time.perf_counter() - start) * 1000)

    if case["no_match"]:
        no_match_correct += result["status"] == "NO_STRONG_MATCH"
        continue

    match_cases += 1
    returned = [match["ticket_id"] for match in result["matches"]]
    expected = set(case["expected"])
    if expected.intersection(returned):
        recall_hits += 1
    ranks = [returned.index(ticket) + 1 for ticket in returned if ticket in expected]
    reciprocal_ranks.append(1 / ranks[0] if ranks else 0)

latencies.sort()
p95 = latencies[max(0, (95 * len(latencies) + 99) // 100 - 1)]

print(f"Recall@3: {recall_hits / match_cases:.3f}")
print(f"MRR: {sum(reciprocal_ranks) / len(reciprocal_ranks):.3f}")
print(f"No-match checks: {no_match_correct}/{sum(case['no_match'] for case in cases)}")
print(f"Observed P95 latency: {p95:.3f} ms")
