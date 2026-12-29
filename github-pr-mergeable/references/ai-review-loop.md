# AI Review Loop & Thread Resolution

Detailed protocol for requesting, classifying, and closing AI code reviews on exact PR heads.

## Mature PR Before AI Review

Align the review unit with the actual coupled implementation. One coherent PR may fulfill several related issues; do not manufacture per-layer PRs or review cycles when shared code and production callers need joint integration.

Do not request Codex or other review-credit-consuming AI reviewers merely because a PR exists. First satisfy the maturity gate:
- the issue-wide implementation packet is complete and coherent (production path/fallback, tests, required docs, performance evidence);
- focused tests and required benchmarks have run (or the PR body states why a benchmark is not yet applicable);
- touched executable inventories, allowlists, and generated manifests have been refreshed through their maintained mechanism and their focused guards checked before push;
- the PR body or status comment includes current scope, tests, benchmark evidence, known risks, and non-goals;
- internal deep review found no known blocking correctness, performance, CI, or scope issues;
- latest-head CI is running or already green for the head to be reviewed.

## Triggering & Retry Caps

Common trigger:
```sh
gh pr comment <PR> --repo <OWNER>/<REPO> --body "@codex review"
```

- Before every Codex trigger, run `scripts/codex_review_gate.py`. Do not trigger when it reports `clean`, `findings`, or `should_request=false`. A clean result is terminal for the unchanged head; a later Codex findings review or unresolved Codex thread supersedes it.
- Default to 1 initial request and at most 2 retries for the same head, with at least 10 minutes between triggers (subject to any stricter repo-local cap). After that, record Codex as unavailable for that head and use the internal fallback ([internal-review-fallback.md](internal-review-fallback.md)) when permitted.
- Batch all findings into one coherent repair commit before re-requesting review.
- **Pre-push 60-second adversarial check & minimal-boundary scope containment:**
  - Before pushing a non-trivial candidate or repair batch (concurrency/locks/atomics, cache eviction/accounting, wire/on-disk formats, state machines, or `>50` non-test LOC), commit locally and run a ~60s fresh-context read-only `INTERNAL_SUBAGENT_REVIEW` on the committed candidate (`git diff <base>..<candidate_sha>`) when in a subagent-capable coordinator session, or run the 5-point cold-diff `LOCAL_MOCK_SUBAGENT_REVIEW` checklist on `git diff <base>..HEAD` inside depth-1 workers / no-subagent harnesses (or hand the local commit back to the coordinator's read-only reviewer on high-churn PRs): (a) `0`/`-1`/`MaxInt64`/`nil`/skewed-shard boundaries, (b) per-lock/foreground bounds + `Close()`/`WaitGroup` lifecycle races, (c) reservation vs resident/committed accounting invariants, (d) cross-file caller/doc/3-way-skill-parity blast radius, and (e) PR CI `-run` regex coverage for new or modified `Test*` functions.
  - Contain scope & stop pendulum churn on review follow-ups:
    1. Prefer minimal fail-closed boundaries (rejecting unused option combinations on untouched subsystems, isolating capacity lanes, or moving non-essential secondary scope to a linked follow-up issue) rather than rewriting untouched pre-existing subsystems across multiple hosted rounds.
    2. **Dual-invariant check:** verify **both** termination/safety under adversarial zero-progress churn and full-scale liveness/completeness without arbitrary magic-number chunk cutoffs in the same commit.
    3. **Coordinator hold-before-push & 3-head simplification checkpoint:** once `finding_head_count >= 2` (across all configured AI reviewers: Codex, `treedb-autoreview`, and CodeRabbit) or a repair exceeds `30` non-test LOC of concurrency/state-machine/subprocess logic, hold `git push` until a fresh-context read-only `INTERNAL_SUBAGENT_REVIEW` finds `0` defects locally (or an exact-candidate `LOCAL_MOCK_SUBAGENT_REVIEW` when delegation is unavailable in a no-subagent harness and target-repository policy does not explicitly require an independent reviewer); at `finding_head_count >= 3` (or `>3×` ticket LOC growth), stop accreting patch flags/counters and simplify the full `<base>..HEAD` state machine as a closed system (or split secondary subsystem scope).

## Internal Review Fallback

An internal read-only subagent review (`INTERNAL_SUBAGENT_REVIEW`) or a separate same-agent mock subagent review (`LOCAL_MOCK_SUBAGENT_REVIEW`) is an acceptable fallback when hosted review cannot run (and serves as the primary internal review in Antigravity/AGY when repo policy does not require hosted `@codex review`). In Antigravity, launch `INTERNAL_SUBAGENT_REVIEW` via a fresh-context read-only subagent (`define_subagent` with `EnableWriteTools=false`, `EnableSubagentTools=false`, `Model="inherit"` or `"pro"`). Follow [internal-review-fallback.md](internal-review-fallback.md).

## Final AI Review Completion Gate

Before posting final mergeability evidence or merging, run `scripts/codex_review_gate.py --repo <OWNER>/<REPO> --pr <PR> --check` on the exact final head SHA:

- **Codex:** Clean results commonly arrive as an issue comment from `chatgpt-codex-connector[bot]` containing both `Codex Review: Didn't find any major issues` and `Reviewed commit: <sha>`. Match `Reviewed commit` / formal review `commit_id` to the exact current head. Never use a clean artifact from an older head. Do not merge while a required hosted Codex review is pending unless a qualifying fallback `ACCEPT` or repo-local proportional gate applies.
- **CodeRabbit & other AI reviewers:**
  - If `coderabbit_state == "pending"`, wait for completion or `rate_limited`.
  - If `coderabbit_state == "rate_limited"` and `unresolved_coderabbit_threads` is empty, record that state; it does not block mergeability.
  - If `unresolved_coderabbit_threads` or `unresolved_other_threads` is non-empty (even when the check run reports `success`), mergeability is **HARD BLOCKED** (`clean: false`, exit `2`). Fix valid findings in one coherent repair batch and re-run exact-head CI + review gates, or post a source-grounded reply for verified false positives / out-of-scope nits and resolve the thread.
- A reaction alone is not a clean artifact. Require an explicit exact-head clean artifact (or qualifying fallback `ACCEPT`) plus zero unresolved threads across all reviewers.
- If a review completes after an already-merged PR and reports valid findings, immediately open a follow-up fix PR and link/resolve the threads.

## Review Thread Resolution

Inventory unresolved threads via `gh api graphql`:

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

For every unresolved thread: fix the code or document why no change is appropriate, reply in the thread with the disposition, and resolve the thread. Never leave dangling AI review threads when claiming mergeable.
