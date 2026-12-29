#!/usr/bin/env python3
"""Unit tests for watch_ci.py early TreeDB Automated Code Review detection and SKIPPED check handling."""

from __future__ import annotations

import json
import sys
import types
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import watch_ci  # noqa: E402


HEAD = "a" * 40
OLD_HEAD = "b" * 40
BASE = "c" * 40


def _marker(commit_sha: str, findings: int, status: str = "completed",
            runner: str = "codex-alpha", model: str = "gpt-6.3-astra") -> str:
    payload = {
        "commit_sha": commit_sha,
        "status": status,
        "findings": findings,
        "runner": runner,
        "model": model,
    }
    return f"<!-- treedb-code-review:v1 {json.dumps(payload)} -->\n### TreeDB Automated Code Review"


def _args(*extra: str):
    return watch_ci.parse_args([
        "--repo", "tree-db/treedb",
        "--pr", "490",
        "--head", HEAD,
        "--base", BASE,
        *extra,
    ])


def _snapshot(checks=None, review_artifacts=None):
    return {
        "pr": {
            "state": "OPEN",
            "url": "https://github.com/tree-db/treedb/pull/490",
            "headRefOid": HEAD,
            "baseRefOid": BASE,
            "baseRefName": "main",
            "baseBranchOid": BASE,
            "isDraft": False,
            "mergeable": "MERGEABLE",
            "reviewDecision": None,
        },
        "checks": checks if checks is not None else [
            {
                "__typename": "CheckRun",
                "databaseId": 101,
                "name": "CI Gate",
                "status": "IN_PROGRESS",
                "conclusion": None,
                "startedAt": "2026-12-17T08:00:00Z",
                "completedAt": None,
                "detailsUrl": "https://example.invalid/check/101",
                "isRequired": True,
                "checkSuite": {"workflowRun": {"databaseId": 999, "runAttempt": 1}},
            }
        ],
        "runs": [],
        "treedb_review_artifacts": review_artifacts or [],
    }


class TestTreeDBAutoReviewEarlyExit(unittest.TestCase):
    def test_findings_on_pinned_head_exits_early_while_ci_pending(self):
        snap = _snapshot(review_artifacts=[{
            "source": "review",
            "id": 555,
            "url": "https://github.com/tree-db/treedb/pull/490#pullrequestreview-555",
            "timestamp": "2026-12-17T08:02:00Z",
            "body": _marker(HEAD, findings=2),
            "commit_id": HEAD,
        }])
        res = watch_ci.evaluate(_args(), snap)
        self.assertIsNotNone(res)
        event, code, details = res
        self.assertEqual(event, "treedb_review_findings")
        self.assertEqual(code, 4)
        self.assertEqual(details["findings"], 2)
        self.assertEqual(details["commit_sha"], HEAD)
        self.assertEqual(details["runner"], "codex-alpha")
        self.assertEqual(details["model"], "gpt-6.3-astra")
        self.assertEqual(details["source"], "review")
        self.assertEqual(details["review_id"], 555)

    def test_findings_on_pinned_head_preempts_ci_failure(self):
        failed_check = {
            "__typename": "CheckRun",
            "databaseId": 102,
            "name": "CI Gate",
            "status": "COMPLETED",
            "conclusion": "FAILURE",
            "startedAt": "2026-12-17T08:00:00Z",
            "completedAt": "2026-12-17T08:03:00Z",
            "detailsUrl": "https://example.invalid/check/102",
            "isRequired": True,
            "checkSuite": {"workflowRun": {"databaseId": 999, "runAttempt": 1}},
        }
        snap = _snapshot(
            checks=[failed_check],
            review_artifacts=[{
                "source": "review",
                "id": 556,
                "url": "https://github.com/tree-db/treedb/pull/490#pullrequestreview-556",
                "timestamp": "2026-12-17T08:02:00Z",
                "body": _marker(HEAD, findings=1),
                "commit_id": HEAD,
            }],
        )
        res = watch_ci.evaluate(_args(), snap)
        self.assertIsNotNone(res)
        self.assertEqual(res[0], "treedb_review_findings")
        self.assertEqual(res[1], 4)

    def test_zero_findings_on_pinned_head_keeps_waiting_for_ci(self):
        snap = _snapshot(review_artifacts=[{
            "source": "comment",
            "id": 777,
            "url": "https://github.com/tree-db/treedb/pull/490#issuecomment-777",
            "timestamp": "2026-12-17T08:02:00Z",
            "body": _marker(HEAD, findings=0),
            "commit_id": "",
        }])
        self.assertIsNone(watch_ci.evaluate(_args(), snap))

    def test_stale_commit_findings_are_ignored(self):
        snap = _snapshot(review_artifacts=[{
            "source": "review",
            "id": 444,
            "url": "https://github.com/tree-db/treedb/pull/490#pullrequestreview-444",
            "timestamp": "2026-12-17T07:55:00Z",
            "body": _marker(OLD_HEAD, findings=3),
            "commit_id": OLD_HEAD,
        }])
        self.assertIsNone(watch_ci.evaluate(_args(), snap))

    def test_latest_marker_for_same_head_wins(self):
        snap = _snapshot(review_artifacts=[
            {
                "source": "review",
                "id": 500,
                "url": "https://example.invalid/review/500",
                "timestamp": "2026-12-17T08:01:00Z",
                "body": _marker(HEAD, findings=2),
                "commit_id": HEAD,
            },
            {
                "source": "comment",
                "id": 501,
                "url": "https://example.invalid/comment/501",
                "timestamp": "2026-12-17T08:05:00Z",
                "body": _marker(HEAD, findings=0),
                "commit_id": "",
            },
        ])
        self.assertIsNone(watch_ci.evaluate(_args(), snap))

    def test_ignore_treedb_review_flag_opts_out(self):
        snap = _snapshot(review_artifacts=[{
            "source": "review",
            "id": 555,
            "url": "https://example.invalid/review/555",
            "timestamp": "2026-12-17T08:02:00Z",
            "body": _marker(HEAD, findings=2),
            "commit_id": HEAD,
        }])
        self.assertIsNone(watch_ci.evaluate(_args("--ignore-treedb-review"), snap))

    def test_malformed_marker_ignored(self):
        snap = _snapshot(review_artifacts=[{
            "source": "review",
            "id": 555,
            "url": "https://example.invalid/review/555",
            "timestamp": "2026-12-17T08:02:00Z",
            "body": "<!-- treedb-code-review:v1 {not-json} -->",
            "commit_id": HEAD,
        }])
        self.assertIsNone(watch_ci.evaluate(_args(), snap))

    def test_rest_fallback_collects_reviews_and_comments(self):
        args = _args()
        responses = {
            f"repos/{args.repo}/pulls/{args.pr}": {
                "state": "open",
                "merged": False,
                "mergeable": True,
                "draft": False,
                "html_url": "https://github.com/tree-db/treedb/pull/490",
                "head": {"sha": HEAD},
                "base": {"sha": BASE, "ref": "main"},
            },
            f"repos/{args.repo}/git/ref/heads/main": {"object": {"sha": BASE}},
            f"repos/{args.repo}/commits/{HEAD}/check-runs?per_page=100": [{"check_runs": []}],
            f"repos/{args.repo}/commits/{HEAD}/status": {"statuses": []},
            f"repos/{args.repo}/pulls/{args.pr}/reviews?per_page=100": [[{
                "id": 888,
                "html_url": "https://example.invalid/review/888",
                "submitted_at": "2026-12-17T08:02:00Z",
                "body": _marker(HEAD, findings=1),
                "commit_id": HEAD,
            }]],
            f"repos/{args.repo}/issues/{args.pr}/comments?per_page=100": [[]],
        }
        with mock.patch.object(watch_ci, "gh_json", side_effect=lambda cmd, _dl: responses[cmd[0]]):
            snap = watch_ci.read_pr_rest(args, deadline=None)
        res = watch_ci.evaluate(args, snap)
        self.assertIsNotNone(res)
        self.assertEqual(res[0], "treedb_review_findings")
        self.assertEqual(res[1], 4)
        self.assertEqual(res[2]["review_id"], 888)


class WatchCISkippedHandlingTest(unittest.TestCase):
    def _ns_args(self, **overrides):
        defaults = {
            "head": "a" * 40,
            "base": "b" * 40,
            "ignore_base_advance": True,
            "ignore_treedb_review": True,
            "run_id": [],
            "run_attempt": {},
            "wait_for_run_completion": False,
            "require_check": [],
            "acknowledge_advisory_check_id": [],
            "watch_codex": False,
            "pr": 1076,
        }
        defaults.update(overrides)
        return types.SimpleNamespace(**defaults)

    def test_branch_protected_path_filtered_skipped_check_does_not_intervene(self):
        args = self._ns_args()
        snapshot = {
            "head_oid": args.head,
            "base_oid": args.base,
            "runs": [],
            "checks": [
                {
                    "__typename": "CheckRun",
                    "name": "pi-treedb",
                    "status": "COMPLETED",
                    "conclusion": "SKIPPED",
                    "isRequired": True,
                    "databaseId": 101,
                },
                {
                    "__typename": "CheckRun",
                    "name": "test-shard (rest)",
                    "status": "IN_PROGRESS",
                    "conclusion": None,
                    "isRequired": True,
                    "databaseId": 102,
                },
            ],
        }
        self.assertIsNone(watch_ci.evaluate(args, snapshot))

        snapshot["checks"][1]["status"] = "COMPLETED"
        snapshot["checks"][1]["conclusion"] = "SUCCESS"
        event, code, _ = watch_ci.evaluate(args, snapshot)
        self.assertEqual((event, code), ("ci_success", 0))

    def test_explicit_require_check_skipped_triggers_intervention(self):
        args = self._ns_args(require_check=["pi-treedb"])
        snapshot = {
            "head_oid": args.head,
            "base_oid": args.base,
            "runs": [],
            "checks": [
                {
                    "__typename": "CheckRun",
                    "name": "pi-treedb",
                    "status": "COMPLETED",
                    "conclusion": "SKIPPED",
                    "isRequired": True,
                    "databaseId": 101,
                },
            ],
        }
        event, code, details = watch_ci.evaluate(args, snapshot)
        self.assertEqual((event, code), ("intervention", 4))
        self.assertEqual(details["check"], "pi-treedb")

    def test_aggregate_ci_gate_skipped_triggers_intervention(self):
        args = self._ns_args()
        snapshot = {
            "head_oid": args.head,
            "base_oid": args.base,
            "runs": [],
            "checks": [
                {
                    "__typename": "CheckRun",
                    "name": "CI Gate",
                    "status": "COMPLETED",
                    "conclusion": "SKIPPED",
                    "isRequired": True,
                    "databaseId": 103,
                },
            ],
        }
        event, code, details = watch_ci.evaluate(args, snapshot)
        self.assertEqual((event, code), ("intervention", 4))
        self.assertEqual(details["check"], "CI Gate")

    def test_required_neutral_still_triggers_intervention(self):
        args = self._ns_args()
        snapshot = {
            "head_oid": args.head,
            "base_oid": args.base,
            "runs": [],
            "checks": [
                {
                    "__typename": "CheckRun",
                    "name": "test-shard (rest)",
                    "status": "COMPLETED",
                    "conclusion": "NEUTRAL",
                    "isRequired": True,
                    "databaseId": 104,
                },
            ],
        }
        event, code, _ = watch_ci.evaluate(args, snapshot)
        self.assertEqual((event, code), ("intervention", 4))

    def test_all_skipped_workflow_run_succeeds_unless_required(self):
        args = self._ns_args(run_id=[777])
        snapshot = {
            "head_oid": args.head,
            "base_oid": args.base,
            "runs": [
                {
                    "id": 777,
                    "head_sha": args.head,
                    "run_attempt": 1,
                    "status": "completed",
                    "conclusion": "skipped",
                    "jobs": [
                        {"id": 1, "name": "pi-treedb", "status": "completed", "conclusion": "skipped"}
                    ],
                }
            ],
            "checks": [],
        }
        event, code, _ = watch_ci.evaluate(args, snapshot)
        self.assertEqual((event, code), ("ci_success", 0))

        args_req = self._ns_args(run_id=[777], require_check=["pi-treedb"])
        event2, code2, _ = watch_ci.evaluate(args_req, snapshot)
        self.assertEqual((event2, code2), ("intervention", 4))


if __name__ == "__main__":
    unittest.main()
