# TreeDB MCP Evaluation Rubric & Triage Templates

Use this rubric during every `treedb-mcp-evaluator` pass to score live health, prioritize fixes, and record repeatable before/after deltas.

## 6-Axis Scoring Rubric

| Axis | Pass (Green) | Warn (Amber) | Fail (Red — Fix First) |
| --- | --- | --- | --- |
| **1. Retrieval Precision & Recall** | Top-3 hits relevant; `TextBlockMaxFallbacks == 0`; `FullDocumentScanFallbacks == 0`; 24h zero-hit rate < 10% | Occasional zero-hits on valid queries or high `truncated` rate | `TextBlockMaxFallbacks > 0`, missing indexed content, or broken mode dispatch |
| **2. AST Symbol Navigation** | `find_symbol` returns true definitions first (`is_def: true`) in < 10 ms | Latency 10–50 ms or noisy prototype ranking | Missing symbols for supported languages or > 50 ms latency |
| **3. Freshness & Commit Fidelity** | `lag_commits == 0`; `watching: true`; `ref` overlay exact | `lag_commits` 1–5 during active pushes | `health: "error"`, stuck sync/WAL recovery, or wrong `ref` contents |
| **4. Lifecycle & Backfill Reliability** | `register_repo` lexical-ready in < 30 s; GPU backfill progresses smoothly to `ready`; transient HTTP/GraphQL errors retry cleanly | Backfill queued > 15 m or minor retry warnings | Unretried transient GraphQL/HTTP failures, failed unmounts, or leaked managed dirs |
| **5. Latency, Storage & FD Hygiene** | `p50 < 25 ms`, `p95 < 150 ms`; sealed posting blocks dominate after Stage 1/2; zero leaked unlinked FDs | `p95` 150–400 ms or high unsealed `micro_posting_blocks` during Stage 1 | `p95 > 400 ms`, runaway disk growth, or FD leaks |
| **6. Telemetry & Dashboard UX** | `/dashboard`, `/api/dashboard`, `/api/turns`, `/api/events` HTTP 200; secret gate active; zero-hit/error/fallback signals visible | Missing filter or minor display roughness | Dashboard 5xx, broken controls, or unredacted secrets in telemetry |

## Priority Definitions

- **P0 (Fix Immediately)**: Production `health: "error"`, data loss/corruption risk, unretried transient network/GraphQL errors breaking sync, broken search/symbol correctness, or security/secret-gate gaps.
- **P1 (High-Leverage Quality/Perf)**: Material latency or allocation regressions, unsealed posting blocks slowing lexical-first queries, false zero-hits, or poor ranking.
- **P2 (Agent DX & Product Polish)**: Richer `/api/events` or `/dashboard` telemetry, clearer error messages, CLI helper ergonomics, and skill updates.

## Improvement Log Entry Template

```markdown
### Eval Pass — YYYY-MM-DD (Target: <url>)
- **Baseline**: overall_health=<...>, repos=<N>, errors_24h=<N>, p50=<X>ms, p95=<Y>ms, zero_hits_24h=<N>
- **Findings**:
  1. [P0|P1|P2] <symptom observed in live telemetry/probe> -> <root cause>
- **Changes Shipped**:
  - <file>: <fix + regression test>
- **After**: overall_health=<...>, errors_24h=<N>, p50=<X>ms, p95=<Y>ms, probe checks=<PASS>
- **Next Queue**: <remaining P1/P2 items>
```
