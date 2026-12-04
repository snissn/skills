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

- Keep the PR Draft until its issue-wide implementation packet is complete. If the same material blocker category returns on the 2nd repair head, stop before creating a 3rd and escalate one named root-cause/architecture question to the coordinator.
- Absent an explicit hard cap, 6 total requests or 3 finding-bearing heads emit a `review_churn_warning` (advisory, not a stop). Explicit hard caps (`--max-total-requests`, `--max-finding-heads`) produce `review_churn_blocked` when exhausted and require explicit authorization for `--allow-after-churn`.
- Provider latency, quota failure, or request-only exhaustion is reviewer unavailability, not architectural instability.

## Stacked PR Workflow

Work bottom-up for merge conflicts and CI, while keeping wall time efficient:

1. Identify the dependency chain (`main -> PR A -> PR B -> PR C`), branch names, and head SHAs.
2. Classify each fix as stack-wide, local to one PR, or review/docs-only.
3. Batch stack-wide fixes on the lowest applicable PR, run focused local validation, and push once.
4. Propagate fixes upward in a bounded active window (current base PR + next 1–2 dependents), not after every tiny commit.
5. Cancel stale non-head CI runs after propagation.
6. Request/re-request AI reviews only after each PR has its mature, coherent latest head.
7. Watch CI/reviews asynchronously via `scripts/watch_ci.py` while making non-conflicting progress on the next bounded batch.

Merge only when operating mode is `coordinator-merge`, repo policy permits it, and the user authorized it.
