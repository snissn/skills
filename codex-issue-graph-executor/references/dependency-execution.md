# Dependency Execution Model

Represent issues and PRs as a DAG:

```text
node = GitHub issue, ticket, or PR
edge A -> B = B requires A's accepted output or merged PR, as recorded
```

Record `accepted-output` for a decision, verified issue revision, or artifact;
record `merge` for a PR dependency. Acceptance of a report does not waive a required
product/harness merge. Decision gates select eligible branches before their actual
implementation starts; unresolved decisions allow only reusable preparation.

PR edges gate final mergeability, not provisional construction. Once decision gates
and eligibility are satisfied, start B provisionally from A's recorded
`dependency-ready` snapshot within the budget; do not wait for A's PR CI/review/merge
or ask for work-ahead opt-in. Repository restrictions and scientific authority still
apply, including scientific predecessor merges and separate owner assignment.

## Edge Sources

Use dependency signals in this order:

1. Explicit user-provided dependencies.
2. Issue body or tracker language: `depends on`, `blocked by`, `after`,
   `requires`, `foundation for`, `follow-up to`.
3. PR stack notes, linked predecessor PRs, or base branch relationships.
4. Parent tracker milestone ordering when it expresses a real dependency.
5. User-provided list order only as a weak hint.
6. Conflict/contract risk that would cause churn if parallelized: storage
   formats, public APIs, benchmark harnesses, hot-loop helpers, or migrations.

Ask for clarification only when a weak hint would block obvious safe parallelism
or inferred edges conflict. Prefer a temporary design/foundation edge over
parallel managers inventing incompatible contracts.

## Parallel Construction And Delivery Boundaries

When revising parallel execution, inspect sibling storage families, public
operations and follow-ups for independent ownership and usable frozen contracts.
Record construction prerequisites separately from merge, retirement and final
qualification gates. A shared parent or sequential ticket list does not itself
require sequential construction. Preserve actual shared-contract dependencies.

Apply the same analysis within one issue: causal review, reproduction narrowing,
test design, and independent client/harness preparation may be separate ready
slices. Record their prerequisites, source snapshot, file/worktree ownership and
one integration/acceptance owner in existing graph state. Unknown causal decisions
block dependent production fixes, not independent preparation. Repair merges gate
the declared final evidence, not every downstream source task. A completed slice
does not complete the issue or waive its combined acceptance obligations.

Separate source concurrency from execution resources: independent source work
can proceed while bounded correctness jobs run; performance measurements need
their declared isolation. Apply the user's concurrency direction and the runtime
budget rather than creating extra workers just to occupy available slots.

Freeze an independently useful delivery batch once its public behavior is ready
for qualification. Construct further capabilities as provisional successors;
do not keep expanding that batch while its checks run. Integrate a successor
into the current batch only for a concrete dependency or corrective need that
outweighs restarting qualification. One integrator owns each shared candidate.

An early public refusal leaves later operations in that fixture unexercised.
Before implementing their adapters, trace the actual producer's API and byte
grammar through the existing consumer, including numeric constants and envelope
variants. Matching format names or magic bytes do not prove compatibility.
Use the real maintained producer in the first useful public roundtrip; avoid
building a second codec or completing resource machinery around an assumed one.

## Node States

| State | Meaning | May Unblock Descendants | May Merge |
| --- | --- | --- | --- |
| `pending` | Not started. | No | No |
| `running` | Worker or coordinator is producing or finalizing the assigned deliverable. | Provisionally once a recorded contract is `dependency-ready` and decision gates/eligibility pass | No |
| `dependency-ready` | Contract stable; provisional descendants start by default. | Yes, provisionally within the execution budget and repository restrictions | No |
| `fix-needed` | Review, CI, tests, or performance evidence found blockers. | Provisionally if the recorded descendant contract remains usable | No |
| `review-scope-reset` | An explicit hard review cap or coordinator-confirmed recurring material contract/architecture failure requires owner scope disposition. Advisory counts and provider exhaustion do not enter this state. | No | No |
| `mergeable-candidate` | Worker believes PR is ready, graph gates still apply. | Yes, provisionally after decision gates/eligibility pass | Only after predecessor PRs merge, non-PR outputs are accepted, and final revalidation passes |
| `merged` | Merge verified. | Eligible; scientific successor needs its own assignment | Completed |
| `completed` | Non-PR deliverable verified and accepted by its owner; link/version/evidence recorded. | Only selected eligible successors; does not satisfy a merge edge | Not applicable |
| `blocked` | Waiting for a decision, conflict, or external state. Pending CI/review alone is ordinary finalization. | Provisionally if the blocker leaves the recorded descendant contract usable | No |

On `review-scope-reset`, do not request another AI review or start actual descendants of the affected node; independent nodes continue. Record the explicit hard policy or material-failure rationale, lifetime counts, thread dispositions, owner, and required decision. Exit after the artifact is accepted, narrowed, split, deferred, rejected, or explicitly authorized to resume. `review_churn_warning` is telemetry and does not change node state.

A failed benchmark or performance gate normally moves a candidate to
`fix-needed`; it does not make the issue `blocked`, completed, or intentionally
deferred. Those terminal dispositions require evidence that the issue premise
is false, the accepted objective is infeasible within its contract, a linked
successor owns the remaining work, or an external dependency prevents the next
causal test.

A rejected hypothesis can complete an investigation whose accepted packet owns
that inquiry and next decision; the unsuccessful implementation remains unaccepted.
Do not set `completed` merely because a ticket was edited: verify its intended
revision, evidence, remaining owners, and parent gates. Record conditional branches
not selected by the accepted finding as inactive, without inventing a merge or
passing their implementation gate.

## Failed Candidate Intervention

When a coherent performance candidate fails a hard gate:

1. Revert or quarantine the failed product change when appropriate, but retain
   its exact base/head, raw artifacts, commands, and correctness results.
2. Separate the hard rejection reason from noise. Unchanged physical work,
   wrong-route counters, debt, or a contract failure is stronger evidence than
   a small single-run throughput delta.
3. Trace the actual measured workload end to end. Identify the caller-facing
   entrypoint, service or gateway admission, active coalescer, backend batch,
   physical sync, root publication, acknowledgement, and final drain. Verify
   activation with counters or one bounded event trace; do not infer it from a
   similarly named lower layer.
4. Recheck the issue premise against current main. Distinguish logical frames,
   physical syncs, publications, and deferred debt. If current code already
   satisfies part of the ticket, narrow or disposition that part before coding.
5. Prefer an existing knob, queue, coordinator, batch API, or test seam for one
   predeclared causal matrix. Freeze values, repetitions, promotion gates, and
   stop conditions before running it. Do not tune one yield, delay, or threshold
   per CI cycle.
6. If that probe identifies a viable mechanism, produce one completion packet:
   public-entry regression or justified exception, implementation, focused changed-seam checks,
   and a bounded public-path comparison with benchmark provenance. Apply SKILL.md's
   performance-first sequencing: establish a stable, viable candidate before
   exhaustive qualification, then complete the required correctness/recovery
   coverage and full performance matrix. Open a PR only after the local hard gates
   pass unless repository policy requires an earlier draft.
7. If the probe helps but the simplest mechanism violates another gate, try at
   most one evidence-motivated follow-on mechanism by default. If both fail,
   stop micro-tuning and make an explicit architecture, scope, or measured-no-go
   disposition. Further candidates require materially new evidence.

Record in durable graph state: retired mechanism, hard failure evidence, active
stack boundary, issue-premise changes, adviser input used or rejected, the next
experiment and stop conditions, and which independent node proceeds meanwhile.
Keep independent graph work moving while this diagnosis or a mature PR
finalizer runs.

## Graph Reassessment

Reassess when evidence undermines the plan, not only when a candidate fails:

- Local improvements do not advance the representative parent outcome.
- Setup, publication, durability, or cleanup costs defeat the intended mechanism.
- A bottleneck, prerequisite, path-selection, or correctness assumption is false.
- A new safety finding changes the necessary work or ordering.
- An audit reveals that consolidating or removing existing structure materially
  simplifies the remaining implementation, changing planned scope or ownership.
- Helper, admission, cleanup, or test-analysis machinery keeps growing while the
  first real caller remains unwired; a checker repair itself becomes a subsystem.
- Multiple local repair batches revisit the same invariant or repeatedly change
  a supposedly stable predecessor contract, even when each batch adds green tests.
- Profiles and uninstrumented results disagree, or repeated measurements do not
  discriminate the proposed mechanism. More repetitions alone are not a plan.
- The user reports churn, or SKILL.md's outcome-checkpoint backstop is reached.

For abstract or materially uncertain work, also honor the tracker's named
reassessment boundaries even when tests and child exit gates pass. Keep direct,
well-understood work event-driven. The coordinator owns strategic reassessment;
workers surface consequential evidence without running a separate graph review
for every child.

When retiring a representation, distinguish its predicates from shared work
inside the guarded branches and shared helpers in deleted files. A newly unused
local or missing symbol can reveal deleted active validation, publication or
cleanup. If repeated compile or review findings show that mistake, inspect the
affected mixed branches, retained callers and helper extractions together before
another repair run; restore surviving behavior rather than merely deleting locals
or calls.
When compiler diagnostics are capped and successive runs only expose the next
missing symbol, collect one uncapped diagnostic inventory before the next batch.
Keep this inspection in the existing retirement packet and review.

When counters constrain a proposed algorithm, establish whether their contract
promises a complete census or only inspected work before treating old fixtures as
product requirements. Preserve actual correctness and error-boundary obligations;
qualify the selected algorithm through the public path and measured cost.

At a checkpoint, use existing evidence to answer five questions in the parent
state, normally in a few bullets:

1. What public behavior, useful progress, cost, or decision has advanced since the
   last checkpoint? What remains unproven despite local green checks?
2. Which assumption now explains the recurring work: algorithmic complexity,
   representation, integration boundary, ownership/lifetime, or measurement?
3. Is another patch the simplest credible route? Compare reuse/consolidation and
   at least one structurally different approach when the evidence warrants it.
   Consider public cost, implementation/review burden, and full lifecycle behavior;
   avoid choosing solely by diff size or sunk effort.
4. What single bounded experiment or end-to-end slice distinguishes the choices?
   Name its real entrypoint, activation evidence, expected result, failure action,
   and the point at which further helper construction stops. A new algorithm may
   use an isolated reversible prototype; its success does not waive product gates.
5. What changes now: continue with evidence, simplify, replace the mechanism,
   split a coherent deliverable, or defer an unselected branch? Update affected
   issue bodies/edges and worker assignments before resuming affected work.

Do not append a ritual "continue" to each status update. A repeated unresolved
trigger needs a changed hypothesis, discriminating evidence, or a concrete graph
revision. If the mechanism is sound, record why and finish its next public proof.
Keep one authoritative owner per obligation; preserve useful source and rejected
evidence rather than restarting from scratch or creating duplicate graph nodes.

Reuse available code, profiles, counters, tests, and review evidence. Investigate
only a bounded question that could change the next decision. Reassessment does
not itself require a new benchmark, reviewer, push, or wholesale replacement.
Keep a sound plan; revise only the affected remainder when it is inadequate.
Prioritize required structural/integration work over further local polishing.

For exploratory outcomes, reassessment selects the next inquiry or implementation
from evidence, including successful child results. Capture the decision and necessary
issue revisions as legitimate outputs under SKILL.md's deliverable contract. Only
detail the next useful frontier; preserve the parent outcome and leave speculative
mechanisms conditional. Experiment completion or a time-box limit cannot close an
unmet optimization goal.

Use `gh-issue-planner` to reorder, narrow, supersede, create/adopt necessary nodes,
or replace the remaining graph within existing authorization. Record the finding
and evidence, why the old plan is inadequate, changed nodes/edges, and preserved
gates in the parent. Preserve useful work and provenance; map remaining
obligations to live owners before retiring nodes. A linked follow-up cannot stand
in for an unmet parent acceptance gate.

Steer or stop affected provisional descendants when their assumed contracts
change; independent lanes continue. Preserve one writer per surface and the
default provisional start once a revised contract is usable. New/replacement
nodes retain the same ownership, review, final-base, CI, and evidence gates.
Replanning cannot reset an exhausted explicit hard review cap or bypass
`review-scope-reset` owner disposition. New goals/repos, weaker acceptance,
accepted-gap changes outside their triggers, and scientific authority still need
the applicable user/owner decision; scientific successors require their own
assignment and merged predecessor authority.

## Sync Windows

Do not continuously rebase downstream branches. Sync at:

1. Initial predecessor `dependency-ready` snapshot.
2. Predecessor contract change.
3. Predecessor merged.
4. Pre-final-review.
5. Conflict/test trigger.

Each sync should record:

```text
Predecessor #A changed since snapshot:
- old head: <sha>
- new head/merge: <sha>
- contract changes: ...
- files likely affected downstream: ...
- required downstream actions: rebase/rerun/update docs/etc.
```

## Parallelism Rules

- Keep agent depth at one. The coordinator owns all fan-out and follow-up
  routing.
- Apply SKILL.md's budget: one useful worker, at most two independent
  assignments normally. Do not create a worker solely to poll.
- Parallelize implementation only when workers have isolated worktrees and
  disjoint ownership boundaries and their slices' required contract decisions
  are settled. Unresolved decisions leave independent preparation eligible.
- Serialize conflicting decisions and edits to a public API, storage format,
  migration, benchmark interpretation, hot-loop helper, or overlapping files.
  Sharing a stable API or issue does not itself serialize independent tests,
  consumers, diagnosis, or preparation; keep one shared contract owner.
- Set the active worker count to the minimum of the runtime limit, the number of
  safely independent tasks, the skill budget, and the machine/repository resource limit. Preserve
  coordinator capacity.
- Stop or steer a worker when its base SHA, ownership boundary, or predecessor
  contract changes in a way that affects its assignment. Unrelated mainline
  changes alone do not invalidate a scientific lane.

## Finalization Ownership

The integration owner owns the full node packet until an accepted non-PR output,
a mature `dependency-ready` PR, or a real blocker. Slice workers hand their scoped
outputs to that owner; their acceptance does not complete the node. The PR
readiness loop below applies to PR-bearing packets. Finalize locally unless a delegated
direct-child finalizer enables concrete useful parallel work. The active owner
handles complete finding inventory, coherent repair batches, latest-head
CI/review and thread resolution; merge authority remains explicit. While
delegation is useful, the coordinator checks no more often than every 15 minutes
unless completion, a blocker or an ownership transfer occurs.

When no useful parallel work remains, apply SKILL.md's **Critical-Path
Finalization and Monitoring**: obtain a compact checkpoint, stop/release the delegated
owner, establish any in-flight command outcome, then reclaim local finalization
without repeating completed reviews/tests. Never keep two active readiness or
writer owners. If only external CI/review remains, continue monitoring with one
native watch/event mechanism or bounded polling/waits. Persist owner/head, gate
and next action, but do not end the turn just because the gate is still pending.
The delegated-owner polling cadence does not apply to external CI after transfer.
Keep output compact, reuse completed evidence, and proceed immediately when
the gate resolves; do not restart reviews/tests or duplicate monitors. Completion,
explicit pause, a genuine authority/input blocker or harness limit can end the
turn. All predecessor and evidence gates still apply.

If the same material blocker category survives two repair heads, stop before a
third and route one named question through the active executor's bounded
high-capability adviser (for example, `gpt-6.2-sol` at `high` in Codex or a
read-only `graph-reviewer` at `Model="inherit"`/`"pro"` in Antigravity).
Keep the same PR across base advancement; sync once pre-finalization or on a real
conflict/predecessor trigger. Replace it only when repo policy permits and either
its branch is genuinely irreparable or a recorded coordinator **Graph Reassessment**
supersedes its obsolete completion packet.


At each repair head, inventory every current review thread and failed gate
before editing. Batch compatible fixes, update tests and PR evidence together,
run proportional local checks, and push one coherent repair head. A serial
comment-by-comment push-and-wait loop is justified only when an earlier finding
changes the contract or makes the remaining fixes unknowable.

Predecessor finalization starts provisional successor work by default. Start
the successor against the exact recorded predecessor snapshot while the
finalizer owns CI/review; no user opt-in or predecessor merge is needed.
Observe ownership, concurrency, and repository restrictions. Label it
provisional, do not claim mergeability, and inventory which outputs are:

- reusable after a tree/contract-equivalent merge;
- required to be resynced or rerun on the final base; or
- invalid until an actual merge identity exists (for example VCS-stamped
  binaries, candidate-bound provenance, and official retained-evidence runs).

For retained-evidence successors, work ahead on constructor review, immutable
input staging, environment/toolchain setup, hostile/preflight validation, and
an explicitly nonqualifying rehearsal when it materially reduces risk. Never
relabel a rehearsal as qualification evidence; refreeze and rerun every
merge-identity-bound stage after the predecessor merge.

## Retained Evidence Gate

For retained performance evidence, order product, reviewed/landed harness or schema, then artifact-only evidence nodes where dependency policy permits. Complete focused provenance, concurrency/isolation, fail-closed validation, and wording review before freezing exact runtime and harness subtree/blob identities and starting expensive collection. Prefer a dedicated high-capacity runner, persistent build cache, and durable artifact storage; otherwise record typed `INFRASTRUCTURE_UNAVAILABLE` and the real fallback.

Classify proven unrelated CI flakes separately and rerun only affected gates while preserving current-head merge gates. Artifact-only descendants remain valid only under exact runtime/harness subtree and implementation-blob identity; product or harness drift invalidates affected evidence.

## Merge Gate

Apply SKILL.md's post-push evidence discretion: assess the actual change and
reuse applicable evidence with its original SHA and rationale when policy
permits. A new SHA alone does not mandate another review or full validation run.

A node can be declared mergeable only when:

- no unaccepted material performance regression remains;
- predecessor PRs are merged, required non-PR outputs are accepted, and conditional
  eligibility is satisfied;
- the branch is updated onto the intended final base;
- required test/benchmark evidence covers the final candidate, with justified
  reuse or affected/policy-required reruns;
- PR body and comments no longer rely on speculative predecessor facts;
- latest-head CI and review state are acceptable, proven by running `github-pr-mergeable/scripts/ci_merge_gate.py --repo <OWNER>/<REPO> --pr <PR> --head <FULL_HEAD_SHA> --base-branch <BASE> --check` (exit `0`; zero pending/failed/cancelled checks; never use `--admin`/`--auto` to bypass failing or still-running checks, and never waive a red check by calling it a flake);
- if `ci_merge_gate.py` reports `base_ci_state == "failing"` on `<BASE>` push or scheduled sweep runs (at pre-merge, post-merge, or sync windows), immediately inspect `failed_jobs` via `log_cmd`: repair graph-caused regressions causally on `origin/<BASE>` before stacking more merges, or dispatch a parallel `origin/<BASE>` flake-repair workstream for unrelated flakes;
- when Codex is required and no policy-permitted replacement applies, the shared `github-pr-mergeable/scripts/codex_review_gate.py --check` classifier reports clean for the exact head; a clean Codex issue comment is sufficient, while any later unresolved Codex thread blocks;
- for hosted quota/service unavailability, apply SKILL.md's
  `CODEX_REVIEW_UNAVAILABLE_QUOTA` and the documented internal subagent or
  mock subagent fallback bound to the exact candidate with `ACCEPT`;
  never count an unavailable review as clean;
- when repository-local proportional scientific policy replaces Codex, the bounded review disposition and exact acceptance evidence required by that policy are recorded, and all existing threads are fixed or explicitly rejected;
- AI reviews, if used, were requested only after the PR was mature;
- coordinator final review passes.

Independent nodes may merge in any order after their own gates pass.

## Manifest Fields

Use only fields needed for resumable evidence; this example is not a required
checked-in schema, scheduler, roster, or scientific activation mechanism.
Record owner assignment for scientific nodes; never synthesize authority from
tracker status or predecessor completion. Use working notes or a temp manifest:

```yaml
repo: owner/name
base_ref: origin/main
mode: execute-and-merge
merge_authorized: true
merge_scope: selected graph only
max_parallel_agents: N
max_agent_depth: 1
coordinator:
  agent_role: graph-coordinator
  requested_model: gpt-6.2-sol # or current session model in Antigravity (e.g., Gemini 4 Neon (XHigh))
  requested_effort: inherited
  actual_model: ...
  actual_effort: ...
  routing_fallback: ...
durable_state:
  kind: parent-issue-comment|local-manifest
  location: ...
storage:
  host: ...
  work_root: ...
  git_common_dir: ...
  shared_go_caches: {GOCACHE: ..., GOMODCACHE: ..., prune_policy: "gocache_prune.py --max-gb 10 --target-gb 6 --min-age-seconds 7200"} # persistent host-level shared paths for all worktrees
  disposable_go_build_caches: [] # omit unless an isolated cold-cache exception exists
nodes:
  id:
    kind: issue|pr
    deliverable:
      kind: pr|issue-update|decision|artifact
      target: ...
      acceptance: ...
      acceptance_owner: ...
      accepted_output: ... # link/version/evidence once verified; omit until accepted
    title: ...
    url: ...
    predecessors: []
    dependency_gates: {} # predecessor -> merge|accepted-output when ambiguous
    eligible_when: ... # omit for unconditional nodes
    successors: []
    layer: 0
    state: pending
    agent: ...
    agent_role: inventory|implementation|high-risk-specialist|finalization|independent-review
    requested_model: gpt-6.2-sol|inherit|pro|flash
    requested_effort: low|medium|high|xhigh|max|n/a
    actual_model: ...
    actual_effort: ...
    routing_rationale: ...
    routing_fallback: ...
    worktree: ...
    checkout_method: linked-worktree
    tmpdir: ...
    gotmpdir: ...
    output_dir: ...
    cache_exception: null # omit unless needed; record reason, paths and disposal owner
    branch: ...
    pr: ...
    head_sha: ...
    tests: ...
    benchmarks: ...
    blockers: ...
    review_policy: ...
    review_budget: {max_total_requests: ..., max_finding_heads: ...}
    review_stop_reason: ...
    review_resume_authorized_by: ...
    contract_surface: ...
    conflict_surface: ...
    execution_mode: parallel|speculative|conflict-serialized|design-gate
    contract_owner: ...
sync_log: []
merge_log: []
```

When this skill is invoked, `merge_authorized` defaults to `true` for the
selected graph. Record a narrower scope only when the user explicitly requests
plan-only or no-merge execution.

Routing defaults follow the active executor: `gpt-6.2-sol` for every delegated
role under `codex-issue-graph-executor`, or the role's `Model` tier (`inherit`/
`pro`/`flash`) under `agy-issue-graph-executor`. Record retained coordinator,
explicit user, or required reviewer-identity exceptions with their actual model
and rationale; never relabel another model or an external hosted review as Sol
or as a pinned subagent. If actual routing is not observable, record it as
unknown.
