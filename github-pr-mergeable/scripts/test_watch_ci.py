import importlib.util
import pathlib
import types
import unittest


def _load_watch_ci():
    path = pathlib.Path(__file__).with_name("watch_ci.py")
    spec = importlib.util.spec_from_file_location("watch_ci", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class WatchCISkippedHandlingTest(unittest.TestCase):
    def setUp(self):
        self.mod = _load_watch_ci()

    def _args(self, **overrides):
        defaults = {
            "head": "a" * 40,
            "base": "b" * 40,
            "ignore_base_advance": True,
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
        args = self._args()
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
        self.assertIsNone(self.mod.evaluate(args, snapshot))

        snapshot["checks"][1]["status"] = "COMPLETED"
        snapshot["checks"][1]["conclusion"] = "SUCCESS"
        event, code, _ = self.mod.evaluate(args, snapshot)
        self.assertEqual((event, code), ("ci_success", 0))

    def test_explicit_require_check_skipped_triggers_intervention(self):
        args = self._args(require_check=["pi-treedb"])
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
        event, code, details = self.mod.evaluate(args, snapshot)
        self.assertEqual((event, code), ("intervention", 4))
        self.assertEqual(details["check"], "pi-treedb")

    def test_aggregate_ci_gate_skipped_triggers_intervention(self):
        args = self._args()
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
        event, code, details = self.mod.evaluate(args, snapshot)
        self.assertEqual((event, code), ("intervention", 4))
        self.assertEqual(details["check"], "CI Gate")

    def test_required_neutral_still_triggers_intervention(self):
        args = self._args()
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
        event, code, _ = self.mod.evaluate(args, snapshot)
        self.assertEqual((event, code), ("intervention", 4))

    def test_all_skipped_workflow_run_succeeds_unless_required(self):
        args = self._args(run_id=[777])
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
        event, code, _ = self.mod.evaluate(args, snapshot)
        self.assertEqual((event, code), ("ci_success", 0))

        args_req = self._args(run_id=[777], require_check=["pi-treedb"])
        event2, code2, _ = self.mod.evaluate(args_req, snapshot)
        self.assertEqual((event2, code2), ("intervention", 4))


if __name__ == "__main__":
    unittest.main()
