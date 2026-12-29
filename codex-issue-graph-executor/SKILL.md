---
name: codex-issue-graph-executor
description: "Execute GitHub issue graphs toward agreed outcomes with accepted decisions, ticket revisions, artifacts, and merged PRs. Use GPT-6.2 Sol-only delegation by default, provisional dependent work, conservative concurrency, and current-head PR gates. Use for graph execution, not requests to review or edit this skill."
---

# Codex Issue Graph Executor

Execute GitHub issue/PR dependency graphs end-to-end (`execute-and-merge` by default): inspect live state, delegate safe independent work via Codex subagents (never Orca/Pi commands), deliver and verify each node's accepted output, drive PRs through exact-head readiness gates, and merge in topological order. Do not stop at an opened PR or pending CI/review; keep monitoring until gates resolve.

## Quick CI Watch & Merge Gate Commands

```sh
SKILLS="${SKILLS_ROOT:-${CODEX_HOME:-${HOME}/.codex}/skills}"

# 1. Watch CI quietly & fail-fast (wakes on first failed job; REST fallback on GraphQL rate limit):
python3 "$SKILLS/github-pr-mergeable/scripts/watch_ci.py" \
  --repo <OWNER>/<REPO> --pr <PR> --head <HEAD_SHA> --base <BASE_SHA> \
  --run-id <RUN_ID> --run-attempt <RUN_ID>:1 --poll-interval 20 --max-wait 3600
# (For quick single-PR starts, --auto-pin resolves and pins current head/base SHAs automatically.)

# 2. Fetch early failed job log immediately while sibling jobs still run:
gh api /repos/<OWNER>/<REPO>/actions/jobs/<JOB_ID>/logs

# 3. Fallback ONLY if watch_ci.py is unavailable (ALWAYS pass --fail-fast):
gh pr checks <PR> --repo <OWNER>/<REPO> --watch --fail-fast -i 20

# 4. Exact-head pre-merge gates (BOTH must exit 0 before merge):
python3 "$SKILLS/github-pr-mergeable/scripts/ci_merge_gate.py" \
  --repo <OWNER>/<REPO> --pr <PR> --head <FULL_HEAD_SHA> --base-branch <BASE> --check
python3 "$SKILLS/github-pr-mergeable/scripts/codex_review_gate.py" \
  --repo <OWNER>/<REPO> --pr <PR> --check
```

## Default Authorization & Routing

- **Merge authorization** is granted by default for PRs in the selected graph (scoped to the target repo, parent tracker, child issues, and adopted PRs). Workers may open/update PRs, never merge unless explicitly delegated.
- **Provisional work-ahead** is enabled by default: start dependent nodes as soon as predecessors reach `dependency-ready` with usable contract snapshots; do not wait for predecessor CI/review/merge.
- **Proactive async flake repair** is authorized within the same repo: capture failing run/job/attempt logs *before* any rerun, open/adopt a focused flake issue, dispatch a background worker off `origin/main`, and drive it through normal gates without blocking unrelated product PRs.
- **Model routing (`gpt-6.2-sol`):** Normal concurrency `<= 1` (up to `2` under the conservative budget; never `> 2` without user opt-in). Workers are direct children and may not delegate recursively. See [references/model-routing.md](references/model-routing.md).
- **Coordinator visibility in TreeDB MCP:** Keep harness-native parent ↔ direct-child subagent messaging for internal worker chatter and use `treedb` `agent_message` (+ `watch_messages.py`) for peer ↔ peer coordination across conversations/hosts. On worker dispatch or scope expansion, the coordinator calls `agent_lease(action="acquire", resource="pr:<N>" | "issue:<N>", repo="<OWNER>/<REPO>", owned_paths=[...], summary="...")` (releasing on merge/close) so peers get automatic path-overlap collision warnings, and calls `register_turn` at major milestones (wave start, PR opened, review-fix cycle, merged) so `/dashboard` reflects live progress without subagents spamming turns.
- **Disk cleanup:** Reclaim released worktrees, disposable outputs, and graph-owned Go build caches via `scripts/gocache_prune.py` under [references/disk-cleanup.md](references/disk-cleanup.md).

## Node Deliverable Contract

Record each node's primary deliverable (`pr`, `issue-update`, `decision`, or `artifact`), target location, acceptance criteria, and acceptance owner. Do not open a PR solely to wrap an accepted non-PR output. Parent completion requires its agreed outcome gates, not merely child outputs or linked follow-ups.

## Checkpoint And Evidence Pushes

Run the mandatory local pre-push gate (`gofmt -l`, `go vet`, affected tests, non-import AST/inventory/doc guards) before every push. For non-trivial initial or review-fix pushes touching concurrency/locks/atomics, cache eviction/accounting, wire/on-disk formats, state machines, or `>50` non-test LOC, apply `github-pr-mergeable`'s **Pre-Push 60-Second Adversarial Self-Review Gate** (run a ~60s fresh-context read-only `INTERNAL_SUBAGENT_REVIEW` in the coordinator, or run the 5-point cold-diff `LOCAL_MOCK_SUBAGENT_REVIEW` boundary checklist in depth-1 workers / hand the local commit back to the coordinator's read-only reviewer on high-churn PRs). On all review follow-ups (regardless of repair size), enforce **Minimal-Boundary Scope Containment & Anti-Churn Guards**: prefer minimal fail-closed boundaries over rewriting untouched pre-existing subsystems; verify **Dual Invariants** (both termination under zero-progress churn and full-scale completeness without magic-number cutoffs) in the same commit; whenever `finding_head_count >= 2` across Codex, `treedb-autoreview`, or CodeRabbit (or independently whenever a repair exceeds `30` non-test LOC of concurrency/state-machine/subprocess logic), hold `git push` for coordinator `INTERNAL_SUBAGENT_REVIEW` (or exact-candidate `LOCAL_MOCK_SUBAGENT_REVIEW` when delegation is unavailable and target-repo policy does not require an independent reviewer); and at `finding_head_count >= 3` or `>3×` ticket LOC growth, stop adding ad-hoc patch flags/counters and simplify the full `<base>..HEAD` state machine as a closed system or split secondary subsystem scope. Keep incomplete iterations in Draft PRs, batch review fixes + base sync into one push while `@codex review` is pending, and refresh live PR-head mappings before any repo-supported CI-skip on a non-PR checkpoint. Full storage, shared `GOCACHE`, execution budget, and hosted CI capacity policy: [references/storage-budget-and-ci-policy.md](references/storage-budget-and-ci-policy.md) and [references/ci-capacity.md](references/ci-capacity.md).

## Critical-Path Finalization And Monitoring

- Finalize mature issue-complete PRs locally unless delegation enables concrete parallel work. Never poll a delegated finalizer more often than once per 15 minutes.
- Use `github-pr-mergeable/scripts/watch_ci.py` (symlinked at `scripts/watch_ci.py`; see [references/ci-watcher.md](references/ci-watcher.md)) asynchronously — never block on bare `gh pr checks --watch` or `gh run watch` without `--fail-fast`.
- Audit policy from each PR's actual head/worktree (all root + nested `AGENTS.md`).
- Request `@codex review` only after maturity gate + `codex_review_gate.py` check. On concrete `CODEX_REVIEW_UNAVAILABLE_QUOTA`, use `INTERNAL_SUBAGENT_REVIEW` per [../github-pr-mergeable/references/internal-review-fallback.md](../github-pr-mergeable/references/internal-review-fallback.md).
- Never merge with red/pending CI, `--admin`/`--auto` bypasses, unresolved threads across Codex/CodeRabbit/other reviewers, or unaccepted material performance regressions. Verify post-merge `<BASE>` push CI after every merge.

## Workflow

1. Load repo policy (exact PR-head root/nested `AGENTS.md`) and inventory live GitHub state + base-branch CI (`ci_merge_gate.py --repo <OWNER>/<REPO> --base-branch <BASE>`).
2. Build the DAG and conflict/contract routing table; post durable state comment `<!-- codex-issue-graph-executor:state -->` on the parent tracker and proceed immediately.
3. Dispatch ready work and provisional descendants of `dependency-ready` predecessors within concurrency limits; keep one writer per conflict surface.
4. Track state transitions (`pending`, `running`, `dependency-ready`, `fix-needed`, `review-scope-reset`, `mergeable-candidate`, `merged`, `completed`, `blocked`). Use sync windows rather than constant rebasing.
5. Finalize mature PRs via `github-pr-mergeable`: batch fixes into coherent repair heads, stop before a 3rd repair head for the same material failure category, enforce both exact-head gates (`ci_merge_gate.py --check` and `codex_review_gate.py --check`), and merge in topological order.
6. Rebase/revalidate descendants after each merge, verify post-merge `<BASE>` CI, and reclaim released worktrees/caches.

## Reference Library (Read On Demand)

- **Quiet CI watcher & async continuations:** [references/ci-watcher.md](references/ci-watcher.md)
- **Worker prompt templates (read before dispatching):** [references/worker-prompts.md](references/worker-prompts.md)
- **DAG, reassessment, manifest, sync log & merge gates:** [references/dependency-execution.md](references/dependency-execution.md)
- **Bug RED/GREEN, simplification, outcome checkpoints & integrated feedback:** [references/execution-quality-and-feedback.md](references/execution-quality-and-feedback.md)
- **Storage, shared `GOCACHE`, execution budget, parallel slices & CI capacity:** [references/storage-budget-and-ci-policy.md](references/storage-budget-and-ci-policy.md), [references/ci-capacity.md](references/ci-capacity.md), [references/disk-cleanup.md](references/disk-cleanup.md)
- **Model routing, GPT-6.2 Sol compatibility & bounded advisers:** [references/model-routing.md](references/model-routing.md)

## Final Report

Lead with the outcome and report: node states & deliverables, PRs merged / issues closed, tests/benchmarks/CI/review evidence, routing used (including fallbacks), deferred blockers with owners, worktree/branch/disk cleanup status, and durable state link.
