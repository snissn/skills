---
name: treedb-mcp-evaluator
description: Continuously evaluate treedb-repo-mcp tooling (retrieval quality, AST symbol precision, latency, dynamic repo lifecycle, GPU backfill reliability, telemetry, and owner dashboard UX) during real agent usage, then implement, test, deploy, and re-verify targeted bug fixes and product improvements in tree-db/treedb-repo-mcp. Use whenever auditing MCP search quality, diagnosing slow/zero-hit/failing MCP calls, or running a dogfooding improvement pass on treedb-repo-mcp.
---

# TreeDB MCP Evaluator & Continuous Improvement

Use this skill to evaluate `treedb-repo-mcp` against real live workloads, turn observed friction into prioritized fixes or product improvements in `tree-db/treedb-repo-mcp`, verify with race and performance gates, deploy, and measure the before/after delta.

## When To Use

Activate this skill when:

- running a periodic or post-deploy evaluation pass against a live `treedb-repo-mcp` server (fleet default `http://192.168.0.185:7337/mcp`, dashboard `http://192.168.0.185:7337/dashboard`);
- an agent hits friction during normal work (zero-hit queries that should match, slow p95 calls, truncated results, sync/GraphQL errors, stale indexes, backfill stalls, or missing dashboard/tool ergonomics);
- verifying that a new `treedb-repo-mcp` feature or bug fix improved live retrieval quality, reliability, or latency without regressing other paths.

Do not use this skill for routine read-only repository searches (use `treedb-repo-mcp-search`) or purely operational restarts without code improvements (use `treedb-repo-mcp-ops`).

## Evaluation Dimensions

Score every live pass across six dimensions (full thresholds and templates in [references/eval-rubric.md](references/eval-rubric.md)):

1. **Retrieval Precision & Recall**: `search`, `search_code`, `search_github`, `phrase_search` hit quality, zero-hit rate, truncation rate, and zero `TextBlockMaxFallbacks`.
2. **AST Symbol Navigation**: `find_symbol` definition-first ranking (`defs_only: true`), latency (<10 ms), and multi-language coverage.
3. **Freshness & Commit-Exact Fidelity**: `head_sha == indexed_sha`, `lag_commits == 0`, `ref` overlay accuracy, and clean watcher/poller state.
4. **Lifecycle & GPU Backfill Reliability**: `register_repo` lexical-first speed (~5–30 s), serialized GPU backfill progress, transient network/GraphQL retries, and `14d` idle eviction hygiene.
5. **Latency, Storage & FD Hygiene**: p50/p95 query latency, sealed vs micro posting blocks, disk footprint, and zero leaked/unlinked FDs.
6. **Telemetry & Owner Dashboard UX**: `/dashboard`, `/api/dashboard`, `/api/turns`, `/api/events`, secret-scanning enforcement, and actionable error/zero-hit visibility.

## Continuous Improvement Workflow

### 1. Capture a live baseline scorecard

Run the zero-dependency probe [scripts/eval_probe.py](scripts/eval_probe.py) against the live server:

```sh
python3 scripts/eval_probe.py --url "${TREEDB_MCP_URL:-http://192.168.0.185:7337/mcp}"
```

Inspect:
- Per-repo `health`, `health_reason`, `embedding_state`, `lag_commits`, and `disk_mib`.
- 24h telemetry overview (`error_rate_pct_24h`, `p50`/`p95` latency, `zero_hit_queries_24h`, `fallback_queries_24h`) and `/api/events?errors_only=true` / `?zero_hits=true`.
- Live probe latencies and `explain.serving` fallback counters.

### 2. Triage observed friction into prioritized work

Classify each finding using [references/eval-rubric.md](references/eval-rubric.md):

- **P0 — Reliability & Correctness**: sync/GraphQL failures, crash/WAL errors, silent truncation, stale/wrong `ref` results, secret leaks.
- **P1 — Retrieval Quality & Performance**: false zero-hits, weak ranking, unsealed micro posting blocks hurting latency, slow p95 queries.
- **P2 — Agent DX & Owner Dashboard UX**: missing filters/fields, unclear error messages, dashboard visibility gaps, skill/CLI rough edges.

Pick the top 1–3 highest-leverage, tightly scoped improvements per pass rather than mixing unrelated refactors.

### 3. Implement focused fixes with regression tests

In `tree-db/treedb-repo-mcp`:
- Keep `go.mod` clean (zero `replace` directives).
- Add a targeted unit or integration regression test for every bug fix and telemetry/API addition.
- Keep `SKILL.md` / `scripts/mcp_call.py` / `references/tool-reference.md` in sync whenever tool schemas or endpoints improve.

### 4. Enforce correctness, race, and performance-regression gates

Before committing or deploying any change:

```sh
go vet ./...
go test -race ./...
```

- **Performance-regression gate**: Material regressions in query latency (p50/p95), ingest throughput, allocations, or disk footprint block mergeability/deployment until optimized or explicitly accepted by the owner.

### 5. Deploy safely and re-run `eval_probe.py`

- Follow `treedb-repo-mcp-ops` safe swap procedures (exact-PID stop, binary backup `.bak`, never delete `gh-cache/items.jsonl` or live DB directories; if a large GPU backfill is >85% done, wait briefly before restarting).
- Re-run `scripts/eval_probe.py` against the live endpoint and compare before/after metrics (errors cleared, new telemetry visible, latencies equal or faster).

### 6. Record the pass in live telemetry & durable memory

- Log the evaluation + improvement summary via `register_turn` (`status: "done"`, `repo: "tree-db/treedb-repo-mcp"`, concise before/after delta, no secrets).
- Optionally persist durable architectural gotchas via `memory_retain` so future agents don't re-hit the same issue.

## Failure Handling

- If `eval_probe.py` cannot reach `/health`, check server connectivity first (`treedb-repo-mcp-ops`) before blaming application code.
- If a post-deploy probe shows a regression or unhealthy `/health`, immediately roll back to `treedb-repo-mcp.bak`, restart, and report the failure with logs.
- Never delete production TreeDB directories or `gh-cache/items.jsonl` during an evaluation pass.

## Final Report Format

Report every evaluation + improvement pass concisely:

- **Baseline Scorecard**: live health, errors, latencies, and telemetry signals found by `eval_probe.py`.
- **Fixes & Improvements Shipped**: commit SHA(s), files changed, and tests added.
- **Verification**: `go vet`, `go test -race`, and before/after `eval_probe.py` delta.
- **Next Backlog Items**: remaining P1/P2 opportunities queued for the next pass.
