# Storage, Build Cache, Execution Budget & Hosted CI Policy

## Storage And Build Cache Defaults

Before allocating a lane, resolve the repository's existing Git common directory
and reusable host cache paths; record them in existing graph notes and handoffs.
Prefer registered `git worktree add` checkouts from that repository at the pinned
source snapshot. Reuse an assigned lane across its fix loop; create a separate
clone only when independent repository state is required or no suitable local
repository exists. Worktrees share Git objects, but still materialize working
files and generated outputs.

Inspect `go env GOCACHE GOMODCACHE GOCACHEPROG`. Honor cache settings supplied
in the environment or `GOENV`, external cache programs, and benchmark cache
contracts. Reuse the shared `GOMODCACHE` within the same user/trust boundary.

Go's `DiskCache` is concurrency-safe across parallel `go build`/`go vet`/`go test`
invocations (`*-d` outputs are content-addressed with hash/size checks and `*-a`
entries are written idempotently), **but** its built-in trim uses a 5-day idle
TTL with **no byte cap** — so `-race` archives (`100–350 MB` each), cross-OS
builds, and ad-hoc per-worker caches can silently consume `20–50+ GiB` within
hours. Therefore, for ordinary local and remote-host Go builds where the
executor chooses the build cache:

- **Use ONE persistent host-level shared `GOCACHE` per `(execution host, user)`**
  rather than allocating ephemeral per-graph or per-worker `/tmp/*-gocache`
  directories that start 100% cold and multiply disk usage:
  - macOS default: `$HOME/Library/Caches/agent-go-build` (or the user's default
    `$HOME/Library/Caches/go-build` if the user explicitly opts into sharing
    their personal cache).
  - Linux / remote-host default: preferred verified high-capacity mount when
    available (for example `/mnt/fast4tb/.cache/agent-go-build`), otherwise
    `${XDG_CACHE_HOME:-$HOME/.cache}/agent-go-build`.
  - Record the resolved absolute `GOCACHE`, `GOMODCACHE`, and toolchain in graph
    state and pass them explicitly to every worker and remote-host command. Never
    let workers invent ad-hoc `/tmp/*-gocache` directories.
- **Pass `-trimpath` explicitly across worktrees** on every `go build`, `go vet`,
  and compile-only cross-OS check (for example `go vet -trimpath <pkgs>` and
  `CGO_ENABLED=0 GOOS=windows go test -trimpath -vet=off -exec=true -run=^$ ...`),
  and on `go test` / `go test -race` whenever tests are `-trimpath`-safe. Without
  `-trimpath`, Go embeds each worktree's absolute path into compiled `.a`
  archives and drops cross-worktree cache hits on module-local packages to 0%;
  with `-trimpath`, unchanged local packages hit 100% across worktrees. Pass
  `-trimpath` as an explicit CLI flag rather than exporting global `GOFLAGS`
  when repository benchmark or receipt harnesses assert `GOFLAGS=""`. Keep
  `GOROOT`, `GOTOOLCHAIN=local`, `CGO_ENABLED`, and `-trimpath` uniform across
  worktrees so action IDs match.
- **Keep `TMPDIR` and `GOTMPDIR` strictly lane-local** (always export **both**)
  along with DBs, mutable datasets, binaries, and benchmark output in a
  **per-lane scratch root** separate from the shared `GOCACHE`, and delete each
  lane's scratch root together with its worktree as soon as the lane releases.
- **Bound local compile concurrency on laptop-class hosts** (`<= 8` CPUs or
  `<= 16 GiB` RAM): when `>= 2` local worktrees are active, pass `-p=2` or
  `-p=3` on heavy `go test`/`go vet`/`go build` commands (`-p` does not alter
  `GOCACHE` keys), avoid running multiple parallel `go test -race` commands in
  one worker, and keep pre-push `go vet` scoped to affected packages.
- **Enforce a live-safe byte cap with `scripts/gocache_prune.py` (never live
  `go clean -cache`):** at coordinator startup, wave/sprint boundaries, and lane
  closeout, run:
  `python3 <SKILLS_ROOT>/codex-issue-graph-executor/scripts/gocache_prune.py --cache-dir "<SHARED_GOCACHE>" --max-gb 10 --target-gb 6 --min-age-seconds 7200`
  (use `--max-gb 8 --target-gb 5` on laptops with `< 50 GiB` free; `--max-gb 20
  --target-gb 12` on high-capacity hosts such as `/mnt/fast4tb`). Because Go's
  `DiskCache` bumps `mtime` on cache hits (`1h` interval) and treats missing
  entries as benign misses, pruning entries `>= 2h` old oldest-first is safe even
  while concurrent builds run and keeps hot stdlib/`-race`/dependency caches warm
  while shedding superseded `300 MB` `-race` `.a` archives. Use `go test -count=1`
  when fresh test execution is required without invalidating compiled packages.
  Reserve isolated temporary caches strictly for explicit cold-cache or
  dependency-acquisition checks (record reason, exact paths, and disposal owner),
  and force `-a` on affected packages if external C libraries change under CGO.

For required file copies, prefer verified same-filesystem copy-on-write support
(APFS cloning on macOS or reflinks on a supporting Linux filesystem). Record an
unsupported fallback as a full copy; do not assume savings from the OS name or
`--reflink=auto`. Directory copies or hardlinked writable files do not replace
registered Git worktrees. Partial clones such as `--filter=blob:none` are optional
for new repositories when on-demand history access is acceptable; they do not
reduce materialized checkout files or build output.

## Checkpoint And Evidence Pushes

Before pushing a durable checkpoint or evidence packet, refresh live open-PR head
repository/branch mappings for the destination and relevant upstream repositories,
including fork, draft, and stacked PRs. Classify the actual diff and destination;
an evidence-only commit on an open PR's head
still advances that PR. If PR-head status is uncertain, preserve the ordinary CI
path. Branch names and the absence of a local PR record do not establish that a
push is outside a PR.

For a non-PR checkpoint or evidence publication, prefer a repository-supported
CI-skip mechanism when policy permits and no required validation depends on that
push. Check the relevant workflow triggers: a skip trailer may not suppress every
workflow. Batch related evidence rather than launching duplicate validation for
each checkpoint, and record the classification, skip mechanism, and original
runtime/harness/source bindings in the handoff. This does not waive required
checks on implementation PRs or artifact-only PRs. If the branch later becomes
a PR head, obtain the required current-head CI; a skipped run is not a passing
gate. Do not change workflows or cancel other lanes' runs merely to enable this.

## Hosted CI Capacity And Push Batching

Treat scarce hosted runners as a shared resource separate from agent and local
test concurrency. When a graph has overlapping PRs or CI queues are material,
inspect push and PR triggers, platform matrices, run attempts and required
checks before choosing an intervention. Use the read-only timing inventory and
the cancellation/coverage safeguards in [CI capacity](references/ci-capacity.md).
Measure job creation-to-start separately from execution and verify dependencies;
queued work is pending, not a failure or proof of a particular account limit.

When an independently useful patch is stable, its focused behavior test passes,
and the local pre-push gate is green (formatting clean via `gofmt -l`, `go vet`
or linter clean, affected package tests passing, and doc-contract checks clean
when docs/specs changed), push that commit and open or update its
PR (keeping incomplete iterations in Draft PRs to avoid burning heavy CI
matrices, holding non-urgent pushes/rebases while `@codex review` is pending,
and opting into `[ci full]` / `ci:full` when touching high-risk
OS/mmap/durability/format internals or final qualification).
PR promptly. Verify that CI started on the intended SHA. Run the broader suite
and workload qualification alongside CI and post the results on the same PR.
Merge each qualified increment as soon as its own dependencies and gates clear.
When delivery stalls, compare commit-to-PR time with CI queue and run time.

Give workers their normal provisional construction grants. Coordinate graph-owned
pushes: batch compatible fixes, evidence and base syncs into a coherent candidate,
and avoid redundant intermediate pushes whose only purpose is a fresh CI cycle.
Do not delay a needed durable checkpoint, usable predecessor snapshot, mature
critical-path head, or required current-head qualification merely to wait for an
idle runner or another PR. Continue independent local work while CI runs. A draft
PR or non-PR branch can still trigger push workflows; verify, do not assume it is
free. Apply existing safe CI-skip rules only to eligible non-PR checkpoints.

An owned run may be canceled only when its exact candidate is confirmed
superseded, it is not needed as evidence, and its verified replacement and scope
satisfy the safeguards in the reference. Never cancel another lane's work or
protected-branch/merge-queue qualification to create capacity. For an authorized
CI improvement, prefer workflow-specific, event- and branch-scoped cancellation
of superseded work, with protected events isolated and current-head checks
preserved. Review coverage, existing CI-optimization owners, and source-bound
timing before changing platform matrices, caches, triggers, or runner capacity.

## Conservative Execution Budget

Optimize for verified progress toward the agreed parent outcome per usage window.

- Default to **one active subagent when useful work can run in parallel**,
  otherwise zero. The coordinator handles live inventory, DAG/state updates,
  straightforward diagnosis, integration, and merge-authority allocation. A
  delegated PR finalizer owns its assigned PR's active readiness loop and may
  merge it only when given explicit per-PR authority.
- Raise to **two active subagents** only when two ready assignments are independent,
  use isolated worktrees for writes, have disjoint contract/conflict surfaces, and each is
  expected to save substantial elapsed time. Two is the normal hard ceiling.
- Never use three or more concurrent subagents unless the user explicitly opts
  into high-concurrency execution for the current graph.
  An explicit request to fan out across more than two safe independent workstreams
  supplies that opt-in; use only the justified lanes and available resource budget.
  Preserve the one/two-worker defaults when no such direction exists.
- Choose ready assignments by their dependencies and conflict surfaces, not the
  number of issues. Several workers may own independent slices of one node
  within this budget; keep one integration and acceptance owner for the node.
  Follow **Parallel Slices Within A Node** below. Reuse slice workers for their
  fix loops; do not duplicate implementation, expensive runs, or evidence.
- Do not delegate inventory, status polling, simple CI log extraction, tracker
  edits, branch synchronization, or merge commands as standalone work. PR
  finalization is active ownership, not an agent assigned only to wait for CI;
  a merge may be the final action of an explicitly authorized end-to-end
  finalization assignment.
- Start the highest-priority dependent node provisionally against recorded
  exact predecessor snapshots once their contracts are `dependency-ready`.
  Pending predecessor CI/review or an unmerged PR is not a start blocker.
  Mark the lane provisional,
  keep it unmergeable, and separate reusable construction/implementation from
  merge-identity-bound evidence. Resync and revalidate after the predecessor
  merges; discard or rerun candidate-bound outputs that cannot survive the new
  identity.
- Do not duplicate evidence. If exact-head CI or a worker already ran a broad
  suite, reviewers run only bounded tests that target a concrete risk.
- Reuse completed workers for their fix loops. Stop blocked, capacity-starved,
  or unnecessary work through the available lifecycle tools. Close/release agents
  when supported; interruption alone does not prove a runtime slot was freed.
  In Codex, restart an idle or completed worker with `followup_task`;
  `send_message` alone does not restart it. Record a runtime grant as queued
  until the worker confirms execution started; sending the grant is not evidence
  that a test or implementation is running.
- Do not keep an agent pending for model capacity. After one capacity error or
  two minutes without starting useful work, stop its work and perform the task
  locally when possible. Do not automatically substitute another model. For
  an internal review gate, use the documented mock subagent fallback below.
  If target policy explicitly requires a separately independent reviewer,
  keep that gate outstanding until such a reviewer is available.
- Time-box delegated read/review work to about 10 minutes. Treat about 25
  minutes without visible implementation progress as a checkpoint, not a
  push, review, or handoff boundary. Request a concise status once; stop only
  when the worker is blocked, outside scope, or no longer useful.
- Prioritize the critical path; use its unavoidable waits for useful independent
  research, prototypes, and tests within these limits. Available slots alone do
  not justify work, and measurement exclusivity does not serialize all exploration.

## Parallel Slices Within A Node

Split a node when genuinely independent work can advance its outcome concurrently.
In existing graph state and worker handoffs, name each slice's deliverable,
source/contract snapshot, prerequisites, owned files and worktree, required
evidence, integration owner, and acceptance boundary. Each writer uses an isolated
worktree; the integration owner alone changes the canonical candidate and accepts
the combined packet. Coordinate shared seams before conflicting edits.

Source/causal review, reproduction narrowing, test design, and independent client
or harness preparation may run alongside one another or a repair. An unresolved
cause permits bounded diagnosis and reusable preparation, not a speculative
causal production fix before the issue's reproduction/decision gate. Start usable
downstream preparation without waiting for unrelated repair merges; retain actual
contract dependencies and final qualification/merge gates. A reviewer consumes a
pinned candidate; later relevant edits require reassessing that review.

Separate source ownership from runtime ownership. Give each expensive reproduction,
benchmark, or retained-evidence run one execution owner and share its artifacts;
parallel slices do not authorize duplicate runs or waive resource/isolation rules.
Integrate useful slices into the coherent issue packet rather than creating a PR
or delivery gate for every worker. A slice handoff does not complete the node.
Apply the concurrency budget and stricter repository/scientific restrictions;
intra-ticket parallelism is not unlimited fanout or new execution authority.

## Asynchronous Disk Cleanup

**Delete released local worktrees and disposable outputs during execution.**
Make the release decision when a test or benchmark stage ends, a candidate is
retired or superseded, a PR merges, or a lane stops. Assign exact paths to one
owner and reclaim each released path in that batch, even while related evidence
review, CI, or merge is pending. Apply this to disposable DBs, generated datasets,
binaries, and staging. Keep only required evidence and unique work. Verify the
durable location and record why it must be retained. Pushed source refs and
reproducible input recipes normally suffice for recovery.
Delete disposable outputs in place after verification of their release.
Active descendants, dirty or unpushed work, primary checkouts, and required
scientific/review evidence remain protected. A blocked remote-branch deletion
does not block eligible local worktree or output deletion.

Use one direct-child `gpt-6.2-sol` cleanup agent for sizeable released batches
while useful graph work continues. Read
[references/disk-cleanup.md](references/disk-cleanup.md) before assigning it and
use the cleanup template in `references/worker-prompts.md`. It counts toward the
existing concurrency budget; queue cleanup when slots are occupied. Batch and
reuse this role instead of spawning a cleaner after every command. If delegation
is unavailable or only cleanup remains, finish the eligible batch locally.

Register large paths and their expected release events when allocating them.
At each release event (stage completion, PR merge, candidate retirement, or
stopped worker), immediately delete no-longer-needed checkouts/worktrees (and
close/release finished worker runtimes that hold harness-managed worktrees),
delete their per-lane `TMPDIR`/`GOTMPDIR` roots and verified disposable DBs
(including remote benchmark host data directories such as `treedb_data/` after
reopen/evidence checks), and run live-safe LRU pruning on the persistent shared
agent `GOCACHE` via `scripts/gocache_prune.py` (default `--max-gb 10
--target-gb 6 --min-age-seconds 7200`, or `--max-gb 8 --target-gb 5` on laptops
with `< 50 GiB` free) so hot stdlib/`-race`/dependency artifacts stay warm while
superseded large `.a` archives are bounded. Sweep remaining released paths and
any orphaned ad-hoc `/tmp/*-gocache` directories at closeout (only wipe an
entire cache with `go clean -cache` when zero consumers are active and an
explicit exception or full reset is needed).
Record a concrete consumer, evidence requirement, or blocker for any large
path still present. Route helper-skill post-merge cleanup to the same owner.
Verify deletion, worktree deregistration, or cleared build entries before
marking cleanup complete. Use an exposed subagent for cleanup that runs
alongside execution. Collect its outcome before the final report.

