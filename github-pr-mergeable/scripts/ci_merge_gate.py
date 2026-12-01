#!/usr/bin/env python3
"""Fail-closed exact-head PR CI merge gate and base-branch/sweep CI auditor.

Stdlib-only Python 3.10+ helper using authenticated `gh api`. Never mutates
GitHub state, never merges, and never reruns or cancels workflows.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from typing import Any


REPO_RE = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
SHA40_RE = re.compile(r"^[0-9a-fA-F]{40}$")
RUN_JOB_URL_RE = re.compile(r"/actions/runs/(\d+)/job/(\d+)")

FAILING_CONCLUSIONS = {
    "failure",
    "timed_out",
    "startup_failure",
    "cancelled",
    "action_required",
    "stale",
}
BASE_FAILING_CONCLUSIONS = {
    "failure",
    "timed_out",
    "startup_failure",
}
PENDING_STATUSES = {
    "queued",
    "in_progress",
    "waiting",
    "pending",
    "requested",
}
NON_FAILING_ADVISORY_CONCLUSIONS = {
    "success",
    "skipped",
    "neutral",
}
SWEEP_NAME_TOKENS = ("sweep", "ci", "matrix", "test")


def _is_aggregate_gate(name: str) -> bool:
    lower = (name or "").strip().lower()
    return "ci gate" in lower or "full sweep gate" in lower


def _extract_run_and_job_id(check: dict[str, Any]) -> tuple[int | None, int | None]:
    url = str(check.get("details_url") or check.get("html_url") or "")
    match = RUN_JOB_URL_RE.search(url)
    if match:
        return int(match.group(1)), int(match.group(2))
    raw_id = check.get("id")
    if isinstance(raw_id, int) and raw_id > 0:
        return None, raw_id
    return None, None


def _gh_json(args: list[str]) -> Any:
    proc = subprocess.run(
        ["gh", *args],
        check=False,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.strip() or f"gh {' '.join(args)} failed")
    return json.loads(proc.stdout)


def _check_runs(repo: str, head: str, fetch: Any = None) -> list[dict[str, Any]]:
    fetch = fetch or _gh_json
    runs: list[dict[str, Any]] = []
    page = 1
    while True:
        payload = fetch(["api", f"repos/{repo}/commits/{head}/check-runs?per_page=100&page={page}"])
        if not isinstance(payload, dict):
            raise RuntimeError("GitHub check-runs response was not an object")
        items = payload.get("check_runs")
        if not isinstance(items, list):
            raise RuntimeError("GitHub check-runs array was malformed")
        runs.extend(item for item in items if isinstance(item, dict))
        if len(items) < 100:
            return runs
        page += 1


def _commit_statuses(repo: str, head: str, fetch: Any = None) -> list[dict[str, Any]]:
    fetch = fetch or _gh_json
    statuses: list[dict[str, Any]] = []
    page = 1
    while True:
        payload = fetch(["api", f"repos/{repo}/commits/{head}/status?per_page=100&page={page}"])
        if not isinstance(payload, dict):
            raise RuntimeError("GitHub commit status response was not an object")
        items = payload.get("statuses")
        if not isinstance(items, list):
            raise RuntimeError("GitHub commit statuses array was malformed")
        statuses.extend(item for item in items if isinstance(item, dict))
        if len(items) < 100:
            return statuses
        page += 1


def _workflow_runs_for_head(repo: str, head: str, fetch: Any = None) -> list[dict[str, Any]]:
    fetch = fetch or _gh_json
    payload = fetch(["api", f"repos/{repo}/actions/runs?head_sha={head}&per_page=100"])
    if not isinstance(payload, dict):
        raise RuntimeError("GitHub workflow runs response was not an object")
    items = payload.get("workflow_runs")
    if not isinstance(items, list):
        raise RuntimeError("GitHub workflow_runs array was malformed")
    return [item for item in items if isinstance(item, dict)]


def _workflow_runs_for_branch(repo: str, branch: str, fetch: Any = None) -> list[dict[str, Any]]:
    fetch = fetch or _gh_json
    payload = fetch(["api", f"repos/{repo}/actions/runs?branch={branch}&per_page=20"])
    if not isinstance(payload, dict):
        raise RuntimeError("GitHub branch workflow runs response was not an object")
    items = payload.get("workflow_runs")
    if not isinstance(items, list):
        raise RuntimeError("GitHub branch workflow_runs array was malformed")
    return [item for item in items if isinstance(item, dict)]


def _run_jobs(repo: str, run_id: int, fetch: Any = None) -> list[dict[str, Any]]:
    fetch = fetch or _gh_json
    jobs: list[dict[str, Any]] = []
    page = 1
    while True:
        payload = fetch(["api", f"repos/{repo}/actions/runs/{run_id}/jobs?per_page=100&page={page}"])
        if not isinstance(payload, dict):
            raise RuntimeError("GitHub run jobs response was not an object")
        items = payload.get("jobs")
        if not isinstance(items, list):
            raise RuntimeError("GitHub run jobs array was malformed")
        jobs.extend(item for item in items if isinstance(item, dict))
        if len(items) < 100:
            return jobs
        page += 1


def classify_pr_ci(
    data: dict[str, Any],
    *,
    repo: str,
    head: str,
    acknowledge_advisory_check_ids: set[int] | None = None,
    allow_no_ci: bool = False,
) -> dict[str, Any]:
    ack_ids = acknowledge_advisory_check_ids or set()
    head_l = head.lower()
    pull = data.get("pull") or {}
    live_state = str(pull.get("state") or "").lower()
    live_head = str(((pull.get("head") or {}).get("sha")) or "").lower()
    is_draft = bool(pull.get("draft"))
    mergeable = pull.get("mergeable")
    mergeable_state = str(pull.get("mergeable_state") or "").lower()
    base_branch = str(((pull.get("base") or {}).get("ref")) or "")

    check_runs = [c for c in (data.get("check_runs") or []) if isinstance(c, dict)]
    statuses = [s for s in (data.get("statuses") or []) if isinstance(s, dict)]
    workflow_runs = [r for r in (data.get("workflow_runs") or []) if isinstance(r, dict)]

    base_result: dict[str, Any] = {
        "head": head_l,
        "live_head": live_head,
        "base_branch": base_branch,
        "pr_state": live_state,
        "is_draft": is_draft,
        "mergeable": mergeable,
        "mergeable_state": mergeable_state,
        "check_run_count": len(check_runs),
        "status_count": len(statuses),
        "workflow_run_count": len(workflow_runs),
        "failing_checks": [],
        "pending_checks": [],
        "acknowledged_advisory_check_ids": [],
    }

    if live_state != "open":
        return {
            **base_result,
            "pr_ci_clean": False,
            "pr_ci_state": "closed",
            "action": f"PR is not open (state={live_state}); do not merge",
        }
    if live_head != head_l:
        return {
            **base_result,
            "pr_ci_clean": False,
            "pr_ci_state": "superseded",
            "action": f"PR head moved from {head_l} to {live_head}; re-inventory and revalidate on the live head",
        }
    if is_draft:
        return {
            **base_result,
            "pr_ci_clean": False,
            "pr_ci_state": "draft",
            "action": "PR is still a draft; mark Ready for review and obtain full PR CI before merging",
        }
    if mergeable is False or mergeable_state == "dirty":
        return {
            **base_result,
            "pr_ci_clean": False,
            "pr_ci_state": "conflicting",
            "action": "PR has merge conflicts with base branch; rebase/resolve conflicts and rerun CI",
        }

    if not check_runs and not statuses and not workflow_runs:
        if allow_no_ci:
            return {
                **base_result,
                "pr_ci_clean": True,
                "pr_ci_state": "no_ci_allowed",
                "action": "no CI configured and --allow-no-ci explicitly set",
            }
        return {
            **base_result,
            "pr_ci_clean": False,
            "pr_ci_state": "no_checks",
            "action": "zero CI checks/workflows found on exact head; wait for CI to register or inspect workflow triggers",
        }

    failing_checks: list[dict[str, Any]] = []
    pending_checks: list[dict[str, Any]] = []
    acked: list[int] = []

    for run in workflow_runs:
        r_status = str(run.get("status") or "").lower()
        r_conc = str(run.get("conclusion") or "").lower()
        r_name = str(run.get("name") or run.get("display_title") or "workflow")
        r_id = run.get("id")
        r_url = str(run.get("html_url") or "")
        if r_status != "completed":
            pending_checks.append({
                "kind": "workflow_run",
                "name": r_name,
                "run_id": r_id,
                "status": r_status,
                "url": r_url,
            })
        elif r_conc in FAILING_CONCLUSIONS:
            failing_checks.append({
                "kind": "workflow_run",
                "name": r_name,
                "run_id": r_id,
                "job_id": None,
                "conclusion": r_conc,
                "url": r_url,
                "log_cmd": f"gh run view {r_id} --repo {repo} --log-failed" if r_id else None,
            })

    for check in check_runs:
        name = str(check.get("name") or "")
        status = str(check.get("status") or "").lower()
        conclusion = str(check.get("conclusion") or "").lower()
        check_id = check.get("id")
        url = str(check.get("details_url") or check.get("html_url") or "")
        run_id, job_id = _extract_run_and_job_id(check)
        is_gate = _is_aggregate_gate(name)

        if status != "completed":
            pending_checks.append({
                "kind": "check_run",
                "name": name,
                "check_id": check_id,
                "run_id": run_id,
                "job_id": job_id,
                "status": status,
                "url": url,
            })
            continue

        if is_gate and conclusion != "success":
            failing_checks.append({
                "kind": "check_run",
                "name": name,
                "check_id": check_id,
                "run_id": run_id,
                "job_id": job_id,
                "conclusion": conclusion or "missing",
                "url": url,
                "reason": "aggregate gate check did not succeed on Ready PR",
                "log_cmd": f"gh api /repos/{repo}/actions/jobs/{job_id}/logs" if job_id else None,
            })
            continue

        if conclusion in FAILING_CONCLUSIONS:
            if isinstance(check_id, int) and check_id in ack_ids and not is_gate:
                acked.append(check_id)
                continue
            failing_checks.append({
                "kind": "check_run",
                "name": name,
                "check_id": check_id,
                "run_id": run_id,
                "job_id": job_id,
                "conclusion": conclusion,
                "url": url,
                "log_cmd": f"gh api /repos/{repo}/actions/jobs/{job_id}/logs" if job_id else None,
            })
            continue

        if conclusion not in NON_FAILING_ADVISORY_CONCLUSIONS:
            failing_checks.append({
                "kind": "check_run",
                "name": name,
                "check_id": check_id,
                "run_id": run_id,
                "job_id": job_id,
                "conclusion": conclusion or "unknown",
                "url": url,
                "log_cmd": f"gh api /repos/{repo}/actions/jobs/{job_id}/logs" if job_id else None,
            })

    # Commit statuses: keep latest entry per context (API returns newest first).
    seen_contexts: set[str] = set()
    for st in statuses:
        ctx = str(st.get("context") or "")
        if not ctx or ctx in seen_contexts:
            continue
        seen_contexts.add(ctx)
        state = str(st.get("state") or "").lower()
        url = str(st.get("target_url") or "")
        if state == "pending":
            pending_checks.append({
                "kind": "status_context",
                "name": ctx,
                "status": state,
                "url": url,
            })
        elif state in {"failure", "error"}:
            failing_checks.append({
                "kind": "status_context",
                "name": ctx,
                "conclusion": state,
                "url": url,
                "log_cmd": None,
            })

    base_result["failing_checks"] = failing_checks
    base_result["pending_checks"] = pending_checks
    base_result["acknowledged_advisory_check_ids"] = sorted(acked)

    if failing_checks:
        return {
            **base_result,
            "pr_ci_clean": False,
            "pr_ci_state": "failing",
            "action": (
                "HARD BLOCK: inspect failing job logs immediately via log_cmd; fix in-scope/PR-caused errors "
                "causally before merging, or if proven unrelated flake, preserve evidence, spawn a parallel "
                "origin/main flake-repair workstream, and obtain green latest-head CI before merging"
            ),
        }
    if pending_checks:
        return {
            **base_result,
            "pr_ci_clean": False,
            "pr_ci_state": "pending",
            "action": "HARD BLOCK: wait for all pending exact-head checks/workflows (including CI Gate) to complete before merging",
        }
    return {
        **base_result,
        "pr_ci_clean": True,
        "pr_ci_state": "clean",
        "action": "all exact-head PR checks and workflows completed cleanly",
    }


def classify_base_ci(
    runs: list[dict[str, Any]],
    *,
    repo: str,
    base_branch: str,
    jobs_by_run: dict[int, list[dict[str, Any]]] | None = None,
    fetch_jobs: Any = None,
) -> dict[str, Any]:
    grouped: dict[tuple[str, str], list[dict[str, Any]]] = {}
    for run in runs:
        if not isinstance(run, dict):
            continue
        event = str(run.get("event") or "").lower()
        wf_name = str(run.get("name") or "")
        if event == "push":
            grouped.setdefault((wf_name, event), []).append(run)
        elif event in {"schedule", "workflow_dispatch"}:
            if any(tok in wf_name.lower() for tok in SWEEP_NAME_TOKENS):
                grouped.setdefault((wf_name, event), []).append(run)

    base_pending: list[dict[str, Any]] = []
    base_failures: list[dict[str, Any]] = []
    inspected_runs: list[dict[str, Any]] = []

    for (wf_name, event), group in sorted(grouped.items()):
        # Sort newest first by created_at (fallback id).
        ordered = sorted(
            group,
            key=lambda r: (str(r.get("created_at") or ""), int(r.get("id") or 0)),
            reverse=True,
        )
        newest = ordered[0]
        newest_status = str(newest.get("status") or "").lower()
        if newest_status != "completed":
            base_pending.append({
                "run_id": newest.get("id"),
                "workflow_name": wf_name,
                "event": event,
                "head_sha": newest.get("head_sha"),
                "status": newest_status,
                "url": newest.get("html_url"),
            })
        completed = [r for r in ordered if str(r.get("status") or "").lower() == "completed"]
        if not completed:
            continue
        latest_done = completed[0]
        conc = str(latest_done.get("conclusion") or "").lower()
        run_id = int(latest_done.get("id") or 0)
        inspected_runs.append({
            "run_id": run_id,
            "workflow_name": wf_name,
            "event": event,
            "head_sha": latest_done.get("head_sha"),
            "conclusion": conc,
            "url": latest_done.get("html_url"),
        })
        if conc not in BASE_FAILING_CONCLUSIONS:
            continue

        if jobs_by_run is not None:
            jobs = jobs_by_run.get(run_id, [])
        elif fetch_jobs is not None and run_id:
            jobs = fetch_jobs(repo, run_id)
        else:
            jobs = []

        failed_jobs = []
        for job in jobs:
            j_conc = str(job.get("conclusion") or "").lower()
            if j_conc in BASE_FAILING_CONCLUSIONS:
                job_id = job.get("id")
                failed_jobs.append({
                    "job_id": job_id,
                    "job_name": job.get("name"),
                    "conclusion": j_conc,
                    "url": job.get("html_url"),
                    "log_cmd": f"gh api /repos/{repo}/actions/jobs/{job_id}/logs" if job_id else None,
                })
        base_failures.append({
            "run_id": run_id,
            "workflow_name": wf_name,
            "event": event,
            "head_sha": latest_done.get("head_sha"),
            "conclusion": conc,
            "url": latest_done.get("html_url"),
            "failed_jobs": failed_jobs,
        })

    base_ci_clean = len(base_failures) == 0
    if base_failures:
        base_ci_state = "failing"
        base_action = (
            f"BASE BRANCH '{base_branch}' CI IS FAILING: inspect failed_jobs via log_cmd; "
            "if caused by a graph/in-scope merge, repair causally on origin/"
            f"{base_branch} immediately before stacking more merges; if an unrelated flaky test, "
            f"dispatch an async parallel flake-repair workstream off origin/{base_branch}"
        )
    elif base_pending:
        base_ci_state = "pending"
        base_action = f"latest workflow run on '{base_branch}' is still running; verify it finishes green"
    else:
        base_ci_state = "clean"
        base_action = f"latest inspected '{base_branch}' push and sweep CI runs are clean"

    return {
        "base_branch": base_branch,
        "base_ci_clean": base_ci_clean,
        "base_ci_state": base_ci_state,
        "base_action": base_action,
        "base_inspected_runs": inspected_runs,
        "base_pending_runs": base_pending,
        "base_failures": base_failures,
    }


def fetch_and_evaluate(args: argparse.Namespace) -> dict[str, Any]:
    result: dict[str, Any] = {"repo": args.repo}
    base_branch = args.base_branch

    if args.pr is not None:
        pull = _gh_json(["api", f"repos/{args.repo}/pulls/{args.pr}"])
        if not base_branch:
            base_branch = str(((pull.get("base") or {}).get("ref")) or "")
        pr_data = {
            "pull": pull,
            "check_runs": _check_runs(args.repo, args.head),
            "statuses": _commit_statuses(args.repo, args.head),
            "workflow_runs": _workflow_runs_for_head(args.repo, args.head),
        }
        pr_res = classify_pr_ci(
            pr_data,
            repo=args.repo,
            head=args.head,
            acknowledge_advisory_check_ids=set(args.acknowledge_advisory_check_id),
            allow_no_ci=args.allow_no_ci,
        )
        result.update(pr_res)

    if base_branch:
        runs = _workflow_runs_for_branch(args.repo, base_branch)
        base_res = classify_base_ci(
            runs,
            repo=args.repo,
            base_branch=base_branch,
            fetch_jobs=_run_jobs,
        )
        result.update(base_res)

    if args.pr is not None:
        clean = bool(result.get("pr_ci_clean")) and (
            not args.require_clean_base or bool(result.get("base_ci_clean", True))
        )
    else:
        clean = bool(result.get("base_ci_clean"))

    result["clean"] = clean
    return result


def self_test() -> None:
    repo = "snissn/gomap"
    head = "a" * 40

    def mk_pull(**overrides: Any) -> dict[str, Any]:
        p = {
            "state": "open",
            "draft": False,
            "mergeable": True,
            "mergeable_state": "clean",
            "head": {"sha": head},
            "base": {"ref": "main"},
        }
        p.update(overrides)
        return p

    # (a) Clean Ready PR + clean base -> clean
    pr_clean = classify_pr_ci(
        {
            "pull": mk_pull(),
            "check_runs": [
                {"id": 1, "name": "preflight (gofmt + scope)", "status": "completed", "conclusion": "success"},
                {"id": 2, "name": "draft preflight (vet + compile)", "status": "completed", "conclusion": "skipped"},
                {"id": 3, "name": "test (linux)-0", "status": "completed", "conclusion": "success"},
                {"id": 4, "name": "CI Gate", "status": "completed", "conclusion": "success"},
                {"id": 5, "name": "CodeRabbit", "status": "completed", "conclusion": "neutral"},
            ],
            "statuses": [{"context": "Devin Review", "state": "success"}],
            "workflow_runs": [{"id": 100, "name": "CI", "status": "completed", "conclusion": "success"}],
        },
        repo=repo,
        head=head,
    )
    assert pr_clean["pr_ci_clean"] is True and pr_clean["pr_ci_state"] == "clean", pr_clean

    # (b) CI Gate IN_PROGRESS while shards are green -> pending
    pr_pending = classify_pr_ci(
        {
            "pull": mk_pull(),
            "check_runs": [
                {"id": 3, "name": "test (linux)-0", "status": "completed", "conclusion": "success"},
                {"id": 4, "name": "CI Gate", "status": "in_progress", "conclusion": None},
            ],
            "statuses": [],
            "workflow_runs": [{"id": 100, "name": "CI", "status": "in_progress", "conclusion": None}],
        },
        repo=repo,
        head=head,
    )
    assert pr_pending["pr_ci_clean"] is False and pr_pending["pr_ci_state"] == "pending", pr_pending

    # (c) Draft PR and skipped CI Gate on Ready PR -> blocked
    pr_draft = classify_pr_ci({"pull": mk_pull(draft=True), "check_runs": [], "statuses": [], "workflow_runs": []}, repo=repo, head=head)
    assert pr_draft["pr_ci_clean"] is False and pr_draft["pr_ci_state"] == "draft", pr_draft

    pr_skipped_gate = classify_pr_ci(
        {
            "pull": mk_pull(),
            "check_runs": [{"id": 4, "name": "CI Gate", "status": "completed", "conclusion": "skipped"}],
            "statuses": [],
            "workflow_runs": [],
        },
        repo=repo,
        head=head,
    )
    assert pr_skipped_gate["pr_ci_clean"] is False and pr_skipped_gate["pr_ci_state"] == "failing", pr_skipped_gate

    # (d) Head SHA mismatch -> superseded
    pr_sup = classify_pr_ci({"pull": mk_pull(head={"sha": "b" * 40}), "check_runs": [], "statuses": [], "workflow_runs": []}, repo=repo, head=head)
    assert pr_sup["pr_ci_clean"] is False and pr_sup["pr_ci_state"] == "superseded", pr_sup

    # (e) Failed check run -> failing with job_id and log_cmd
    pr_fail = classify_pr_ci(
        {
            "pull": mk_pull(),
            "check_runs": [
                {
                    "id": 999,
                    "name": "test (linux)-9",
                    "status": "completed",
                    "conclusion": "failure",
                    "details_url": "https://github.com/snissn/gomap/actions/runs/46695417440/job/142814635266",
                },
                {"id": 4, "name": "CI Gate", "status": "in_progress", "conclusion": None},
            ],
            "statuses": [],
            "workflow_runs": [],
        },
        repo=repo,
        head=head,
    )
    assert pr_fail["pr_ci_clean"] is False and pr_fail["pr_ci_state"] == "failing", pr_fail
    assert pr_fail["failing_checks"][0]["run_id"] == 46695417440
    assert pr_fail["failing_checks"][0]["job_id"] == 142814635266
    assert pr_fail["failing_checks"][0]["log_cmd"] == "gh api /repos/snissn/gomap/actions/jobs/142814635266/logs"

    # (f) Zero checks -> no_checks
    pr_empty = classify_pr_ci({"pull": mk_pull(), "check_runs": [], "statuses": [], "workflow_runs": []}, repo=repo, head=head)
    assert pr_empty["pr_ci_clean"] is False and pr_empty["pr_ci_state"] == "no_checks", pr_empty

    # (g) Failing main push and Full Matrix Sweep -> base_ci_clean=False with failed_jobs
    base_res = classify_base_ci(
        [
            {
                "id": 46695417440,
                "name": "CI",
                "event": "push",
                "status": "completed",
                "conclusion": "failure",
                "head_sha": head,
                "created_at": "2026-12-01T16:47:21Z",
                "html_url": "https://github.com/snissn/gomap/actions/runs/46695417440",
            },
            {
                "id": 46688701945,
                "name": "CI: Full Matrix Sweep",
                "event": "schedule",
                "status": "completed",
                "conclusion": "failure",
                "head_sha": "c" * 40,
                "created_at": "2026-12-01T16:14:13Z",
                "html_url": "https://github.com/snissn/gomap/actions/runs/46688701945",
            },
        ],
        repo=repo,
        base_branch="main",
        jobs_by_run={
            46695417440: [
                {"id": 142814635266, "name": "test (linux)-9", "conclusion": "failure", "html_url": "https://example/job1"},
            ],
            46688701945: [
                {"id": 142789869760, "name": "TreeDB windows-3", "conclusion": "failure", "html_url": "https://example/job2"},
            ],
        },
    )
    assert base_res["base_ci_clean"] is False and base_res["base_ci_state"] == "failing", base_res
    assert len(base_res["base_failures"]) == 2
    assert base_res["base_failures"][0]["failed_jobs"][0]["log_cmd"].endswith("/jobs/142814635266/logs")
    print("ok")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", help="OWNER/REPO")
    parser.add_argument("--pr", type=int, help="Pull request number")
    parser.add_argument("--head", help="Pinned full 40-character PR head SHA")
    parser.add_argument("--base-branch", help="Target base branch to audit (e.g. main)")
    parser.add_argument(
        "--acknowledge-advisory-check-id",
        type=int,
        action="append",
        default=[],
        help="Exact non-gate advisory CheckRun ID already dispositioned by the owner",
    )
    parser.add_argument("--allow-no-ci", action="store_true", help="Allow 0 checks only when repo has no CI policy")
    parser.add_argument(
        "--require-clean-base",
        action="store_true",
        help="With --pr --check, also require base_ci_clean=true to exit 0",
    )
    parser.add_argument("--check", action="store_true", help="Exit 0 iff clean, exit 2 otherwise")
    parser.add_argument("--self-test", action="store_true", help="Run offline unit tests")
    args = parser.parse_args(argv)
    if args.self_test:
        return args
    if not args.repo or not REPO_RE.match(args.repo):
        parser.error("--repo must be OWNER/REPO")
    if args.pr is not None:
        if args.pr <= 0:
            parser.error("--pr must be positive")
        if not args.head or not SHA40_RE.match(args.head):
            parser.error("--head must be a full 40-character hex SHA when --pr is set")
    elif not args.base_branch:
        parser.error("provide --pr (with --head) and/or --base-branch")
    return args


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if args.self_test:
        self_test()
        return 0
    try:
        result = fetch_and_evaluate(args)
    except Exception as exc:  # noqa: BLE001
        print(json.dumps({"clean": False, "error": str(exc)}, indent=2))
        return 2 if args.check else 1
    print(json.dumps(result, indent=2))
    if args.check:
        return 0 if result.get("clean") else 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
