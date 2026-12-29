---
name: "github-pr-mergeable"
description: "Drive one or more GitHub pull requests through mergeable readiness, and merge only when repo policy and user authorization permit: deep review, test/benchmark coverage, PR description quality, latest-head CI, AI review resolution, and optional merge execution."
---

# GitHub PR Mergeable Loop

Drive eligible GitHub PRs to objective mergeable readiness. Merge **only** when operating mode is `coordinator-merge`, repo policy permits agent merge, and the user authorized it; otherwise default to `readiness-only` and hand off mergeable evidence.

## Quick Scripts Reference (All Bundled Under `scripts/`)

```sh
SKILLS="${SKILLS_ROOT:-${CODEX_HOME:-${HOME}/.codex}/skills}"

# 1. Watch CI quietly & fail-fast (wakes on first failed job OR early TreeDB Automated Code Review findings; REST fallback on GraphQL rate limit):
#    Pass --ignore-base-advance on busy repos so unrelated main merges don't abort with exit 3.
#    Exits early (code 4, event "treedb_review_findings") as soon as TreeDB Automated Code Review posts actionable findings for the pinned head (pass --ignore-treedb-review to opt out after dispositioning on an unchanged head).
#    Add --watch-codex to wait for BOTH CI + @codex review in one background watcher.
#    With --run-id, add --wait-for-run-completion so gh run rerun --failed works immediately on exit 1.
python3 "$SKILLS/github-pr-mergeable/scripts/watch_ci.py" \
  --repo <OWNER>/<REPO> --pr <PR> --auto-pin --ignore-base-advance --poll-interval 20 --max-wait 3600
# (Or pin explicit SHAs/runs: --head <HEAD_SHA> --base <BASE_SHA> --run-id <RUN_ID> --run-attempt <RUN_ID>:1)

# 2. Fetch early failed job log immediately while sibling jobs still run:
gh api /repos/<OWNER>/<REPO>/actions/jobs/<JOB_ID>/logs

# 3. Fallback ONLY if watch_ci.py is unavailable (ALWAYS pass --fail-fast):
gh pr checks <PR> --repo <OWNER>/<REPO> --watch --fail-fast -i 20

# 4. Hard exact-head CI merge gate (MUST exit 0 before merge):
python3 "$SKILLS/github-pr-mergeable/scripts/ci_merge_gate.py" \
  --repo <OWNER>/<REPO> --pr <PR> --head <FULL_HEAD_SHA> --base-branch <BASE> --check

# 5. Hard exact-head AI review gate (Codex + CodeRabbit + all unresolved threads; MUST exit 0):
#    Add --resolve-addressed-threads to auto-resolve old bot threads that already have a reply once exact-head Codex is clean.
python3 "$SKILLS/github-pr-mergeable/scripts/codex_review_gate.py" \
  --repo <OWNER>/<REPO> --pr <PR> --check
```

## Policy Audit First

Before any merge-related action, inspect repo-local policy from the **PR head** (all root and nested `AGENTS.md`, `CONTRIBUTING.md`, PR templates, branch protection docs, and user-named trackers):
- Repo-local rules override this skill; when policy and user instructions conflict, follow the stricter/no-merge interpretation unless explicitly authorized.
- Record any review-round cap, proportionality rule, scientific acceptance path, or stop condition before requesting a reviewer.

Operating modes: `readiness-only` (default) · `mergeable-with-human-approval` · `coordinator-merge` · `warm-stacked` (drive CI + AI review to green against an open `--base <predecessor_branch>`, hold merge until predecessor lands, then retarget/rebase onto `main` and merge).

## Definition Of Mergeable

A PR is mergeable **only** when latest-head evidence proves all of:
- No merge conflicts on the latest head.
- **Exact-head CI gate green:** `scripts/ci_merge_gate.py --repo <OWNER>/<REPO> --pr <PR> --head <FULL_HEAD_SHA> --base-branch <BASE> --check` exits `0` (100% of exact-head checks/workflows including `CI Gate` green; zero pending/failed/cancelled checks; never `--admin`/`--auto` to bypass failing or pending checks; never waive a red check on the PR being merged as a flake). If `base_ci_state == "failing"`, inspect `base_failures` and ensure a causal fix or parallel `origin/<BASE>` flake-repair workstream is active before stacking merges.
- Internal deep review completed for correctness, drift, complexity, and tests covering the changed behavior.
- Performance-sensitive changes include latest-head benchmark evidence with no unaccepted regression (and pass any explicit improvement/saturation gate).
- **Exact-head AI review convergence gate green (`scripts/codex_review_gate.py --check` exit `0`):**
  - **Codex** clean on the exact latest head SHA (or qualifying `INTERNAL_SUBAGENT_REVIEW` fallback on concrete `CODEX_REVIEW_UNAVAILABLE_QUOTA` / repo-local proportional gate).
  - **CodeRabbit / other AI reviewers:** wait if `pending`; `rate_limited` with `0` unresolved threads does not block; **any unresolved thread HARD BLOCKS** even when the GitHub check run shows `✓ SUCCESS`.
  - Any code push invalidates prior clean reviews — re-converge fresh exact-head CI + review + `0` unresolved threads.
- PR description accurately records scope, linked issue, tests, benchmarks, CI/review status, risks, and merge intent.

## Performance & Improvement Gates

- **Regression gate:** A material local regression (`ns/op`, `ops/sec`, `B/op`, `allocs/op`, latency sub-timers, or domain counters) on a hot/storage/query/format path is a **blocking failure**. Profile, optimize, and rerun the identical before/after matrix on the latest head, or get explicit coordinator/user acceptance of a bounded tradeoff.
- **Improvement gate:** For optimization PRs with explicit targets, no regression is not enough. If neutral or below target, profile and iterate, re-scope explicitly, or link a real blocker issue (classify root cause: weak substrate, insufficient work shape, serial fan-in, locking, external I/O, or noise). Do not close performance stacks by documenting "insufficient improvement".

## Mandatory Local Pre-Push Gate & CI Discipline

Before **every** `git push`:
- Run formatter (`gofmt -l` for Go), static analysis (`go vet`), focused package tests, and non-import AST/inventory/doc guards (`make docs-check`, `TreeDB/internal/authorityinventory`, `TreeDB/docs`, etc.). When running cross-repo `go get github.com/snissn/<repo>@<fresh_sha>`, set `GOPRIVATE=github.com/snissn/*` to avoid `sum.golang.org` 404s.
- **Pre-Push 60-Second Adversarial Self-Review Gate (non-trivial initial & review-fix pushes):** Before pushing any non-trivial initial candidate or review-fix batch touching concurrency/locks/atomics, cache eviction/accounting, wire/on-disk formats, state machines, or `>50` non-test LOC:
  - In a subagent-capable coordinator session: commit locally first and run a bounded (~60s) fresh-context read-only subagent check (`INTERNAL_SUBAGENT_REVIEW`) on the committed candidate (`git diff <base>..<candidate_sha>`) before `git push`.
  - Inside a depth-1 worker (`EnableSubagentTools=false`, Claude worker without `Agent`, `pi_worker.py`, or a no-subagent harness like `gpt56-pro`): run the cold-diff `LOCAL_MOCK_SUBAGENT_REVIEW` boundary checklist below before pushing (or hand the local commit back to the coordinator's read-only reviewer before external review push on high-churn PRs).
  - **5-point pre-push boundary checklist:** (a) boundary inputs (`0`, `-1`, `MaxInt64`, `nil`/empty, skewed shard distributions), (b) per-lock & foreground work bounds + `Close()`/cancel `WaitGroup` race safety, (c) reservation vs resident/committed accounting invariants, (d) cross-file caller/doc/3-way-skill-parity blast radius, and (e) PR CI workflow `-run` regex coverage so newly added or modified `Test*` functions actually execute on PR CI.
  - **Dual-Invariant Pendulum Guard (Termination ↔ Liveness / Safety ↔ Completeness):** Never ship a one-sided loop, cursor, retry, reopen, or validation patch that trades a termination bug for a completeness cutoff (or vice versa). In the *same* commit and regression test, explicitly verify **both** (1) **Termination / Safety** under adversarial zero-progress churn (equal-size replacements, read-hit promotions, CAS contention, transient metadata edits) **and** (2) **Completeness / Liveness** at full production scale (e.g. 64 GiB / 512 shards / `>250k` entries / valid same-base continuations) without arbitrary magic-number chunk cutoffs.
- **Minimal-Boundary Scope Containment & Anti-Churn Simplification Gate:**
  - When resolving review findings, prefer minimal fail-closed boundaries (rejecting unsupported/unused option combinations on untouched subsystems, isolating capacity lanes, or splitting non-essential secondary scope into a linked follow-up issue) over multi-round speculative rewrites of untouched pre-existing code.
  - **Coordinator Hold-Before-Push (`finding_head_count >= 2` or `>30` non-test LOC repair):** Once a PR accumulates `>= 2` finding-bearing heads across any reviewer (Codex, `treedb-autoreview`, CodeRabbit — counted by `scripts/codex_review_gate.py`) or a repair modifies `>30` non-test LOC of concurrency/state-machine/subprocess code, depth-1 workers MUST commit locally (`DO NOT git push`) and return the candidate SHA for a fresh-context coordinator `INTERNAL_SUBAGENT_REVIEW` until 0 findings survive locally (in a no-subagent harness where delegation is unavailable and target-repository policy does not explicitly require an independent reviewer, complete an exact-candidate `LOCAL_MOCK_SUBAGENT_REVIEW` before pushing).
  - **3-Finding-Head State-Machine Simplification Checkpoint:** At `finding_head_count >= 3` (or `>3×` expected ticket LOC growth), STOP adding ad-hoc booleans/counters to an accreting state machine. Audit the full diff against `<base>` as one closed system: simplify to a stateless or snapshot-bounded design, enforce a minimal fail-closed boundary at the changed seam, or split the neighboring subsystem rewrite into its own ticket.
- **Cross-OS filesystem/inode check:** When touching filesystem, inode, `os.Rename`, WAL, or `mmap` code, explicitly audit Windows open-handle `os.Rename` restrictions and Linux-only paths (e.g. `FixedWALCreationSupported()`) before pushing.
- Keep incomplete iterations in **Draft PRs**; rely on surgical PR CI for ordinary changes and opt into `[ci full]`/`ci:full` when touching high-risk internals or running post-sprint qualification.
- Watch CI asynchronously via `scripts/watch_ci.py` (never bare `gh pr checks --watch` or `gh run watch` without `--fail-fast`; see [ci-watcher.md](../codex-issue-graph-executor/references/ci-watcher.md)).
- On an early failure, fetch logs immediately via `gh api /repos/<OWNER>/<REPO>/actions/jobs/<JOB_ID>/logs` and diagnose locally while sibling shards finish.
- **Flake-on-sight discipline:** For recurring/flaky failures, follow [references/recurring-ci-flakes.md](references/recurring-ci-flakes.md): capture failing run/job/attempt logs **before** any `gh run rerun --failed` and immediately file/spawn an async flake-repair lane off `origin/main` whenever `--failed` is needed.
- For timeout repairs, validate once at the original clock scope (test vs package vs job) before pushing.
- Cancel stale non-head runs when safe; never cancel the only active CI for a current PR head unless pushing a newer head.

## Detailed Reference Playbooks

- **AI review maturity gate, trigger/retry caps, CodeRabbit & thread resolution:** [references/ai-review-loop.md](references/ai-review-loop.md)
- **Internal review fallback (`INTERNAL_SUBAGENT_REVIEW` / `LOCAL_MOCK_SUBAGENT_REVIEW`):** [references/internal-review-fallback.md](references/internal-review-fallback.md)
- **Base advancement, coherent repair batches, cross-head churn, & stacked PRs:** [references/stacked-prs-and-batches.md](references/stacked-prs-and-batches.md)
- **Recurring CI flakes & timeout discipline:** [references/recurring-ci-flakes.md](references/recurring-ci-flakes.md)
- **Retained evidence velocity:** [references/retained-evidence-velocity.md](references/retained-evidence-velocity.md)

## Post-Merge Cleanup & Final Response

After an authorized merge (once the ticket/PR is resolved and no dependent work uses the branch):
- Verify post-merge base-branch CI (`scripts/ci_merge_gate.py --repo <OWNER>/<REPO> --base-branch <BASE>`): immediately open a repair PR off `origin/<BASE>` for any graph-caused regression, or spawn a parallel flake-repair workstream for unrelated flakes.
- Remove the issue worktree (`git worktree remove <path>` && `git worktree prune`) and delete the merged topic branch (`gh pr merge --delete-branch` when permitted; never touch primary checkout, dirty user worktrees, or protected/shared branches).
- Report back concisely with: PRs made mergeable/merged, remaining blockers, latest-head CI status, AI review status, tests/benchmarks run, worktree cleanup status, and remaining risks.
