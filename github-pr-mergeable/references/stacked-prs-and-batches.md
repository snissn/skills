# Coherent Repair Batches & Stacked PR Workflow

Detailed churn-control and stack-propagation rules for multi-commit and chained PRs.

## Base Advancement Without PR Replacement

Keep the same PR while its base advances. Sync once before final review and again only for an actual conflict, predecessor-contract change, or failing merge-candidate test; do not continuously chase the default branch. Prefer a repository merge queue or server-generated merge candidate when available. Replace the PR only when its branch is genuinely irreparable under repository policy. Any changed candidate head still requires fresh exact-head evidence.

## Coherent Repair Batches And Cross-Head Churn

Review history applies across the PR lifetime, but is advisory by default. Before every push or new review request, run one coherent repair batch:

1. Inventory all current local findings, latest-head check failures, review comments, unresolved threads, total PR-lifetime review requests, and distinct finding-bearing heads. Wait for requested reviewers to finish (or the bounded collection window to expire) unless fixing an urgent blocker.
2. Apply any explicit repo/user hard cap and classify every finding (claim/contract blocker, in-scope implementation defect, claim/authority mismatch, nonblocking hardening, incorrect finding, or unrelated failure).
3. Repair all accepted in-scope findings locally; comment on rejected/deferred findings and resolve their threads.
4. Audit sibling invariants, run the mandatory local pre-push gate (`gofmt`/formatter, `go vet`/linter, focused validation), and update the PR body/evidence.
5. Push once, then start one latest-head CI/review cycle. **Hold non-urgent follow-up pushes and base rebases while a requested `@codex review` is still pending** unless fixing a blocking compile/format failure; batch incoming review fixes and base sync into one push.

- Keep the PR Draft until its issue-wide implementation packet is complete. If the same material blocker category returns on the 2nd repair head—or `finding_head_count` reaches `3` across any AI reviewer (Codex, `treedb-autoreview`, CodeRabbit), or the PR diff grows `>3×` beyond the ticket's intended boundary—stop before pushing another incremental counter/flag patch: hold `git push`, audit the entire `<base>..HEAD` diff as a closed state machine (verifying both termination under churn and full-scale completeness without magic-number cutoffs), and simplify to a snapshot-bounded/stateless design or split neighboring subsystem rewrites into a separate ticket.
- Absent an explicit hard cap, 6 total requests or 3 finding-bearing heads (across Codex, CodeRabbit, and any repo reviewer such as `treedb-autoreview`) emit a `review_churn_warning` triggering mandatory pre-push adversarial review (`INTERNAL_SUBAGENT_REVIEW`, or an exact-candidate `LOCAL_MOCK_SUBAGENT_REVIEW` when delegation is unavailable and target-repository policy does not require an independent reviewer) before any external push. Explicit hard caps (`--max-total-requests`, `--max-finding-heads`) produce `review_churn_blocked` when exhausted and require explicit authorization for `--allow-after-churn`.
- Provider latency, quota failure, or request-only exhaustion is reviewer unavailability, not architectural instability.

## Stacked PR Workflow (Parallel Async Warm-Stacked Readiness)

Maximize wall-time efficiency by driving small, incremental, parallel stacked PRs to review-ready state **while their predecessor PR is still open**, instead of waiting serially for the predecessor to merge:

1. **Prefer small, parallel progress PRs over monoliths:** split independent blocker groups into separate PRs with disjoint file/symbol surfaces rather than one huge PR that is hard to review or merge.
2. **Base directly on the open predecessor branch (`--base <predecessor_branch>`):** this keeps each stacked PR's GitHub diff clean, surgical, and immediately reviewable without carrying the predecessor's commits.
3. **Warm-stack in parallel (async CI + AI review before predecessor merges):** while the predecessor PR is still open, drive every independent stacked PR concurrently through local pre-push gates, hosted CI (`watch_ci.py` in parallel background tasks), and AI review (`CodeRabbit` + `@codex review`). Hold merge (`warm-stacked` / `stacked-ready`) until the predecessor PR merges into `main`.
4. **Propagate stack-wide fixes bottom-up:** classify each fix as stack-wide, local to one PR, or review/docs-only; batch stack-wide fixes on the lowest applicable PR and propagate upward in a bounded window rather than after every tiny commit. Cancel stale non-head CI runs after propagation.
5. **Fast-path land once the predecessor merges:** as soon as the predecessor merges to `main`, retarget each stacked PR (`gh pr edit <PR> --base main`), rebase/sync onto `origin/main` in one clean push, re-verify exact-head CI (`ci_merge_gate.py --check`) and AI review (`codex_review_gate.py --check`), and merge immediately in topological order.

Merge only when operating mode is `coordinator-merge`, repo policy permits it, and the user authorized it.
