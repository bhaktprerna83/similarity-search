# Business Analysis: Solari Support Ticket Similarity Assistant

## 1. Stakeholder Context
* **Organization:** Solari Analytics (~400 employees, B2B retail analytics SaaS).
* **Sponsor:** Jamie Chen, VP of Customer Success.
* **Current Volume:** ~150 new tickets/day (~54,750/year), with significant growth expected over the next 12 months.
* **Seed Baseline:** 40 resolved historical tickets (`T-1001`–`T-1705`) spanning Oct–Nov 2025 across 8 balanced categories (`auth`, `sync`, `render`, `billing`, `export`, `perm`, `perf`, `api`).

## 2. Problem Statement
Support agents currently spend excessive time manually searching historical tickets to determine whether a newly reported issue has been solved before. This leads to:
1. Slower mean time to resolution (MTTR).
2. Inconsistent resolutions across agents for recurring issues (e.g., UTC/local timezone mismatches, role/permission gaps).
3. Wasted investigation effort on net-new issues when no strong historical precedent exists.

## 3. Business Goals & Success Metrics
| Goal | Metric (v1 / Pilot) | Target |
| :--- | :--- | :--- |
| Surface relevant precedents fast | P95 similarity lookup latency | < 500 ms (hybrid retrieval only) |
| Reduce false-positive noise | No-match precision on unseen issues (e.g., Snowflake) | 100% gated as `NO_STRONG_MATCH` |
| Standardize resolution quality | Agent "helpful match" adoption rate (post-v1) | > 60% of incoming tickets |
| Support 12-month growth | Scalable ingestion & indexed lookup | 1,000+ tickets/day without re-architecture |

## 4. Assumptions & Out-of-Scope (v1)
* **In Scope:** Read-only similarity lookup over historical resolved tickets, confidence gating, resolution notes display, sample test presets.
* **Out of Scope (v1):** Live Jira webhook ingestion, RBAC/SSO authentication, automatic ticket replies, multi-language translation, and mandatory LLM summarization (kept behind a feature flag).