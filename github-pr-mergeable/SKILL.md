---
name: "github-pr-mergeable"
description: "Drive one or more GitHub pull requests through mergeable readiness, and merge only when repo policy and user authorization permit: deep review, test/benchmark coverage, PR description quality, latest-head CI, AI review resolution, and optional merge execution."
---

# GitHub PR Mergeable Loop

Use this skill when the user asks to make PRs mergeable, stabilize PRs, resolve reviews, get CI green, prepare a PR stack for review, or ensure Codex-required review and optional reviewer feedback are handled.

Default assumption: make eligible PRs mergeable. Merge execution is allowed only when repo policy permits it and the user has authorized merge execution, either explicitly in the current request or through a repo/workstream rule that clearly delegates it. If repo policy requires human approval, prohibits self-merge, or says agents must not merge, stop at mergeable evidence and hand off.

## Policy Audit First

Before merge-related action, inspect repo-local policy when available:

- `AGENTS.md`;
- `CONTRIBUTING.md`;
- PR templates;
- branch protection or merge policy docs;
- tracker issues or roadmap docs named by the user.

Repo-local rules override this skill. If policy and user instructions conflict, follow the stricter/no-merge interpretation unless the user explicitly authorizes a documented exception.

Audit policy from the actual checkout/worktree for **each** adopted PR, not only the coordinator's current directory. Enumerate every tracked `AGENTS.md` at the PR head (for example, `git ls-tree -r --name-only <head> | grep -E '(^|/)AGENTS\.md$'` or the recursive GitHub tree API), map changed paths to all root and nested policy files whose directory scope contains them, and read those exact-head bytes. Include an `AGENTS.md` added or modified by the PR. Record any review-round cap, proportionality rule, scientific acceptance path, or stop condition before requesting a reviewer. A repository-local review stop is merge policy, not an optional suggestion.

## Operating Modes

- `readiness-only`: make the PR or stack objectively mergeable, but do not merge.
- `mergeable-with-human-approval`: make the PR or stack mergeable and clearly state that human approval/merge is required.
- `coordinator-merge`: make and merge PRs only when repo policy allows agent/coordinator merge and the user has authorized it.

If the mode is ambiguous, default to `readiness-only`.

## Definition Of Mergeable

A PR is mergeable only when current evidence proves:

- latest PR head has no merge conflicts;
- **Hard exact-head CI merge gate (required before merge):** `python3 "${SKILLS_ROOT:-${CODEX_HOME:-${HOME}/.codex}/skills}/github-pr-mergeable/scripts/ci_merge_gate.py" --repo <OWNER>/<REPO> --pr <PR> --head <FULL_HEAD_SHA> --base-branch <BASE> --check` exits `0` (100% of exact-head checks/workflows including `CI Gate` completed and green; zero pending/in-progress/failed/cancelled checks; never pass `gh pr merge --admin` or `--auto` to bypass failing or still-running checks, and never waive a red check on the PR being merged by calling it a flake—only an explicit documented no-CI repo policy may pass `--allow-no-ci`); if `base_ci_state == "failing"`, inspect `base_failures` and ensure a causal fix (if graph/in-scope) or parallel `origin/<BASE>` flake-repair workstream (if unrelated flake) is active before stacking more merges;
- code has had an internal deep review for correctness, drift, complexity, and tests;
- tests cover the behavior changed by the PR;
- performance-sensitive changes include relevant benchmark evidence in the PR body or a PR comment, do **not** show an unaccepted material regression, and meet any explicit improvement/saturation gate unless the PR is explicitly instrumentation/safety-only or a linked blocker/waiver is recorded;
- **Hard exact-head AI review convergence gate (required before merge):**
  - **Codex review is REQUIRED** (unless repository-local proportional/scientific policy replaces it or concrete `CODEX_REVIEW_UNAVAILABLE_QUOTA` triggers a qualifying exact-head `INTERNAL_SUBAGENT_REVIEW` fallback): the exact latest head SHA MUST have an explicit completed clean Codex review (`clean_comment` / `clean_review` / structured `codex-review-state:v1` with `commit_sha == head`, `status == "completed"`, `has_any_findings == false`, `has_unresolved_findings == false`) AND zero unresolved Codex threads.
  - **CodeRabbit (and other configured AI reviewers) are CONDITIONAL ON QUOTA SUPPORT:**
    - If CodeRabbit is `queued` / `in_progress` on the exact head, **WAIT** until it finishes or reports rate-limited/quota-exhausted — never merge ahead of an in-flight CodeRabbit run.
    - If CodeRabbit reports rate-limited / quota-exhausted (`conclusion == "neutral"`, `Review rate limited` / `Review limit reached`) AND zero unresolved CodeRabbit threads exist, it does **not** block mergeability (record `coderabbit_state: rate_limited`).
    - **CRITICAL TRAP:** CodeRabbit's GitHub check run reports **`✓ SUCCESS` even when it posts `Critical`, `Major`, or `Minor` unresolved inline review threads.** Never equate `CodeRabbit: ✓` with clean! Every unresolved CodeRabbit (or Copilot/human) thread MUST be explicitly audited, fixed or refuted with source-grounded rationale in the thread, and marked resolved.
  - **Strict convergence on passing after fixes:** Whenever review findings (Codex, CodeRabbit, or internal review) result in a code push, the new head SHA invalidates all prior clean reviews. You MUST wait for fresh exact-head CI, fresh exact-head Codex clean (requesting `@codex review` if auto-review did not start on the new head), and fresh exact-head CodeRabbit convergence (`clean` with `0` unresolved threads OR `rate_limited` with `0` unresolved threads), plus `0` unresolved threads across ALL reviewers (`codex_review_gate.py --check` exit `0`), before claiming mergeable or merging.
- when repository-local proportionality or scientific stop rules replace the default Codex gate, the PR records that policy, the bounded review disposition, and the acceptance evidence required by that policy; every existing thread is still fixed or explicitly rejected with rationale;
- review threads across ALL reviewers (Codex, CodeRabbit, Copilot, human) are commented on and marked resolved where the platform supports resolution — zero dangling unresolved threads may remain when claiming mergeable or merging;
- PR description accurately states scope, tests, benchmarks, risks, and remaining caveats.

Do not use stale green checks, stale reviews, or older benchmark numbers as proof for the latest head.

## Performance Regression Gate

For any PR that touches a hot path, storage/read/write path, cache, search, decode, query, serialization, materialization, benchmark harness, or persistent format, a material local regression is a **blocking mergeability failure** by default.

A regression includes worse `ns/op`, `ops/sec`, `B/op`, `allocs/op`, rebuild/storage overhead, latency sub-timers, or domain counters caused by the PR’s own code. When evidence shows a regression:

1. Mark the PR **not mergeable / performance-blocked** in the handoff or PR comment.
2. Profile and optimize the changed path before mergeability can be claimed; remove avoidable extra work, allocations, copies, I/O, locks, scans, or setup inside the measured boundary.
3. Rerun the identical before/after benchmark matrix on the latest head and update the PR evidence.
4. Claim mergeability only if the regression is eliminated, or if a remaining evidence-backed, bounded tradeoff is explicitly documented with impact and profiles and accepted by the coordinator/user under applicable gates. A substantial speed win can justify a measured storage cost when requirements permit; distinguish pending maintenance and reserves from live data rather than assuming either explains the cost.

Do not normalize regressions as “expected overhead” without this investigation and explicit acceptance.

## Insufficient Improvement Gate

For optimization PRs with explicit improvement, saturation, latency, throughput, allocation, or counter targets, **no regression is not enough**.

If latest-head evidence is neutral or misses the stated gate:

1. Mark the PR **not mergeable / gate-blocked** unless the issue is explicitly instrumentation-only or safety-only.
2. Profile the latest head to identify the next limiter and decide whether the same PR should continue iterating.
3. If the PR cannot reasonably meet the gate, update the tracker/PR with the measured blocker and open or link a follow-up issue that blocks downstream/final-gate completion.
4. Include a root-cause classification for the miss before choosing the next action: weak substrate, insufficient work shape, serial fan-in, coordination/locking, external sync/I/O, or benchmark noise.
5. Claim mergeability only after the gate passes, the PR is explicitly re-scoped, or the coordinator/user records an explicit waiver with evidence and impact.

Do not close performance stacks by documenting "insufficient improvement" as the default outcome. The default loop is iterate, fix, or mutate the graph with a real blocker.

## Inventory First

For each PR, gather:

```sh
gh pr view <PR> --repo <OWNER>/<REPO> \
  --json number,title,url,state,headRefName,baseRefName,headRefOid,mergeStateStatus,isDraft,reviewDecision,statusCheckRollup,comments,reviews

gh pr checks <PR> --repo <OWNER>/<REPO>

gh run list --repo <OWNER>/<REPO> --branch <HEAD_BRANCH> --limit 20
```

Also inspect local branch state when working in a checkout:

```sh
git status --short
git branch --show-current
git log --oneline --decorate -n 8
```

If the worktree is dirty, preserve unrelated user edits. Use a detached worktree per PR or stack branch when that keeps changes auditable.

For exact-head CI and base-branch (`main` + sweep) health, run the fail-closed CI gate before claiming mergeable or merging:

```sh
python3 "${SKILLS_ROOT:-${CODEX_HOME:-${HOME}/.codex}/skills}/github-pr-mergeable/scripts/ci_merge_gate.py" \
  --repo <OWNER>/<REPO> --pr <PR> --head <FULL_HEAD_SHA> --base-branch <BASE> --check
```

Exit `0` proves all exact-head PR checks and workflows completed cleanly with no failures or pending gates; exit `2` reports every failing/pending check with exact `job_id` and `log_cmd` (`gh api /repos/<OWNER>/<REPO>/actions/jobs/<JOB_ID>/logs`) plus any red base-branch push or scheduled sweep runs.

For Codex review state, use the bundled classifier instead of inspecting only
the pull-request `reviews` array:

```sh
python3 "${SKILLS_ROOT:-${CODEX_HOME:-${HOME}/.codex}/skills}/github-pr-mergeable/scripts/codex_review_gate.py" \
  --repo <OWNER>/<REPO> --pr <PR> --check
```

The classifier inventories explicitly paginated issue comments, formal reviews,
and review threads without requiring version-specific `gh api --slurp` support.
Exit `0` means the Codex-specific gate is clean; exit `2` means its JSON result
names the pending request, findings, unresolved threads, hosted failure or quota,
retry exhaustion, or PR-lifetime churn stop. An `unavailable` result is not a
clean review; check the linked provider evidence and the exact-candidate fallback
contract. A churn-stop result is an action boundary, not
permission to ignore threads. If repository policy supplies a bounded
alternative scientific acceptance path, evaluate and record that path
separately. CI and the other merge gates remain separate.

## Internal Deep Review

Before requesting external/AI review, do your own review:

- read the diff against the intended base;
- identify correctness risks, behavioral regressions, race/concurrency risks, persistence/reopen risks, and missing tests;
- verify public wording does not overstate what the code proves;
- check for unnecessary complexity, dead transitional code, duplicate abstractions, and drift from the tracker/issue;
- for performance-sensitive code, look for hot-loop allocations, extra memcopies, repeated setup/open/decode, broad locks, full-column/full-index scans, stale caches, or misleading benchmark labels.

If findings are real, fix them before treating the PR as review-ready.

## Tests

Every PR should have test evidence that matches its scope.

- Before a costly package or matrix run, run existing cheap source/policy checks
  affected by the batch, such as naming, generated-file or API inventories.
  Audit and classify all changed entries together; preserve the guard itself.
- Run focused tests for the changed package/path first.
- Run broader affected tests before final review.
- Add tests when coverage is missing; do not rely only on existing tests if the PR adds new behavior.
- For persistence/storage changes, include close/reopen and corruption/mismatch tests where relevant.
- For concurrency/cache/snapshot changes, include race or concurrent sanity tests where feasible.
- For public API changes, include end-to-end API tests, not just helper tests.

Report exact commands and outcomes in the PR body or comment.

If a complete run fails only such a source/policy check and its repair changes
only tests or metadata, retain the completed runtime evidence at its actual
source and rerun the guard plus any changed-risk controls. Do not repeat an
unaffected full suite solely for that repair, or relabel older results as an
exact-head run. Required latest-head CI still applies.

## Benchmarks And Performance Evidence

If the PR touches a hot path, storage/read path, cache, search, decode, query, serialization, or materialization path, include benchmark evidence.

If a run will be retained as merge or acceptance evidence, MUST read and apply
[Retained Evidence Velocity](references/retained-evidence-velocity.md) before
scheduling expensive collection.

Benchmark comments/descriptions should include domain-appropriate metrics. For Go/Rust microbenchmarks this often includes:

- exact command;
- hardware/context if known;
- commit or branch;
- dataset shape;
- what is timed and what is excluded;
- `ns/op`;
- `ops/sec`;
- `B/op`;
- `allocs/op`;
- relevant domain counters such as rows/s, queries/s, bytes read, cache hits/misses, candidates/search, edges/search, or docs fetched.

Use markdown tables. Always include `ops/sec` when reporting `ns/op`. For other domains, use metrics that match the claimed improvement, such as wall time, per-unit latency, p95/p99, memory footprint, bundle size, browser responsiveness, GPU/CPU utilization, or per-stage timing.

Do not optimize unrelated upstream cost inside every PR. If performance drops after review fixes, identify the change that caused it, why it is needed, and whether local CPU/memcopy/allocation overhead can be removed. A PR with an unexplained or avoidable material regression is not mergeable even if CI and AI reviews are green; assess any remaining tradeoff under the regression gate above. A PR with insufficient improvement against its explicit optimization gate is likewise not mergeable until it iterates, re-scopes, or links a blocker/waiver as described above.

Within an authorized optimization graph, a measured material performance/allocation
gap alongside a correctness blocker automatically triggers independent profile-ranked
work under the active executor
([AGY](../agy-issue-graph-executor/SKILL.md#execution-policies-shared-contracts) /
[Codex](../codex-issue-graph-executor/SKILL.md#orthogonal-performance-workstreams))
and [planner](../gh-issue-planner/SKILL.md#orthogonal-performance-workstreams) policies.
Apply [Go performance guidance](../go-performance-optimization/SKILL.md) where relevant;
start eligible provisional construction without waiting for unrelated correctness
repair, within ownership and resource budgets. Route unrelated costs to their owning
packets rather than expanding every PR. This changes scheduling only: applicable
correctness, performance, review, latest-head CI, and final qualification gates remain.

## CI Discipline

Use latest-head evidence only.

### Mandatory Local Pre-Push Gate

Before **every** `git push` to a PR branch, run the repository's cheap local gate so hosted runners are never burned on avoidable format, lint, or doc-contract failures:

- Formatting: for Go repos, verify `gofmt -l $(git ls-files '*.go')` (or all touched `.go` files) is empty; for other languages, run the repo's formatter check.
- Static checks & focused tests: run `go vet` and focused `go test` on directly affected packages, plus non-import AST/inventory/doc guards (`make docs-check`, `go test ./TreeDB/internal/authorityinventory ./TreeDB/docs`, or repo-documented equivalents whenever structs, enums, roots, or specs change) so surgical PR import-cones never hide `main`-only failures.
- Draft WIP & tiered CI opt-in: keep incomplete iterations in a **Draft PR** (which avoids burning heavy cross-OS/race matrices where the repo uses tiered CI). For ordinary changes, rely on surgical PR checks; add `[ci full]` / `ci:full` (or the repo's documented full-matrix opt-in) when touching high-risk OS/mmap/durability/format internals or running final post-sprint validation.

Open or update the PR once the patch is stable and its focused test and required
pre-push checks pass. Verify the expected checks have started on that commit.
List outstanding tests or benchmarks in the PR and run them alongside hosted CI.
Post results against the tested SHA in the body or a comment. Request final AI
review at the existing maturity gate and merge once all applicable checks pass.

When a test or CI gate may be flaky or noisy, apply
[Recurring CI failures](references/recurring-ci-flakes.md): **capture the
failing run/job/attempt and log excerpt before any `gh run rerun --failed`**,
search its exact identity and prior fixes, and **proactively launch an
asynchronous bounded repair lane off `origin/main`** (via a background worker
within the executor's budget, or locally during the CI wait) rather than sitting
idle waiting to rerun failed jobs. Refresh unsuitable incidental fixture
assumptions or budgets causally; preserve the asserted invariant and intentional
deadline tests. Known recurrence permits a documented bounded gate rerun where
policy allows, not an automatic waiver or retry-until-pass repair. Already-green
current CI needs no rerun, and an adjacent flake-repair PR stays disjoint and
never blocks an eligible product merge.

When repairing a timeout, identify whether its clock covers one test, the whole
package, or the job, including earlier work sharing that budget. An isolated
test pass does not clear a package timeout. Validate the repair once at the
relevant original budget scope before another repair push; preserve the selector,
workload and relevant toolchain/resource settings. Preserve a product performance
limit or intentional deadline invariant. An incidental fixture budget may be
revised with the causal rationale and validation above; do not mistake that for
qualifying an unchanged performance limit. Use focused runs and profiles for
diagnosis before that check.

- If GitHub is backed up, cancel stale CI runs that are not for the current head of active PR branches when safe.
- In stacked/chained PRs, cancel stale runs for superseded intermediate heads after a batch propagation; keep only latest-head CI for active PR heads.
- Ensure the latest commit for each relevant PR has active or completed CI.
- Do not treat green checks from an older head as proof.
- If a check is flaky or external, document the retry/result and current status.

Useful commands:

```sh
gh run list --repo <OWNER>/<REPO> --branch <HEAD_BRANCH> --json databaseId,headSha,status,conclusion,displayTitle,workflowName,createdAt
gh run cancel <RUN_ID> --repo <OWNER>/<REPO>
# Prefer watch_ci.py (fail-fast, quiet, SHA-pinned, advisory-ack capable).
# If falling back to gh pr checks --watch, ALWAYS pass --fail-fast so an early
# shard failure wakes immediately instead of blocking for a full 30m run:
gh pr checks <PR> --repo <OWNER>/<REPO> --watch --fail-fast -i 20
# Inspect an early failed job's log while sibling jobs are still running
# (gh run view --log-failed waits until the whole run finishes):
gh api /repos/<OWNER>/<REPO>/actions/jobs/<JOB_ID>/logs
```

When fail-fast wakes on an early failure, start diagnosing and reproducing locally immediately (or dispatch an async flake worker if unrelated) while sibling shards finish—pushing immediately for clear blocking compile/format failures, or letting near-done sibling shards complete when batching fixes avoids extra CI cycles. Cancel only stale/non-head runs unless the user explicitly authorizes broader cleanup. Do not cancel the only active CI for a PR head unless you are about to push or have already pushed a newer head.

## Base Advancement Without PR Replacement

Keep the same PR while its base advances. Sync once before final review and
again only for an actual conflict, predecessor-contract change, or failing
merge-candidate test; do not continuously chase the default branch. Prefer a
repository merge queue or server-generated merge candidate when available.
Replace the PR only when its branch is genuinely irreparable under repository
policy. Any changed candidate head still requires fresh exact-head evidence.

## Coherent Repair Batches And Cross-Head Churn

Review history applies across the PR lifetime, but is advisory by default. A
repair commit does not erase earlier requests or finding-bearing heads; those
counts help detect churn without automatically blocking a new mature head.

Before every push or new review request, run one coherent repair batch:

1. Inventory all current local findings, latest-head check failures, review
   comments, unresolved threads, total PR-lifetime review requests, and
   distinct finding-bearing heads. After requesting multiple reviewers, wait
   for all to complete or for the configured bounded collection window to
   expire unless an urgent correctness issue requires immediate repair.
2. Apply any explicit repository/user hard cap and classify every finding as a
   claim/contract blocker, in-scope implementation defect, claim/authority
   mismatch, nonblocking hardening, incorrect finding, or unrelated failure.
3. Repair all accepted in-scope findings locally; comment on rejected or
   deferred findings and resolve their threads where appropriate.
4. Audit sibling invariants, run the mandatory local pre-push gate (`gofmt`/formatter, `go vet`/linter, focused validation for the whole batch), and update the PR body/evidence.
5. Push once, then start one latest-head CI/review cycle. A batch may contain
   multiple local commits. New external information may start the next batch,
   but do not push and wait one finding at a time. **Hold non-urgent follow-up pushes and base rebases while a requested `@codex review` is still pending** unless fixing a blocking compile or format failure; batch incoming review fixes and any needed base sync into one single push so neither CI runners nor review credits are burned twice.

Keep the PR draft until its issue-wide implementation packet is complete. If
the same material blocker category returns on the second repair head, stop
before creating a third and return one named root-cause or architecture
question to the coordinator. This escalation does not weaken the final
exact-head review gate.

Absent an explicit hard cap, six total requests or three finding-bearing heads
produce a `review_churn_warning`, not a stop. Resolved minor, rejected, or
nonblocking findings must not automatically force an architecture reset. Once
threads are dispositioned and a new head is mature, the exact-head retry budget
governs whether another review may be requested.

Repositories or users may opt into hard PR-lifetime caps with
`--max-total-requests` and `--max-finding-heads`; both defaults are disabled.
Only an exhausted explicit hard cap may produce `review_churn_blocked`. In that
case, disposition current threads, update the PR/tracker, and obtain the
authorization required by that explicit policy before using
`--allow-after-churn`.

Provider latency, quota failure, or request-only exhaustion is reviewer
unavailability, not evidence of an unstable architecture. Record it separately
and follow the effective repository fallback. A clean exact-head result remains
terminal even when advisory or explicit historical thresholds were exceeded.

## Mature PR Before AI Review

Align the review unit with the actual coupled implementation. One coherent PR may
fulfill several related issues; do not manufacture per-layer PRs or review cycles
when the shared code and production callers need joint integration. Keep every
issue's acceptance criteria and required final qualification intact.

Do not request Codex or other review-credit-consuming AI reviewers merely because a PR exists. Codex is the required final AI reviewer by default only when repository/workstream policy does not define a different proportional review or scientific acceptance gate; an internal review fallback is acceptable when hosted review cannot run. First make the PR mature enough that the requested review is likely to inspect the intended final shape:

- the issue-wide implementation packet is complete and coherent: production
  path/fallback, tests, required docs, and performance evidence;
- focused tests and required benchmarks have run, or the PR body states why a required benchmark is not yet applicable;
- touched executable inventories, allowlists, and generated manifests have been
  refreshed through their maintained mechanism and their focused guards checked
  before push; preserve the policy instead of relaxing it to admit new source;
- the PR body or status comment includes current scope, tests, benchmark evidence, known risks, and non-goals;
- internal deep review has found no known blocking correctness, performance, CI, or scope issues;
- latest-head CI is running or already green for the head that should be reviewed.

If a later meaningful push changes code, benchmarks, or review-relevant behavior, restore this maturity gate before re-requesting AI review. Do not churn AI review credits across half-formed intermediate heads, speculative stack propagation, or PRs with known local blockers.

## AI Review Loop

After meaningful pushes and the maturity gate above, obtain the required exact-candidate review before claiming mergeability; use the internal fallback when hosted review cannot run.

Default assumption for ordinary code PRs without a contrary local rule: request hosted Codex when available and require its latest-head result or a qualifying internal review fallback. For scientific/analytic work, apply repository proportionality and review-stop rules before this default.

Use the repo’s established commands when known. Common pattern:

```sh
gh pr comment <PR> --repo <OWNER>/<REPO> --body "@codex review"
```

Before every Codex trigger, run `scripts/codex_review_gate.py`. Do not trigger
when it reports `clean`, `findings`, or `should_request=false`. A clean result
is terminal for the unchanged head; a later duplicate trigger does not make it
pending again. A later Codex findings review or unresolved Codex thread does
supersede the earlier clean result.

Default to one initial request and at most two retries for the same head, with at least ten minutes between triggers, subject only to an explicit stricter repository-local cap. After that, record Codex as unavailable for that head instead of spamming the PR; do not convert provider exhaustion into `review-scope-reset`. A user may explicitly raise the exact-head cap, but may not bypass re-inventory, a repository-local stop rule, or the stop-on-clean rule without explicit authorization for that exception.

If the configured Codex bot uses a different repo-specific trigger, follow the repo convention. If it is unavailable, record that evidence and use the internal review fallback below when permitted.

For each AI review that produces comments, checks, review threads, or findings,
add every artifact to the next coherent repair batch above. Verify suggested
patches, narrow claims or explicitly defer nonblocking hardening instead of
silently expanding scope, and re-request at most once for the mature batch when
both local and PR-lifetime review budgets permit it.

### Internal Review Fallback

An internal read-only subagent review (`INTERNAL_SUBAGENT_REVIEW`) or a separate
same-agent mock subagent review (`LOCAL_MOCK_SUBAGENT_REVIEW`) is an acceptable
fallback when hosted review or delegation cannot run (and serves as the primary
internal review in Antigravity/AGY when repository policy does not require
hosted `@codex review`). In Antigravity, launch `INTERNAL_SUBAGENT_REVIEW` via a
fresh-context read-only subagent (`define_subagent` with `EnableWriteTools=false`,
`EnableSubagentTools=false`, and `Model="inherit"` or `"pro"`). Both modes must
inspect the actual exact candidate, record findings and their disposition, and
return `ACCEPT` or `REJECT`. Label the actual mode and model; a mock review is a
real reviewer pass performed by the current agent, not an independent agent run.

Follow [the fallback contract](references/internal-review-fallback.md) for
evidence, model routing, renewal, and explicit target-repository exceptions.
A qualifying fallback `ACCEPT` satisfies the default internal review gate
without a hosted `clean` result. Record that acceptance separately from hosted
unavailability and preserve all other required merge gates.

### Final AI Review Completion Gate

Before posting final mergeability evidence or merging, re-inventory each requested AI reviewer against the exact latest head SHA:

- When hosted Codex is required by the effective policy, run the bundled classifier to classify its actual state; do not infer state from `reviews` alone. When a qualifying internal fallback or repository-local proportional scientific gate replaces the hosted result, record that policy and exact acceptance evidence instead.
- Codex commonly emits a clean result as an issue comment from
  `chatgpt-codex-connector[bot]` containing both `Codex Review: Didn't find any
  major issues` and `Reviewed commit: <sha>`. That exact-head comment is a
  completed clean artifact even when no formal review object exists. Stop
  requesting reviews for that head immediately.
- Codex emits findings as formal `COMMENTED` reviews and inline review threads.
  Any unresolved Codex thread blocks. If several artifacts exist for one head,
  the latest substantive Codex artifact wins; trigger comments are requests,
  not review artifacts.
- Match the `Reviewed commit` prefix or formal review `commit_id` to the full
  current head. Never use a clean artifact from an older head.
- If Codex acknowledged or started a latest-head review but the classifier has
  no exact-head artifact, treat the hosted request as **pending** until the
  bounded retry policy completes or concrete quota/service evidence establishes
  unavailability. Record fallback acceptance separately from that hosted state.
- Do not merge while a still-required hosted Codex latest-head review is pending, even if `mergeable=MERGEABLE`, `mergeStateStatus=CLEAN`, local validation passes, or earlier threads are resolved. A qualifying internal fallback `ACCEPT` or repository-local proportional scientific acceptance satisfies the default internal gate; an explicit hosted-only requirement still applies.
- **CodeRabbit & other AI reviewers (conditional on quota, hard-blocking on active findings):**
  - Run `scripts/codex_review_gate.py --repo <OWNER>/<REPO> --pr <PR> --check` on the exact final head SHA — it now inspects exact-head `check_runs` (for `CodeRabbit`) AND **all** unresolved review threads (`unresolved_codex_threads`, `unresolved_coderabbit_threads`, `unresolved_other_threads`).
  - If `coderabbit_state == "pending"`, wait for CodeRabbit to complete or report `rate_limited` before merging.
  - If `coderabbit_state == "rate_limited"` (quota/OSS rate limit hit, e.g. check run `neutral` / `Review rate limited`) and `unresolved_coderabbit_threads` is empty, CodeRabbit does not block mergeability; record that state in the merge summary.
  - If `unresolved_coderabbit_threads` or `unresolved_other_threads` is non-empty (even when the `CodeRabbit` GitHub check run reports `conclusion == "success"`!), mergeability is **HARD BLOCKED** (`clean: false`, exit `2`). Audit every thread directly against the source code:
    - Fix every valid correctness, data-integrity, concurrency, spec, or coverage finding in one coherent repair commit, push, and **re-run the full exact-head convergence loop** (fresh CI + fresh exact-head Codex clean + fresh exact-head CodeRabbit `clean`/`rate_limited` + `0` unresolved threads).
    - For a verified false positive or explicitly out-of-scope nit, post a concise source-grounded reply in the thread explaining why and resolve the thread. Never silently ignore or leave unresolved threads when merging!
- A reaction alone is not a clean artifact. Require an explicit exact-head
  clean comment/review or qualifying fallback `ACCEPT`, plus zero unresolved
  threads across Codex, CodeRabbit, and all other reviewers.
- If a review completes after an already-merged PR and reports real findings, immediately open a follow-up hardening/fix PR covering every valid finding and resolve/link the threads.

## Review Thread Resolution

Prefer GitHub review-thread APIs or the UI-equivalent through `gh api graphql` when needed. At minimum, inventory unresolved threads and ensure each has a clear disposition.

GraphQL inventory shape:

```graphql
query($owner:String!, $repo:String!, $number:Int!) {
  repository(owner:$owner, name:$repo) {
    pullRequest(number:$number) {
      reviewThreads(first:100) {
        nodes {
          id
          isResolved
          path
          line
          comments(first:20) {
            nodes {
              author { login }
              body
              url
            }
          }
        }
      }
    }
  }
}
```

For unresolved AI threads:

- fix the code or document why no code change is appropriate;
- reply in the PR/thread with the disposition;
- resolve the thread if resolved by code or rationale.

Do not leave dangling AI review threads when claiming mergeable.

## PR Description / Comment Requirements

Ensure the PR body or a final status comment includes:

- what changed;
- linked issue/tracker;
- path identity and scope boundary;
- tests run with exact commands;
- benchmark table if relevant;
- explicit improvement/saturation gate status for optimization PRs: pass, fail/fix-needed, re-scoped instrumentation/safety-only, linked blocker, or explicit waiver;
- CI status for latest head;
- hosted Codex status and any internal review fallback mode, exact candidate, and disposition;
- known caveats or intentionally deferred work;
- merge intent/status: mergeable handoff, pending human approval, merged by authorized coordinator, or intentionally not merged with reason.

For stacked PRs, also include base PR/branch, dependency order, and whether downstream PRs need rebasing after changes.

## Stacked PR Workflow

For a stack, work bottom-up for merge conflicts and CI, but keep wall time efficient:

- inventory the whole stack first;
- stabilize the lowest blocking PR;
- propagate fixes/rebases upward when necessary, but batch propagation instead of restacking after every tiny commit;
- while CI/reviews run on one PR, make non-conflicting progress on the next;
- after each base PR changes, re-check downstream mergeability and tests;
- keep each PR reviewable by avoiding unrelated cleanup.

Chained PRs need churn control. Avoid quadratic pain from repeatedly merging every base change into every descendant:

- Identify the dependency chain: `main -> PR A -> PR B -> PR C`, including branch names and head SHAs.
- Classify each change as stack-wide, local to one PR, or review-only/docs-only.
- For stack-wide fixes, batch related fixes on the lowest applicable PR, then merge/rebase upward once for the batch.
- For local fixes, keep them on the owning PR and do not churn unrelated downstream branches unless needed for conflicts, tests, or review.
- Limit the number of branches restacked at once. Prefer a small active window, such as the current base PR plus the next one or two dependent PRs, unless the user asks for full-stack propagation.
- Do not repeatedly trigger CI for every intermediate head if another propagation batch is imminent. Push a coherent batch, then let latest-head CI run.
- After propagation, cancel stale non-head CI runs for branches whose head changed.
- Preserve reviewability: if a propagation would turn a PR into a huge diff, consider splitting or pausing to ask whether to create a new chained PR.
- Keep PR descriptions updated with current base branch/PR, whether upstream changes were merged in, and whether downstream PRs still need propagation.

Preferred batch workflow:

1. Fix and test the lowest real blocker.
2. Run focused local validation.
3. Push that PR head.
4. If the fix affects descendants, merge/rebase it into a bounded downstream batch.
5. Push downstream batch heads.
6. Cancel stale non-head CI runs.
7. Request/re-request AI reviews only after each PR has the mature, coherent latest head that reviewers should inspect.
8. Watch CI/reviews while doing non-conflicting work on the next bounded batch.

Merge only when the selected operating mode is `coordinator-merge`, repo policy permits it, and the user has authorized it. Otherwise, do not merge directly; hand off mergeable evidence to the coordinator or human reviewer.

## Post-Merge Cleanup

After an authorized merge and only when the ticket or PR is resolved, clean up
the completed local stream:

- verify no dependent work still uses the branch or worktree, no uncommitted or
  unpushed work needs preservation, and no recovery/provenance rule requires it;
- verify post-merge base-branch CI (`ci_merge_gate.py --repo <OWNER>/<REPO> --base-branch <BASE>`) for the resulting `<BASE>` `push` run: if post-merge CI exposes a regression missed by surgical PR CI, open and land a focused repair PR off `origin/<BASE>` immediately; if it exposes an unrelated flaky test, launch a parallel `origin/<BASE>` flake-repair workstream;
- remove the issue worktree with `git worktree remove <path>`, run `git worktree
  prune`, and delete the merged local branch;
- for a GitHub-backed repository, use `gh pr merge --delete-branch` during the
  merge or delete the remote topic branch afterward when repository policy
  permits it; never delete a default, protected, shared, or reused branch; and
- never remove the primary checkout, a dirty user-owned worktree, active
  descendant snapshots, or durable scientific artifacts. Record completed and
  deferred cleanup in the final report.

## Final Response

When reporting back, provide:

- PRs made mergeable;
- PRs still blocked and the exact blocker;
- latest-head CI status;
- AI review status;
- tests/benchmarks run;
- local branches/worktrees created and their cleanup status;
- any risks that remain.

Keep it evidence-backed and do not overclaim.
