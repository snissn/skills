---
name: gh-issue-planner
description: Inspect, plan, draft, create, update, reorganize, or review durable GitHub issues. Use for either a focused standalone engineering ticket or a multi-PR tracker and dependency graph, including deciding which shape fits and how existing issues should be reused or dispositioned.
---

# GitHub Issue Planner

Use this skill to choose and produce the smallest durable GitHub issue structure that fits the work: one focused issue or a multi-PR tracker graph.

## Operating Modes And Write Boundary

Match the user's requested mode and do not advance beyond it automatically:

- **Inspect/review:** read live issue state, classify the issue shape, and report findings; do not draft or write.
- **Structure sketch:** propose a standalone scope or tracker graph; do not write to GitHub.
- **Local draft:** prepare issue bodies or graph artifacts for review; do not write to GitHub.
- **Apply:** create or edit GitHub issues when directly authorized by the user or
  necessary to maintain a graph within an explicitly authorized execution scope.
  Reuse that authorization when an executor calls this skill; do not request
  permission for each issue edit. A read-only or planning-only request still
  prohibits GitHub writes.

These modes govern issue work. A request to revise this skill authorizes local
skill edits, not GitHub issue mutations or execution of a graph.

For graph work, preserve the distinction between a clean execution graph and historical/evidence issues. A request to plan, synthesize, sketch, or review is not authorization to create or edit issues.

## Issue Shape Preflight

Before loading the tracker template or designing an issue graph, classify the requested work (and when `treedb` MCP is connected, run the **Peer Overlap Handshake**: call `agent_activity(limit=20)` to inspect active peers' `Goal | Repos | Owned Paths | Non-Overlap` descriptions, message any potentially overlapping peer via `agent_message` to confirm non-duplication and gather quick plan feedback, and record non-overlap boundaries in the drafted tracker/issue):

- **Standalone issue:** one repository, one coherent outcome, normally one PR, and no independently owned dependency or evidence gates.
- **Tracker:** multiple independently mergeable PRs, cross-repository sequencing, existing-issue reorganization, or multiple authoritative completion gates.

For an independently shippable change, identify the focused test that lets the
executor open a PR and start CI. Put broader qualification in the merge criteria
so it can run concurrently. Give independently valuable fixes their own landing
decision when the larger investigation can continue without them.

Route standalone work to the [Standalone Issue Workflow](#standalone-issue-workflow) and tracker work to the [Tracker Workflow](#tracker-workflow). In inspect/review mode, report:

- the fit decision and rationale;
- relevant existing-issue dispositions;
- coordination or ordering constraints; and
- the recommended standalone scope or tracker shape.

Do not create an umbrella, dependency graph, milestone ledger, or tracker-form issue for standalone work. Explicit invocation of this skill does not require forcing a standalone request into tracker form.

## Total Completion Packet

Every executable issue names its intended deliverable, target location, acceptance
evidence, and authoritative acceptance owner. A deliverable may be a PR, an issue
revision, an evidence-backed decision, or a report/artifact. Do not manufacture a
PR for work whose accepted output belongs in a ticket or decision record.

Implementation packets own affected production callers/fallback, code, risk-relevant
tests, docs, performance evidence, and acceptance, normally in one PR. Necessary
shared-seam redesign or consolidation belongs in that packet, including migration
of affected existing consumers and proof that the feature uses the shared path.

For crosscutting engine work, plan early slices through ordinary production APIs,
including their persistence/reopen boundary. If a shared kernel and its consumers
must repeatedly change together, use one integrated implementation packet instead
of independent layer freezes and handoff gates. Several issues may share a coherent
delivery PR while retaining their own acceptance obligations. Use the full public
capability matrix for developmental integration feedback during construction;
reserve final certification for the required landed candidate. Helper completeness
must not become a substitute prerequisite for the first useful product slice.

Investigation packets own the question, consequential hypothesis, smallest
discriminating inquiry, evidence, conclusion (including rejected or inconclusive
hypotheses), and resulting plan/issue changes. An issue-revision packet names the
issues/fields to change and requires verification of their live contents, ownership,
edges, and preserved gates.
Repository policy still determines whether code, harness, or documentation changes
require a PR. Completing an investigation or issue revision does not satisfy an
unmet product goal.

Test-first start, implementation, and close are logical phases inside an
implementation packet. They are not instructions to create separate PRs, push every small
change, or wait for CI/review after each phase.

## Plan Local Cleanup In The Owning Packet

When execution creates worktrees, benchmark databases, datasets, caches, or
other large temporary outputs, name the cleanup owner, the last consumer or
release event, and the evidence that must survive. Put this in the existing
issue checklist. Reuse an existing checkout, fixture, or cache when its
ownership and measurement contract permit.

Plan prompt deletion when each path is released, including after a benchmark
stage, a rejected experiment, or a superseded candidate. A path can be released
before the PR merges. Retain the minimum evidence needed for review, recovery,
or exact reproduction. For regenerable data, record the source, recipe, inputs,
and applicable hashes. For unique or contractually required bytes, verify
their durable location. Execute and verify cleanup within the owning packet
under [the executor's cleanup contract](../codex-issue-graph-executor/references/disk-cleanup.md).
Planning alone authorizes no deletion.

## Implementation-Ready Ticket Bodies

Put the executable plan in the owning issue body, not only in chat, an advisor
report, a parent summary, or a local artifact. A competent implementer with that
issue and the named repository revision must be able to identify the first
edit/test, required behavior, affected callers, preservation boundaries, and
completion evidence without repeating architecture discovery.

For implementation drafting, readiness review, or apply, follow
[Implementation-Ready Tickets](references/implementation-ready-tickets.md):
include a source-pinned file/symbol action map, ordered checkbox tasks (exact
file/symbol, required change, observable result), behavior/error/effect rules,
the first failing regression (or justified exception), runnable validation
commands (including **non-import AST/reflective/generated-inventory guards**
such as `TreeDB/internal/authorityinventory` and `TreeDB/docs` when structs,
enums, roots, or specs change—and keeping transient execution flags off
persisted catalog structs), and explicit remaining decisions. For retirement,
include a delete/migrate/extract/keep inventory and removal proof. For bug
repairs, distinguish retained logs, a runnable recipe, and actually observed RED
on the unfixed revision; keep reproduction, repair, and GREEN verification
(including ACK/read-back, checkpoint, checked close, reopen/recovery, and error
propagation for storage changes) in one integrated packet.

Before publishing new or substantively revised executable issue bodies, run a
bounded independent read-only subagent readiness review (`gpt-6.2-sol` in Codex;
`EnableWriteTools=false`, `EnableSubagentTools=false`, `Model="inherit"` or
`"pro"` in AGY) with only the bodies, pinned source, and repo policy; require a
per-ticket `READY`/`NOT READY` verdict and resolve consequential findings before
publishing (not required for inspect-only work, sketches, or link/status edits).
Separate fixed outcomes/guardrails from provisional edit mechanics; within
existing authorization, revise stale bodies/edges before dependent work follows
them. Neither a detailed ticket nor a skill edit authorizes graph execution.

## Shared Workflow

1. Identify the requested operating mode and target repository with user input, `gh repo view`, or the current checkout.
2. Inspect any named reference issue, pull request, or review discussion and only the adjacent live state needed to classify the work. Use `gh issue view <number> --repo <owner>/<repo> --json number,title,body,url,state,labels` for issues, or `gh pr view` plus live review-thread state for PR-derived work. A new candidate without a reference artifact is valid input.
3. Complete [Documentation And Code Preflight](#documentation-and-code-preflight) before choosing implementation slices or graph edges. Load a matching repo extension for standalone work as well as trackers.
4. Run the [Issue Shape Preflight](#issue-shape-preflight), then follow only the matching workflow below.

## Documentation And Code Preflight

For both standalone issues and graphs:

- Read applicable `AGENTS.md`, contribution/PR policy, and the canonical docs
  index at the intended base. Follow relevant architecture, API/storage contracts,
  performance guides, benchmark instructions, and accepted design decisions.
  Use language/library primary documentation when repo guidance leaves a material
  implementation choice unresolved; avoid collecting unrelated documentation.
- Complete [Existing Design And Integration Review](references/existing-design-integration.md)
  before choosing implementation slices, integration seams, or graph edges.
  Review the relevant architecture and live related work deeply enough to compare
  existing seams, identify their owners and consumers, and justify using the
  strongest suitable implementation. Carry the selection, code reuse, coordination,
  and necessary seam redesign into the owning issues.
- Trace the affected production entry point, dispatch/eligibility checks, shared
  implementation, fallback callers, and state/resource lifecycle. Identify the
  existing optimized path and reusable helpers before proposing a new abstraction
  or implementation; verify robustness and performance for the intended workload.
  Apply [Simplification During Planning](#simplification-during-planning) to
  the existing code before selecting implementation slices.
- Record source paths/sections and base SHA with the constraints they impose.
  Cross-check docs against code, tests, and benchmark setup. Distinguish current
  behavior, accepted design, historical evidence, and proposals; flag conflicts
  rather than silently treating either stale docs or accidental code as authority.
- If missing evidence could change the architecture or graph, assign a bounded
  investigation/decision gate before dependent implementation. A sketch may name
  unknowns; do not invent benchmark results or launch a large profiling campaign
  merely to draft tickets.
- Name affected specs, guides, examples, benchmark docs, and generated-doc sources
  in the owning issue's acceptance criteria. Update them with the behavior change,
  normally in the same PR. Regenerate derived docs through their source/generator.
  If separately owned, add an explicit dependency and completion gate; never
  defer contract or fast-path guidance needed by descendants to final closeout.
  Record a brief no-doc-change rationale when none apply.
- Recheck affected docs, selected seams, ownership, and path assumptions after
  relevant predecessor or adjacent work changes. Carry approved changes into the
  graph and downstream issues within the requested mode; documentation edits do
  not themselves authorize a scientific decision.

Set execution instructions using [Proportional Reassessment](#proportional-reassessment).

## Simplification During Planning

Audit the affected existing implementation at the intended base (including for
new features) for duplicate logic, redundant layers, obsolete options, or custom
code replaceable by maintained primitives. Compare extending the current path
with a coherent shared-seam redesign so current consumers and the new feature
fit one contract; state what callers migrate, which paths retire, and how
behavior, durability, concurrency, security, and performance are protected.
Record a compact source-linked finding in the preflight or owning issue (or note
briefly that no useful simplification exists) and put safe simplifications in
the owning completion packet without broadening into unrelated cleanup or
exceeding the requested operating mode.

## Proportional Reassessment

For a CI failure, base-branch/sweep breakage, or noisy CI gate, use the
[bounded flake repair policy](../github-pr-mergeable/references/recurring-ci-flakes.md)
and `../github-pr-mergeable/scripts/ci_merge_gate.py`:
- Preserve the failing run/job/attempt evidence before any rerun and search exact
  test signatures and prior merged repairs.
- In-scope or graph-caused CI errors (including post-merge `main` push failures
  or AST/inventory guards missed by surgical PR CI) must be fixed causally
  immediately—never merge around red/pending CI.
- Unrelated flaky tests automatically spawn one focused **parallel flake-repair
  workstream** off `origin/main` (reuse an existing owner or open one focused
  issue; hand off asynchronously to `agy-issue-graph-executor` /
  `codex-issue-graph-executor` and `github-pr-mergeable` for causal repair,
  exact-head review, green CI, and authorized merge) without blocking unrelated
  product nodes or eligible merges (whose own exact-head CI must still be green).

Match reassessment to uncertainty and the consequences of a wrong premise,
not ticket size or detail:

- For a concrete requirement with a known cause and solution, implement and
  validate directly; revisit the approach only when evidence contradicts it.
  Omit reassessment boilerplate.
- For an uncertain mechanism, name the consequential assumption, evidence that
  would invalidate it, and a bounded decision point before dependent work relies
  on it. This can fit in a standalone issue without creating a graph.
- For an abstract outcome or unresolved architecture, require the coordinator
  to reassess the architecture and remaining plan at meaningful implementation
  or evidence boundaries, even when individual tickets pass. Name task-specific
  boundaries where findings could change the next work. Also name a lightweight
  progress backstop for long uncertain execution; use the active executor's
  outcome checkpoints ([AGY](../agy-issue-graph-executor/SKILL.md#execution-policies-shared-contracts)
  / [Codex](../codex-issue-graph-executor/SKILL.md#outcome-and-algorithm-checkpoints))
  when composed with it. Do not require an extra reviewer or benchmark campaign.

Make those boundaries decision-bearing: identify the next public-path proof,
the premise that could fail, and which algorithm, representation, or integration
order would be reconsidered. Repeated helper construction, local repair loops,
or contract changes without outcome movement trigger revision even when tests
pass. The resulting continue/simplify/replace/split/defer decision updates the
affected remaining scopes and edges; a status-only note is insufficient. Preserve
the outcome and gates, and keep unselected mechanisms conditional rather than
building a complete speculative substrate ahead of its first useful integration.

Keep strategic reassessment in the parent; add child-specific instructions only
where they change execution. Detailed children inherit relevant parent
uncertainty. Prioritize production integration and structural changes needed for
the agreed outcome before residual micro-optimization; local wins alone do not
validate the plan. Keep the goal, acceptance criteria, and safety/performance
guardrails intact when revising the approach.

For exploratory work, detail the next consequential inquiry and already justified
implementation, leaving other mechanisms conditional until evidence selects them.
At each named decision boundary, record the finding and revise the unexecuted graph;
each snapshot stays acyclic. State primary objectives, secondary objectives, and
guardrails explicitly. A time box bounds an experiment, not the product outcome;
exhausting it leaves unmet goals open with the next decision. Do not invent numeric
targets or resource caps where evidence-based scaling/lifetime criteria suffice.

## High-Capability Planning Advisory Pass

When the user explicitly requests Astra or another high-capability planning
advisor, or when a compact architecture synthesis would materially reduce
implementation rediscovery, read
[references/high-capability-planning.md](references/high-capability-planning.md).
Use one bounded, read-only advisory pass after the coordinator has assembled the
repo policy, live-issue state, canonical docs, and production-path context. The
advisor proposes and critiques implementation-ready issue blueprints; the
coordinator verifies current facts, chooses the graph, and retains sole GitHub
write authority. Do not make this pass routine for ordinary issue drafting.

## Performance-Sensitive Feature Contract

Apply this to every performance-sensitive or performance-objective implementation
(including new features and standalone tickets) inside the owning issue. When Go
runtime performance is material, compose with
[Go Performance Optimization](../go-performance-optimization/SKILL.md) and
[efficient experiments](../go-performance-optimization/references/efficient-experiments.md)
(existing-arena/pool/buffer reuse or justified exception, route/fixture checks
before public A/B comparison, and noncompeting overlap during experiment waits).
When performance is primary, put diagnosis and speedup checks on the critical
path with bounded same-host A/B baselines, run focused changed-seam safety checks
before diagnostic profiles, and keep exhaustive qualification on a viable
candidate while preserving per-PR CI/review/branch-protection gates.

- **Public-path proof:** name the production path, eligibility/fallback
  conditions, and public-entry red-to-green regression (or justified exception);
  assert activation via an existing selector/counter when outputs alone could
  hide fallback. Helper-only tests or benchmarks do not prove integration.
- **Allocation audit & evidence:** audit added/changed hot-path allocations,
  copies, frequency, and ownership/lifetime; implement via existing optimized
  primitives; measure `B/op`, `allocs/op`, and retained/peak memory where caching
  or reuse affects residency; remove avoidable allocations before completion.
- **Comparable before/after:** require identical-command before/after evidence
  for existing paths, or existing-path guardrail + feature-enabled incremental
  cost/scaling for new behavior. Unexplained regressions or residual costs above
  budget block completion unless explicitly accepted with evidence.

## Orthogonal Performance Workstreams

When a measured material performance/allocation gap coexists with a correctness
blocker, split justified independent work into profile-ranked completion packets
alongside the repair (reusing existing tickets where suitable). Record causal
cost, pinned source/usable contract, owner, owned paths, consumed contracts, and
a concise conflict map; serialize only conflicting shared contracts and
measurement-host exclusivity. Start independent packets provisionally from usable
contracts and revalidate if contracts change; never waive correctness, merge, or
final qualification gates.

## Standalone Issue Workflow

Do not load the tracker template or design a dependency graph.

1. Use the shared documentation/code preflight and matching repo extension. Apply repo-local requirements and user direction before skill defaults.
2. From concrete current evidence, define a concise title, problem, goal, scope,
   non-goals, total completion packet, selected integration seam and reusable
   code, necessary seam cleanup/redesign, and related-work coordination or ordering
   constraints. Do not overstate what the code or linked evidence proves.
3. Reuse or update an existing issue when it already owns the outcome; otherwise recommend or draft one new issue.
4. Make the owning body implementation-ready under [the ticket contract](#implementation-ready-ticket-bodies). Add relevant validation, performance, documentation, branch, PR, review, and CI requirements, plus reassessment instructions only where preflight identified material uncertainty. Performance-sensitive standalone features must include the shared feature contract. Do not add tracker milestones or process boilerplate.
5. In apply mode, create or update the issue with `gh issue create` or `gh issue edit` after checking available labels.
6. Verify any write, then return the issue URL, disposition, scope boundaries, and coordination constraints.

## Tracker Workflow

1. Use the shared documentation/code and existing-design preflight, including relevant contracts, seam comparison, code reuse, live-work coordination, necessary redesign, and evidence gaps. User direction overrides skill defaults; preserve applicable repo requirements.
2. Apply the matching repo extension already loaded during preflight; otherwise use the generic workflow.
3. For umbrella, dependency-graph, reorganization, or supersession work, read [references/issue-graph-planning.md](references/issue-graph-planning.md) and produce the graph preflight before drafting issue bodies.
4. When the high-capability advisory mode applies, give the advisor the bounded
   context packet required by its reference and require one integrated synthesis
   plus self-critique. Verify its paths, symbols, issue dispositions, and claims
   against the intended base before using them.
5. Classify each existing issue as retain, narrow, supersede, close, or defer.
   Narrow or supersede overlapping executable scope before execution, and
   assign every completion gate exactly one authoritative owner.
6. Identify the exact workstream, current evidence, non-goals, milestone order, owner boundaries, expected proof, and adjacent in-flight work that must not be disturbed.
7. Read [references/tracker-issue-template.md](references/tracker-issue-template.md) for the reusable issue structure.
8. Draft every executable child under [the ticket-body contract](#implementation-ready-ticket-bodies), carrying its file/symbol actions, behavior and validation into that child's body rather than leaving them only in the parent or advisory output. Use concrete, current facts and proportionate reassessment instructions. Do not overstate what the code proves or convert every reported metric into an optimization target.
9. For every PR-bearing milestone, define the behavior or invariant that drives its test-first loop. Require a failing test before implementation, or an explicit exception with the alternative correctness evidence.
10. Classify each PR or milestone as **not performance-relevant**, **possibly performance-relevant**, **performance-sensitive**, or **performance-objective**. State the evidence required for that class and the metrics that match the affected path. Include the shared feature contract for performance-sensitive/objective nodes, with allocation and documentation exit gates in each owning child.
11. Include checkbox milestones that can serve as a work log. Keep test-first
    start, implementation, and close as phases of one completion packet, not
    separate PR, push, CI, or review cycles.
12. Include required tests and context-relevant benchmarks for each milestone. Performance-sensitive and performance-objective milestones require before/after evidence for equivalent existing behavior and the shared feature-contract comparison for new behavior; a current snapshot alone is insufficient. Material regressions block until optimized or explicitly accepted.
13. For performance-optimization trackers, define explicit **north-star gates** and per-milestone **exit gates** with current value, target value, required evidence, and the action if the gate fails. Classify non-target metrics as guardrails, observational metrics, or explicitly accepted gaps.
14. Include branch, PR, AI review, and CI process requirements when the workstream requires mergeable PRs.
15. In apply mode, create or update issues with `gh issue create` or `gh issue edit`, link every child to its parent, backfill the parent's graph ledger, and add concise disposition comments to superseded issues.
16. Verify the live graph after writes, then return issue URLs, repo, labels, edges, existing-issue dispositions, gate ownership, and main scope boundaries.

## Repo Extensions

Repo extensions preserve project-specific conventions without hardcoding them into the generic skill.

- For `snissn/gomap`, read [references/gomap.md](references/gomap.md) and preserve the legacy #1646-style tracker behavior.
- For `Polynomialstore/polystore`, read [references/polystore.md](references/polystore.md) before drafting tracker issues.
- For any umbrella, dependency graph, tracker migration, or supersession request, read [references/issue-graph-planning.md](references/issue-graph-planning.md).
- If no extension matches, continue with the generic template and adapt metrics, labels, and PR policy from repo-local files.
- If adding a new repo-specific convention, add it as a reference file and keep this skill's main body generic.
- Prefer `gh label list --repo <owner>/<repo>` before creating issues.
- Only use labels that already exist unless the user has explicitly authorized label management.
- When label management is authorized, create narrowly scoped labels needed by the tracker before creating or updating issues. Use clear descriptions and stable colors; do not rename or delete existing labels unless explicitly requested.

## Tracker Rules

- Keep the issue body authoritative and buildoutable.
- Separate product goals from substrate work and experiments.
- State non-goals explicitly to avoid drift.
- Keep the graph minimal: every child must own a total executable packet, a
  decision gate, or final evidence. Before execution, narrow or supersede
  overlapping issues; do not let parallel issues own the same scope or
  completion gate.
- Record each node's deliverable contract and whether its blocking edges require
  an accepted decision/output or a merged PR. A negative experiment can complete
  its inquiry and retire a mechanism; it cannot pass an implementation's performance
  gate. Conditional implementations activate only after their eligibility decision.
- Distinguish the execution graph from evidence/history issues. Preserve useful history with cross-links and concise disposition comments instead of rewriting mature issue narratives into unrelated architecture.
- Make dependencies directional and explicit. Conditional children name eligibility evidence and remain non-blocking until it exists. For scientific lanes, use `scientific-portfolio-governance`: owner direction or a clear issue assignment, one writer per issue branch, overlap checks, and merged predecessor authority. No automatic successor activation, scheduler, slot pool, activation PR, or workflow-authored authority; unrelated mainline changes do not invalidate a lane.
- Classify measured metrics as north-star gates, milestone exit gates, guardrails, observational metrics, or explicitly accepted gaps. An accepted gap must record its evidence basis and revisit trigger and must not remain an accidental completion blocker.
- Require test-first development for implementation PRs: name the behavior or invariant, add or update a test that fails for the intended reason, implement the smallest coherent change that makes it pass, and refactor while green. Do not treat post-hoc coverage as test-first evidence.
- Test-first does not mean unit-test-only. Use contract, characterization, integration, reopen/recovery, fault-injection, race, or end-to-end tests when those best express the risk.
- Allow explicit test-first exceptions for documentation-only work, pure instrumentation or benchmark changes, exploratory spikes, mechanical refactors already bounded by adequate characterization tests, and optimizations meeting the feature contract's red-test exception. The tracker and PR must record why a meaningful red test is impractical and what alternative evidence protects behavior.
- Require every PR-bearing milestone to classify performance relevance. Changes touching hot paths, storage or wire layouts, encoding, concurrency, I/O, caching, query execution, ingestion, compaction, or bulk processing default to at least possibly performance-relevant unless the tracker records a concrete rationale otherwise.
- For possibly performance-relevant work, require a focused benchmark, allocation check, profile, or equivalent guardrail on the affected path. For performance-sensitive and performance-objective work, require comparable before/after evidence on relevant axes; use the shared feature contract when no pre-change equivalent exists. A not-performance-relevant PR needs only a concise rationale, not ceremonial benchmarks.
- Select metrics by risk. Throughput and latency measure execution behavior; `B/op` and `allocs/op` measure allocation efficiency; peak RSS, peak/live heap, or retained heap measure memory pressure. Do not substitute allocation metrics for footprint evidence when memory residency is the risk.
- Do not require simultaneous improvement in every metric. Define the objective and guardrails, measure tradeoffs, and require explicit acceptance for a remaining material regression.
- Use hard numeric regression thresholds only when the harness, fixture, repetition policy, and noise tolerance are stable enough to support them. Until then, require reproducible human-reviewed evidence and a reliability plan rather than inventing a precise gate.
- When the user explicitly changes a benchmark host qualification rule, update the plan and applicable general harness policy, keep prior results labeled under their original rule, and plan execution under the new rule. Do not make the retired rule a standing blocker or claim it passed retroactively.
- Use benchmark metrics that match the domain. Throughput-sensitive work should include throughput; latency-sensitive work should include latency percentiles or per-unit timing; memory-sensitive work should include allocation or footprint metrics.
- Require performance evidence to compare **before vs after** for each claimed optimization or hot-path/storage change with a pre-change equivalent (use the shared feature contract for genuinely new behavior), including baseline commit/branch, candidate commit/branch, delta/ratio, and whether the comparison used identical commands, fixture size, hardware, and environment. Do not accept a current-only benchmark as proof of improvement.
- Require exact commands, hardware/context, benchmark boundaries, and domain counters for performance work.
- For retained performance evidence, order product implementation, reviewed and landed harness/schema, then artifact-only evidence commits or PRs where dependency policy permits. Require focused pre-review of provenance, concurrency/isolation, fail-closed validation, and evidence wording before freezing exact product and harness subtree/blob identities and starting expensive collection.
- Plan checkpoint/evidence publication separately from PR validation under the executor's [Checkpoint And Evidence Pushes](../codex-issue-graph-executor/SKILL.md#checkpoint-and-evidence-pushes) policy: live PR-head classification comes before a repository-supported CI skip for a non-PR publication. Required current-head CI still applies to implementation and artifact-only PRs, including later promotion of a checkpoint branch.
- Prefer a dedicated high-capacity runner, persistent build cache, and durable artifact storage. If any is unavailable, require typed `INFRASTRUCTURE_UNAVAILABLE: <runner|cache|storage>: <reason>` plus the real fallback; never imply that infrastructure exists.
- Classify candidate failures separately from proven unrelated CI flakes, rerun only affected gates, and require current-head merge gates. Preserve artifact-only descendant evidence only when explicit runtime/harness subtree and implementation blob provenance is identical; product or harness drift invalidates affected evidence.
- State a performance regression gate: material regressions in runtime, throughput, latency, memory, allocation, storage/rebuild overhead, or relevant counters are not acceptable by default; profile and optimize before mergeability can be claimed, or document an evidence-backed, bounded tradeoff explicitly accepted by the coordinator/user under applicable gates.
- For optimization work, state an insufficient-improvement gate: if the claimed/north-star metric does not move by the tracker-defined threshold, the issue remains incomplete even when tests and CI pass. The PR or issue must either fix the gate, narrow itself to instrumentation-only, or open/link a blocking follow-up that owns the measured next bottleneck before downstream/final-gate work can claim completion. Default tracker behavior is iterative and thorough: do not close as "insufficient" unless the user explicitly stops or accepts an open-blocker outcome.
- Require per-milestone exit gates with numeric targets or explicit qualitative pass/fail evidence. Each gate should include: intended path/counter proof, reproducible comparison commands, success threshold, and failure action.
- Require PR start, implementation, and close phases inside one coherent
  completion packet: establish and capture the red test first (or document the
  exception), implement to green, refactor while green, then rerun affected
  tests and context-required performance evidence. Do not turn these phases
  into separate pushes or review waits.
- Derive required reviewers and stop rules from repo/user policy; do not mandate all AI providers. Require **both** programmatic exact-head gates from `github-pr-mergeable` before merge: `scripts/ci_merge_gate.py --check` (zero pending/failed/cancelled checks, no `--admin`/`--auto` bypasses, plus base-branch/sweep CI awareness and post-merge base CI self-healing) and `scripts/codex_review_gate.py --check` (or qualifying fallback). Request review only on mature PRs (coherent code, relevant tests/AST-inventory guards/benchmarks, current body, no known blockers, CI running or green); stop on a clean required result and renew only when changes or unresolved findings require it. Respect explicit review caps.
- Record hosted Codex quota, usage-limit, rate-limit, capacity, or service unavailability as `CODEX_REVIEW_UNAVAILABLE_QUOTA`, never acceptance or a finding. An internal read-only subagent review or, when delegation cannot run, a separate same-agent mock subagent review is an acceptable fallback under [the shared contract](../github-pr-mergeable/references/internal-review-fallback.md). Record the actual mode/model, exact candidate, paths/claims, checks, findings, `ACCEPT` or `REJECT`, and no candidate edits. Later scientific or review-relevant edits require renewed review. State any explicit target-repository requirement for a separately independent reviewer, named model, or hosted-only review.
- For executable PR packets, assign one readiness owner through required CI,
  review, authorized merge, and final verification. Pending CI/review is work in
  progress, not a completed packet or a blocker by itself. Carry the active
  executor's continuous monitoring and resumable checkpoint contract
  ([AGY](../agy-issue-graph-executor/SKILL.md#critical-path-finalization-and-monitoring)
  / [Codex](../codex-issue-graph-executor/SKILL.md#critical-path-finalization-and-monitoring))
  into execution requirements: bounded watch/poll calls, progress updates,
  inspection of genuinely stalled gates, policy-approved recovery, and a durable
  exact-head continuation checkpoint for a real harness exit. Do not prescribe
  duplicate review requests, endless waits on confirmed unavailable services, or
  a new user permission request merely because CI/review is still progressing.
  This specifies execution ownership; planning-only mode still ends after its
  requested planning deliverable and does not start PR monitoring.
- For CI-demand work, name the event and coverage contract in the issue: which starts are eliminated, where full coverage remains, and which current-head checks must still report. Use the executor’s [CI capacity guide](../codex-issue-graph-executor/references/ci-capacity.md#reduce-starts-before-speeding-up-jobs). Keep proposed cancellation scoped to superseded owned runs; planning does not authorize cancellation or changes to repository settings.
- Never mark aspirational work as already proven. Use “current evidence,” “target,” and “completion criteria” distinctly.
- For umbrella work in apply mode, create a parent tracker for sequencing and acceptance, then child issues for executable slices. Cross-link children from the umbrella and link the umbrella from every child.
- Every issue that requires PRs should state the branch policy and merge policy from the repo. If the repo requires topic branches, human approval, or no self-merge, include that explicitly.

## When Creating The Issue

Prefer a temp body file and `--body-file` for long issues:

```sh
gh issue create \
  --repo <owner>/<repo> \
  --title "<issue title>" \
  --body-file /tmp/<issue-body>.md
```

If you generate issue bodies from a shell command, protect Markdown from shell expansion:

- Use single-quoted heredoc delimiters for every Markdown body: `<<'EOF'`, never `<<EOF`.
- Do not rely on shell interpolation inside Markdown bodies. Backticks in issue text will otherwise be executed as command substitutions, and `$...` may expand unexpectedly.
- For dynamic values such as newly created child issue URLs, create the issue bodies with quoted placeholders like `PARENT_ISSUE_URL`, then replace placeholders with a safe tool (`perl -0pi -e 's|PARENT_ISSUE_URL|...|g' /tmp/body.md`) or rewrite the issue with a second quoted heredoc after the values are known.
- Quote every heredoc in multi-issue scripts, including later `gh issue edit --body-file -` calls.

Adjust labels to match the repo and workstream. Do not add labels that do not exist unless the user authorized label management. When authorized, create missing labels first with `gh label create <name> --repo <owner>/<repo> --description <description> --color <hex>`.
