# Worker prompt templates

Replace every `<...>`. Remove lines that do not apply. State facts the worker cannot discover quickly, and leave out general advice.

## Implementation worker

`Agent(subagent_type="graph-worker", description="Implement #<N>", prompt=...)`

```text
Implement issue #<N> in <OWNER>/<REPO>.

Worktree: <ABSOLUTE_PATH> (branch <BRANCH>, base <BASE_REF> at <BASE_SHA>). Work only there. cd does not persist, so use absolute paths or git -C.
You own: <FILES>. Do not edit: <FILES_OWNED_BY_OTHERS>.
Outcome: <OBSERVABLE_RESULT>. Out of scope: <NON_GOALS>.
Predecessor contract: <SNAPSHOT_OR_NONE>.
Policy files to read first: <AGENTS_MD_PATHS>.

Checks: <EXACT_COMMANDS>. For a bug, record the failure on unfixed code first.
Before pushing non-trivial changes (concurrency/locks/atomics, cache eviction/accounting, formats, state machines, or >50 non-test LOC), commit locally and audit `git diff <BASE_SHA>..HEAD` against `github-pr-mergeable`'s 5-point boundary checklist (`0/-1/MaxInt64/nil`/skewed-shard inputs, per-lock/foreground bounds + `Close()`/`WaitGroup` races, reservation vs resident accounting, cross-file/skill-parity blast radius, and PR CI `-run` regex coverage for new or modified `Test*` functions).
Go commands run on <LEASED_HOST> with -p=<N>. The coordinator holds the compute lease <LEASE_ID>. Do not build Go on the laptop.
TreeDB tools are deferred. Load them with ToolSearch, for example select:mcp__treedb__search_code,mcp__treedb__find_symbol. They index pushed commits only, so read your worktree directly for local edits.

Push the branch and open a draft PR linking the issue. Do not merge, request external reviews, spawn agents or call register_turn.
Stop and report if <STOP_CONDITIONS>, or if the issue's premise turns out to be wrong.

Report: head SHA, PR URL, files changed, each check with its actual result, anything skipped, and open risks.
```

## PR repair worker

Prefer `SendMessage` to the worker that wrote the PR, since it still has the context.

```text
Repair PR #<N> at head <SHA> in <ABSOLUTE_PATH>.
Load and follow `claude-issue-graph-executor/SKILL.md` (including its minimal-boundary, dual-invariant, and pre-push hold rules).
Findings: <LIST_WITH_THREAD_IDS_AND_LOG_EXCERPTS>.
Check each finding against the code. Fix valid ones (preferring minimal fail-closed boundaries over rewriting untouched subsystems, and verifying both termination under zero-progress churn and full-scale completeness without magic-number cutoffs), and answer invalid ones with evidence. Look for the same mistake elsewhere in the diff.
Before pushing non-trivial repairs (concurrency/locks/atomics, cache eviction/accounting, formats, state machines, or >50 non-test LOC), commit locally and audit `git diff <BASE_SHA>..HEAD` against `github-pr-mergeable`'s 5-point boundary checklist (`0/-1/MaxInt64/nil`/skewed-shard inputs, per-lock/foreground bounds + `Close()`/`WaitGroup` races, reservation vs resident accounting, cross-file/skill-parity blast radius, and PR CI `-run` regex coverage for new or modified `Test*` functions).
If `finding_head_count >= 2` (across Codex, `treedb-autoreview`, or CodeRabbit) or the repair exceeds `30` non-test LOC of concurrency/state-machine/subprocess logic, commit locally (`DO NOT git push`) and return the candidate SHA to the coordinator for fresh-context `graph-reviewer` review before pushing. Otherwise, make one push containing all fixes. Report the new SHA, the disposition of each finding, and check results.
```

## Independent reviewer

`Agent(subagent_type="graph-reviewer", description="Review PR #<N>", prompt=...)`

Do not include your own conclusions.

```text
Review <PR_OR_ISSUE> in <OWNER>/<REPO>. Do not edit files, commit, push, comment or spawn agents.

Worktree: <ABSOLUTE_PATH>. Base <BASE_SHA>, head <HEAD_SHA>. Confirm the head before starting.
Requirements: <REQUIREMENTS>. Policy: <AGENTS_MD_PATHS>. Raw evidence: <PATHS_OR_OUTPUT>.

Read the diff and the code around it. Look for wrong behavior, missing error handling, unsafe concurrency, broken compatibility, and tests that would pass without the change.
For each finding give the file and line, the input or state that triggers it, and the wrong result. Leave out style preferences.

Finish with this record:
review_mode: INTERNAL_SUBAGENT_REVIEW
model: <actual model or unknown>
base_sha / head_sha:
reviewed_paths_and_claims:
checks_performed:
findings_and_dispositions:
disposition: ACCEPT | REJECT
candidate_edits_by_reviewer: false
```

## Ticket readiness reviewer

```text
Check whether these issue drafts can be implemented without further decisions: <PATHS>.
Source is <ABSOLUTE_PATH> at <SHA>. Do not edit anything.
For each ticket return READY or NOT READY, the first test or edit you would make, undecided points that change the design, and any file overlap between tickets. Verify that named files and symbols exist.
```

## Flake repair worker

Use the implementation template on a branch from `origin/<BASE>`, and add:

```text
Failing test: <NAME>. Job: <URL>, attempt <N>. Log excerpt: <EXCERPT>.
First search issues and PRs for this test name. If someone already owns a fix, report the link and stop.
Reproduce it before changing anything. Fix the cause. Do not skip the test, loosen its assertion or add a sleep.
```
