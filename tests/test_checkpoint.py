"""Exercise real CLI calls in separate processes, as on a resumed run."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class CheckpointTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name) / "run"
        self.plan = Path(folder.name) / "plan.json"
        self.plan.write_text(json.dumps({
            "max_parallel": 2, "assignments_left": 3,
            "tracks": {
                "api": {"writes": ["server"]},
                "ui": {"writes": ["client"], "needs": ["api"]},
                "docs": {"writes": ["guide"]},
            }
        }))
        self.init = ("init", self.plan, "--goal", "Launch", "--must", "flow",
                     "--must", "totals")
        self.call(*self.init)

    def call(self, *args, fail=False):
        before = self.state() if fail else None
        result = subprocess.run(
            [sys.executable, ROOT / "scripts/checkpoint.py", self.root, *args],
            capture_output=True, text=True,
        )
        if fail:
            self.assertNotEqual(result.returncode, 0)
            self.assertNotIn("Traceback", result.stderr)
            self.assertEqual(self.state(), before)
        else:
            self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def state(self):
        return json.loads((self.root / "STATE.json").read_text())

    def accepted(self):
        self.call("start", "api", "docs", "--owner", "A, B")
        self.call("accept", "api", "unit test passed")
        self.call("start", "ui", "--owner", "C")
        self.call("accept", "ui", "rendered")
        self.call("accept", "docs", "links resolve")

    def test_interruption_and_recovery(self):
        self.call("start", "api", "--owner", "A")
        self.call("note", "Check the worker before retrying")
        self.call(*self.init, fail=True)
        (self.root / "HANDOFF.md").unlink()
        result = self.call("status")
        self.assertIn("api [running] worker A", result)
        self.assertIn("Check the worker", (self.root / "HANDOFF.md").read_text())
        self.assertIn("totals", (self.root / "PLAN.md").read_text())
        self.call("start", "api", "--owner", "B", fail=True)
        self.call("block", "api", "worker confirmed stopped")
        self.call("repair", "api", "--reason", "recover job")
        self.assertEqual(self.state()["plan"]["assignments_left"], 2)
        self.call("start", "api", "--owner", "B")
        self.call("block", "api", "failed again")
        self.call("repair", "api", "--reason", "retry", fail=True)

    def test_integration_gate_and_new_build(self):
        self.call("finish", "v1", "ok", fail=True)
        self.call("check", "flow", "PASS", "v1", "ok", fail=True)
        self.accepted()
        self.call("check", "flow", "PASS", "v1", "keyboard works")
        self.call("check", "totals", "FAIL", "v1", "wrong amount")
        self.call("finish", "v1", "ok", fail=True)
        self.call("check", "totals", "PASS", "v2", "matches")
        self.assertIsNone(self.state()["checks"]["flow"])
        self.call("finish", "v2", "ok", fail=True)
        self.call("check", "flow", "PASS", "v2", "keyboard works")
        self.call("finish", "v1", "ok", fail=True)
        self.call("finish", "v2", "   ", fail=True)
        self.call("note", "reconcile workers")
        self.call("finish", "v2", "full journey passed")
        summary = self.call("status")
        self.assertIn("Verified build: v2", summary)
        self.assertNotIn("reconcile workers", summary)
        self.assertIn("full journey passed", (self.root / "VERIFICATION.md").read_text())
        self.call("check", "flow", "UNVERIFIED", "v2", "session expired")
        self.assertIsNone(self.state()["final"])

    def test_repair_invalidates_consumers_and_preserves_budget(self):
        self.accepted()
        self.call("check", "flow", "PASS", "v1", "ok")
        self.call("repair", "api", "--reason", "contract changed")
        current = self.state()
        self.assertIsNone(current["checks"]["flow"])
        self.assertEqual(current["plan"]["tracks"]["ui"]["state"], "pending")
        self.assertEqual(current["plan"]["tracks"]["docs"]["state"], "accepted")
        self.call("start", "api", "--owner", "D", fail=True)
        self.call("start", "api", "--lead")
        self.assertEqual(self.state()["plan"]["assignments_left"], 0)

    def test_active_consumer_protected(self):
        self.call("start", "ui", "--lead", fail=True)
        self.call("start", "api", "--lead")
        self.call("start", "docs", "--owner", "A", fail=True)
        self.call("accept", "api", "ok")
        self.call("start", "ui", "--owner", "B")
        self.call("repair", "api", "--reason", "new fixture", fail=True)

    def test_extend_without_reset(self):
        self.accepted()
        self.plan.write_text('{"audit":{"needs":["missing"],"writes":[]}}')
        self.call("extend", self.plan, fail=True)
        self.plan.write_text('{"audit":{"needs":["ui"],"writes":[]}}')
        self.call("extend", self.plan)
        self.assertEqual(self.state()["plan"]["assignments_left"], 0)
        self.call("start", "audit", "--lead")
