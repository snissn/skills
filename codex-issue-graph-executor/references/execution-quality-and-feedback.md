# Execution Quality, Checkpoints & Integrated Feedback

## Bug Reproduction And RED/GREEN Evidence

For a bug repair, distinguish retained error evidence, a runnable recipe and an
actually observed baseline RED. Before a production repair, verify the recipe
against the selected source/public entry/backend/profile; run and preserve RED on
the unfixed source with exact build/configuration, assertions, errors and cleanup
evidence. Source inspection, an old log or an unexecuted test is not RED. If the
trigger is uncertain, execute the issue's bounded reproduction/diagnosis gate
first, record inconclusive outcomes, and leave patch mechanics undecided until
causal evidence supports them. Do not fabricate RED by injecting an unrelated
failure or weakening checks.

Demonstrate GREEN on the identical intended public path, workload and assertions;
a legacy fixture is not COW proof. Storage repairs include acknowledged-value
read-back, checkpoint, checked close, fresh reopen/profile-appropriate recovery
and error propagation, with actual backend activation. Preserve all original
failures and meaningful assertions. Keep reproduction, fix and coverage in one
integrated change instead of separate proof-only delivery cycles. When the user
requires a coordinator/ROOT graph or skill readiness review before implementation,
keep implementation pending until that actual review is recorded; ticket clarity
review or publication is not a substitute or new execution authority.

Assert the public boundary's actual error representation separately from internal
causal errors. Retry grouped mutations only with proof of no prior publication;
exercise prepublication fallback and ambiguous/postpublication no-retry outcomes.
Observe the original Close/Flush return at its producer, propagate errors and
validate an injected close failure even when operation totals pass; a shadow
flush cannot recover a discarded return. Keep random-workload persistence checks
distinct from deterministic exact-value fixtures with retained expected state.

When performance is the primary outcome, apply the sequencing in the planner's
[performance-sensitive feature contract](../gh-issue-planner/SKILL.md#performance-sensitive-feature-contract).
For optimizations, carry its public-entry red/green regression or justified exception,
activation proof, and relevant eligibility cases into the assigned completion packet.
Carry that order into implementation and finalization assignments: focused changed-seam
checks before bounded public-path comparisons and short profiles, then exhaustive
qualification after a stable, viable performance candidate exists. Preserve required
per-PR merge gates and final graph qualification; diagnostic runs are not retained
qualification evidence.

## Simplification Within The Completion Packet

At implementation start, inspect the affected existing code and verify any planner
simplification findings against the assigned source snapshot. Look for reuse,
duplicate logic, redundant layers, obsolete branches/options, and avoidable custom
machinery. If planning omitted this audit, do it locally within the node's scope;
do not wait for a separate planning pass or ponytail invocation.

Choose the simplest maintainable implementation that meets the full completion
packet. Consolidate shared logic and remove verified unnecessary code in the same
PR when it directly helps the change and fits the ownership boundary. Judge the
resulting code's responsibilities and maintenance burden, not just added lines or
diff size. A necessary abstraction or larger coherent refactor can be the simpler
solution. Do not replace the agreed outcome with a reduced feature or stop at a
partial fix in the name of minimalism.

Before calling the candidate mature, inspect the diff together with its affected
callers for duplication or layers the change adds or leaves unnecessary. Preserve
applicable behavior, validation, error handling, ownership/lifetime, concurrency,
durability, and performance gates. Use existing characterization evidence when it
adequately protects a refactor; add or run checks for actual changed risks under
the node's test policy. Simplification does not impose a one-test ceiling or a
new review/benchmark cycle when existing evidence still applies.

Record consequential simplifications or reasons to retain complexity briefly in
the normal PR evidence/handoff. Finding no useful simplification is acceptable;
do not invent cleanup to satisfy this pass. Route discoveries that materially
change scope, contracts, or ownership through Graph Reassessment; keep unrelated cleanup off
the critical path. Carry this policy into implementation and finalization prompts;
it needs no separate audit node, agent, report, or ponytail dependency.
When composing simplification helpers such as ponytail, the full completion
packet governs scope, validation, and reporting.

## Outcome And Algorithm Checkpoints

For uncertain, architectural, or performance work, name the next public-path
proof or decision that advances the parent outcome before assigning more code.
For an uncertain optimization, carry the observed cost, causal hypothesis, smallest
intervention, discriminator, and failure action into the assignment. Select the
cheapest inquiry that can change the decision; reuse existing source/profile evidence
and maintained primitives before speculative implementation. Apply the
[efficient experiment loop](../go-performance-optimization/references/efficient-experiments.md)
for performance work: prove natural activation, check focused safety and ordinary
costs, then obtain an early public result before broad qualification. Zero activation
or adverse ordinary-path cost stops promotion until its cause is resolved. Once a
candidate has worthwhile public benefit, prioritize its remaining gates and delivery
over opening another optimization branch.

Use the tracker's evidence boundaries alongside a backstop: reassess after two
coherent implementation/repair batches without that advance, or about 45 minutes
of active work without a strategic checkpoint, whichever comes first. A different
task-specific backstop needs a recorded rationale; a distant milestone alone does
not replace it. This is a short coordinator decision in existing state, not a
requirement for another report, review agent, or test campaign; existing adviser
triggers still apply. Concrete work with a known solution remains event-driven.

Passing helper tests, new commits, more precise accounting, and a growing check
suite are supporting evidence, not substitutes for the named outcome. Count local
repair attempts too; changing file, branch, failure wording, or session does not
reset a recurring blocker. User concern about churn triggers reassessment now.

Apply [Graph Reassessment](references/dependency-execution.md#graph-reassessment)
before another affected batch. Compare continuing, simplifying the existing seam,
and a materially different algorithm/representation/integration order. Choose one
bounded next proof and record continue, simplify, replace, split, or defer with
evidence and preserved obligations. Sunk implementation cost is not a reason to
keep an unsuitable approach. Do not weaken correctness or performance gates.

Bound provisional work by that proof. Reopen `dependency-ready` when new evidence
changes its contract; stop speculative helper expansion until the common path is
proven. Coordinator unavailability permits finishing the already assigned bounded
batch and preserving it, not an unlimited sequence of new shared-contract changes.
Independent authorized work can continue. Reassessment steers continued execution;
it is not completion of the unmet parent goal or a reason for repeated permission.

## Productive Work While Experiments Run

When a benchmark, profile, build, or CI check is pending, proactively advance the
highest-value independent in-scope question instead of only polling. Reuse existing
evidence to form the next hypothesis, inspect its source route, build a small
isolated prototype, and run a cheap discriminator on noncompeting resources. Use
[productive experiment waits](../go-performance-optimization/references/efficient-experiments.md#use-experiment-waits-productively)
to choose overlap and protect the running candidate. Do this locally when delegation
is unavailable; otherwise reuse permitted workers within the existing budget.
Keep one measurement owner per host and do not consume its CPU, memory, disk, or
network with competing tests/builds. Queue those runs or use independent resources.
Collect the pending result promptly, revise the ranking, and return to its next
critical action. If no safe useful overlap exists, wait and state that constraint
briefly; do not create work or expand scope just to occupy capacity.

## Orthogonal Performance Workstreams

For a measured material performance/allocation gap beside a correctness blocker,
apply the planner's [orthogonal workstream policy](../gh-issue-planner/SKILL.md#orthogonal-performance-workstreams).
Revise or adopt profile-ranked implementation packets with explicit owners and a
path-and-contract conflict map; separate shared contract decisions from independent
construction. Start justified independent optimization and eligible follow-ups
provisionally from a pinned canonical source and usable contract while the unrelated
repair proceeds. Source integration order and runtime grants must not become global
construction barriers. Keep one integration owner for the shared candidate and
reconcile changed contracts before affected integration.

Use early public-path A/B throughput, `B/op`, and `allocs/op` to redirect allocation
work; apply the Go skill's reuse/lifetime rules and reconsider structure when the
measured ceiling is inadequate. Measurement isolation has its own resource gate.
The benchmark host remains under the measurement owner's custody until timed work,
profiling, and host-side artifact reads or transfers have all stopped. A CPU-only
quiet check does not establish disk or network isolation. Do not start the next
measurement while a previous lane is copying artifacts from that host; record and
disposition any overlap against the original isolation contract.
When the user explicitly revises an impractical measurement qualification rule,
implement the authorized general rule and continue execution. Preserve the old
result under its original criteria, document the new criteria and their limits,
and obtain the applicable new-head CI and comparable evidence; do not treat the
superseded rule as an immutable blocker or relabel an old failure as a pass.
Known unsafe execution stays blocked; provisional construction does not certify a
broken workload or waive applicable correctness, merge, or final qualification
gates. Fan out only justified work within the user's concurrency/resource budget;
do not substitute report-only machinery for the implementation outcome.

## Integrated Product Feedback

When shared layers and their production callers repeatedly change together,
consolidate them onto one canonical integration candidate with one integration
owner. Keep issue ownership and acceptance criteria, but do not turn every layer,
helper extraction or contract freeze into a separate delivery barrier. A coherent
PR may satisfy several coupled issues; split by independently useful public
behavior and stable boundaries when that improves delivery and review.

Fork successors from the nearest selected canonical contract. Before an expensive
public proof, compare their ancestry and production diff with that candidate for
inherited experiments, unselected retirements, or stale shared APIs. If present,
project the selected feature patches into the canonical candidate as one coherent
batch, preserving its current behavior and ownership contracts. Qualify that
result directly; do not first certify an obsolete branch or merge unrelated
experimental ancestry. This is source preflight, not another delivery gate.

When a mechanism is stopped or deselected, identify and remove its production
delta and coupled fixture/docs assumptions from the selected candidate before
further promotion, preserving independent accepted fixes. Retain any part only
when explicitly selected for an independent requirement; record that selection
in the existing checkpoint.

Start developmental integration checks while implementation is underway, using
the intended public capability matrix and existing lifecycle tests. Final retained
qualification still needs its declared landed authority. Do not postpone all
engine-level feedback until a final Q node, or require exhaustive helper accounting
before a safe, reversible public-path development check. Known execution hazards
must be addressed; incomplete acceptance obligations remain explicit and open.

Changes to default dispatch, profiles or shared ownership need early feedback
from the whole owning package and affected public compatibility paths, beyond
named new-feature controls. After repairing a panic or other first failure that
hid the tail, finish that package before another repair push. Group failures by
their common production or fixture cause and fix them as one coherent batch;
avoid discovering the same migration one CI shard at a time. Reuse unchanged
evidence; this does not require running the entire repository after every edit.

Before broad structural work or the first public probe, reuse maintained fixtures
and codecs and trace the actual factory, resolved profile, write placement/backing
paths, returned representation, codec/version dispatch, registration/eligibility,
durability boundary, and terminal Close/reopen cleanup against source. Include
this preflight in the implementation batch; apply the Go skill's workload-to-seam
and affected fraction check for performance work. Helper names do not prove these
contracts. It requires no separate review gate or helper-test campaign.

Composition must carry each feature's maintained registration and naming inventories,
not only generated CI digests. Order independent public capability checks before
auxiliary inventories, or isolate their invocations, so bookkeeping drift cannot
hide the product tail. All required inventories must still pass before delivery.

An authorized bounded verification batch includes routine compiler and fixture
corrections that preserve the original contract and assertions. Workers may freeze
the correction and continue within the assigned runtime budget without another
coordinator permission handoff. Preserve each failed attempt and distinguish setup
failure from an exercised product failure. Check maintained signatures and input
shapes before lengthy fixture review; use the first focused run to reach the
public boundary promptly. Production contract changes and repeated nonadvancing
batches still trigger review and reassessment; this is not a blind-retry allowance.

At an outcome checkpoint, compare public capabilities delivered and qualified,
unlanded coupled changes, and the next missing product behavior. If local green
checks keep growing without that behavior, change the integration boundary or
assignment before adding another supporting proof campaign. Record this in the
existing tracker state; no additional audit artifact or reviewer is required.

Keep the current candidate, results, failures and next proof in one rolling tracker
checkpoint when the repository workflow permits. Link stable parent and qualification
bodies to it instead of copying status after each control. Update it for changed
source, contracts, decisions, or next consequential actions; batch routine status
maintenance. Reuse applicable evidence and unchanged artifact producers: fix a faulty
checker/decoder and replay the original artifact rather than rerunning its producer.
Preserve source-bound history and acceptance criteria.

For suspected recurring CI flakes or noisy CI gates, apply the merge skill's
[bounded repair and parallel progress policy](../github-pr-mergeable/references/recurring-ci-flakes.md).
Capture the failing run/job/attempt and failure log excerpt *before* any
`gh run rerun --failed`, search the exact test's historical issues and merged
fixes, and **proactively dispatch one asynchronous flake-repair worker** in an
isolated worktree off `origin/main` (using the **Async CI Flake-Repair Worker**
template in `references/worker-prompts.md`) instead of sitting idle waiting to
rerun failed jobs. Initiate or adopt the `gh-issue-planner` →
`codex-issue-graph-executor` → `github-pr-mergeable` completion loop within the
existing coordinator; do not stop at filing a ticket. Continue independent engine
work and eligible merges. Make the repair a dependency only where an actual
shared-code or required gate relationship needs it, and preserve the failed
evidence and normal final gates.

