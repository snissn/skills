---
name: gh-issue-planner
description: Inspect, plan, draft, create, update, reorganize, or review durable GitHub issues. Use for either a focused standalone engineering ticket or a multi-PR tracker and dependency graph, including deciding which shape fits and how existing issues should be reused or dispositioned.
---

# GitHub Issue Planner

Produce the smallest durable GitHub issue structure that fits the work: one focused standalone issue or a minimal multi-PR tracker graph.

## Operating Modes & Write Boundary

Match the user's requested mode and do not advance beyond it automatically:
- **Inspect/review:** read live issue state, classify shape, report findings; no writes.
- **Structure sketch:** propose standalone scope or tracker graph; no GitHub writes.
- **Local draft:** prepare issue bodies or graph artifacts locally; no GitHub writes.
- **Apply:** create or edit GitHub issues when directly authorized by the user (or within an authorized executor scope). Neither a detailed ticket nor a skill edit authorizes graph execution.

## Shared Preflight (Run Before Drafting)

1. **Identify mode & target repo** (`gh repo view` / user input) and inspect any named reference issue/PR.
2. **Peer Overlap Handshake (when `treedb` MCP is connected):** Call `agent_activity(limit=20)` to inspect active peers' `Goal | Repos | Owned Paths | Non-Overlap`, message any potentially overlapping peer via `agent_message` to confirm non-duplication, and record non-overlap boundaries in the drafted issue.
3. **Documentation & Code Preflight:**
   - Read applicable root + nested `AGENTS.md`, contribution/PR policy, and canonical docs at the intended base SHA.
   - Trace the production entry point, shared implementation, fallback callers, and resource lifecycle. Record exact source paths, symbols, and base SHA.
   - **Outer-Lock Serialization Check (concurrency/throughput tickets):** List every lock held above the target substrate on the public path (e.g. `db.writeMu`) and decide up front whether removing/sharding it is in scope or a planned follow-up.
   - **Consumer-Seam Prototype:** When splitting substrate vs. consumer PRs, sketch consumer call sites before freezing the substrate PR's public API.
   - Audit for safe simplifications (duplicate logic, redundant layers) and name affected docs/specs/generated-inventory guards (`TreeDB/internal/authorityinventory`, `TreeDB/docs`, `TestEnforceJSONPolicyAST`, `TestNoStdlibGzipInProduction`) in the owning packet.
4. **Issue Shape Preflight:**
   - **Standalone issue:** one repo, one coherent outcome, normally one PR, no independent dependency/evidence gates. Never force standalone work into tracker form.
   - **Tracker:** multiple independently mergeable PRs, cross-repo sequencing, existing-issue reorganization, or multiple authoritative completion gates.
   - **Automatic Fine-Grained Decomposition (Tight Single-Feature Tickets over Monoliths):** When a user request spans multiple distinct blockers, features, or subsystems, **automatically split it into many narrow, single-feature child issues** rather than bundling multiple features into a few large PRs.
     - **PR size & convergence target:** Aim for **1 coherent feature/subsystem per ticket** (roughly 1–3 primary source files, `< 1,000` non-test LOC, and a bounded edge-case surface). Bundling multiple large subsystems into one PR (e.g., CTAS + array literals, or table functions + 10 complex SQL functions) expands AI-review edge-case surface combinatorially and causes 30–45+ Codex/CodeRabbit rounds; tight single-feature PRs cut review convergence rounds by ~4–5× and land measurable progress incrementally.
     - **DAG-ready child metadata (for `agy-issue-graph-executor` & Swarm):** Every child ticket in a tracker graph MUST explicitly declare:
       1. `Owned Paths / Symbols` (disjoint file/symbol surface so parallel workers do not collide on merge/rebase; extract shared parser/AST/helper seams into a tiny predecessor or dedicated `contract_owner` ticket when needed),
       2. `Depends On` (explicit DAG edges: `none` for parallel wave leaves, or `#<issue>` / open predecessor PR branch for warm-stacked successors),
       3. `Non-Goals & Split Boundary` (what stays out of this PR to keep review surface small — prefer explicit fail-closed boundaries rejecting unsupported option combinations on untouched subsystems over expanding a surgical ticket into neighboring subsystems).
     - **CI `-run` coverage check:** When a ticket adds or modifies `Test*` functions in a package whose PR CI workflow uses a selective `-run` regex, include updating that workflow regex (or verifying automatic touched-test coverage) in `Owned Paths / Symbols` and validation commands so new or modified regression tests execute on PR CI.
     - **Warm-stacked parallelism:** When building on an **open predecessor PR**, design child issues with disjoint file/symbol ownership so they can be implemented, tested, and reviewed in parallel against `--base <predecessor_branch>` while the predecessor finishes — maximizing wall-time efficiency.

## Implementation-Ready Ticket Contract

Put the executable plan in the owning issue body (not only in chat or local scratch). Follow [references/implementation-ready-tickets.md](references/implementation-ready-tickets.md):
- Source-pinned file/symbol action map at the base SHA.
- Ordered checkbox tasks (exact file/symbol, required change, observable result).
- Explicit behavior/error/effect rules, non-goals, and remaining open decisions.
- First failing regression test (or justified exception) + runnable validation commands (including AST/inventory/reopen/race checks).
- Performance relevance class (`not performance-relevant`, `possibly performance-relevant`, `performance-sensitive`, or `performance-objective`) + required before/after evidence.
- Local cleanup owner & release event for large temporary DBs/worktrees/caches.

**Mandatory Pre-Publish Readiness Review:** Before publishing new or substantively revised executable issue bodies, run one bounded independent read-only subagent review (`EnableWriteTools=false`, `EnableSubagentTools=false`) with only the bodies, pinned source, and repo policy; require a per-ticket `READY`/`NOT READY` verdict and resolve consequential findings before publishing.

## Workflows

### Standalone Issue Workflow
1. Reuse/update an existing issue if it already owns the outcome; otherwise draft one new issue.
2. Include problem, goal, scope, non-goals, source-pinned edit map, tests, performance class, docs, and branch/PR/CI gates. No tracker boilerplate.
3. In apply mode, check `gh label list --repo <owner>/<repo>` and create/edit with `--body-file` (single-quoted `<<'EOF'` heredocs). Verify live issue and return URL + coordination boundaries.

### Tracker Workflow
1. Read [references/issue-graph-planning.md](references/issue-graph-planning.md) and [references/tracker-issue-template.md](references/tracker-issue-template.md) (plus repo extension: [references/gomap.md](references/gomap.md) for `snissn/gomap`, [references/polystore.md](references/polystore.md) for `Polynomialstore/polystore`).
2. Classify existing issues (`retain` / `narrow` / `supersede` / `close` / `defer`); assign every completion gate exactly one authoritative owner.
3. Draft the parent tracker (sequencing, invariants, non-goals, graph ledger) and implementation-ready child issues.
4. In apply mode, create parent + children via `gh issue create --body-file`, cross-link parent ↔ children, post concise disposition comments on superseded issues, and verify live links.

## Detailed Reference Playbooks
- **Total completion packets, outer-lock check, performance gates, reassessment & tracker rules:** [references/planner-contracts.md](references/planner-contracts.md)
- **Implementation-ready ticket body spec:** [references/implementation-ready-tickets.md](references/implementation-ready-tickets.md)
- **Existing design & integration review:** [references/existing-design-integration.md](references/existing-design-integration.md)
- **Issue graph planning & supersession:** [references/issue-graph-planning.md](references/issue-graph-planning.md)
- **Tracker issue template:** [references/tracker-issue-template.md](references/tracker-issue-template.md)
- **High-capability planning advisor (optional):** [references/high-capability-planning.md](references/high-capability-planning.md)
