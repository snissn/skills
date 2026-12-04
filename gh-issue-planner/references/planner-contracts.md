# Planner Contracts, Performance Gates & Tracker Rules

Reference contracts extracted from `gh-issue-planner/SKILL.md` (progressive disclosure).

## Total Completion Packet & Consumer-Seam Prototyping

- Every executable issue names its intended deliverable (`pr`, `issue-update`, `decision`, `artifact`), target location, acceptance evidence, and authoritative acceptance owner.
- Implementation packets own affected production callers/fallback, code, risk-relevant tests, docs, performance evidence, and acceptance, normally in one PR.
- **Consumer-seam prototype before freezing substrate PRs:** When splitting a workstream into a substrate PR (e.g., `commitlog` pool) and a consumer wiring PR (e.g., `TreeDB/db`), sketch/prototype the consumer call sites *before* freezing the substrate PR's public API so the substrate ships the exact helpers consumers need rather than requiring 5+ follow-up API additions.
- Keep test-first start, implementation, and close as logical phases inside one completion packet, not separate PR/push/CI cycles.

## Performance-Sensitive Feature Contract

Apply to every performance-sensitive or performance-objective issue. Compose with [Go Performance Optimization](../../go-performance-optimization/SKILL.md) when Go runtime performance is material:

- **Outer-Lock Serialization Check (Mandatory for Concurrency/Throughput Tickets):** During Documentation & Code Preflight, list **every mutex/lock held above the target substrate** on the public call path (e.g. `db.writeMu`, `commandWALRawPublishMu`) and explicitly decide up front whether removing/sharding the outer lock is in scope for this ticket or a planned follow-up. Never ship a parallel substrate without documenting whether callers are still serialized above it.
- **Public-path proof:** Name the production entry point, eligibility/fallback conditions, and public-entry red-to-green regression; assert activation via an existing selector/counter when outputs alone could hide fallback.
- **Allocation audit & evidence:** Audit hot-path allocations, copies, and lifetime; measure `B/op`, `allocs/op`, and peak/live heap (`RSS`/`HeapInuse`) where caching or reuse affects residency.
- **Comparable before/after:** Identical-command before/after evidence on the same host for existing paths, or existing-path guardrail + feature-enabled incremental cost/scaling for new behavior.
- **Regression & insufficient-improvement gates:** Material regressions block completion unless explicitly accepted with evidence; optimization PRs that miss their north-star target remain incomplete until fixed, re-scoped, or linked to a measured blocking follow-up.

## Proportional Reassessment & CI Flake Policy

- Match reassessment to uncertainty: concrete known-solution work runs directly; uncertain mechanisms name a consequential assumption + bounded decision point; abstract outcomes reassess at named implementation/evidence boundaries.
- For CI failures and noisy gates, compose with [recurring-ci-flakes.md](../../github-pr-mergeable/references/recurring-ci-flakes.md) and `ci_merge_gate.py`:
  - Preserve failing run/job/attempt logs before any rerun.
  - Fix in-scope/graph-caused CI errors causally immediately (never merge around red/pending CI).
  - Unrelated flaky tests spawn one focused parallel flake-repair workstream off `origin/main` without blocking unrelated product nodes.

## Tracker & Graph Rules

- Keep the graph minimal: every child owns a total executable packet, decision gate, or final evidence; assign every completion gate exactly one authoritative owner.
- Narrow or supersede overlapping issues before execution; preserve mature history issues via cross-links and disposition comments rather than rewriting them.
- Classify every PR-bearing milestone as `not performance-relevant`, `possibly performance-relevant`, `performance-sensitive`, or `performance-objective`.
- Require test-first development (unit, contract, integration, reopen/recovery, fault-injection, or `-race` tests) or an explicit documented exception.
- Require **both** programmatic exact-head gates from `github-pr-mergeable` before merge: `ci_merge_gate.py --check` (exit `0`) and `codex_review_gate.py --check` (exit `0` or qualifying `INTERNAL_SUBAGENT_REVIEW` fallback on `CODEX_REVIEW_UNAVAILABLE_QUOTA`).
- Plan local cleanup (worktrees, benchmark DBs, caches) in the owning packet under [disk-cleanup.md](../../codex-issue-graph-executor/references/disk-cleanup.md).
- Check `gh label list --repo <owner>/<repo>` before creating issues; only use existing labels unless authorized to create new ones.
- Use single-quoted heredocs (`<<'EOF'`) and `--body-file /tmp/<issue>.md` when creating/editing issues to prevent shell expansion.
