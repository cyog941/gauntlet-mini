import json
import subprocess
import sys
import unittest
from pathlib import Path

from scripts.plan import recommend, unique_object

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "references/dashboard.json"


class PlannerTests(unittest.TestCase):
    def setUp(self):
        self.plan = json.loads(EXAMPLE.read_text())
        self.tracks = self.plan["tracks"]

    def test_cli(self):
        result = subprocess.run(
            [sys.executable, ROOT / "scripts/plan.py", EXAMPLE],
            capture_output=True, check=True, text=True,
        )
        self.assertEqual(json.loads(result.stdout)["start"], ["api", "ui", "import"])

    def test_refill_without_barrier(self):
        for key in ("api", "ui", "import"):
            self.tracks[key]["state"] = "running"
        self.plan["assignments_left"] = 2
        self.assertEqual(recommend(self.plan)["start"], [])
        self.tracks["ui"]["state"] = "accepted"
        result = recommend(self.plan)
        self.assertEqual(result["start"], ["audit"])
        self.assertEqual(result["waiting_for"]["end-to-end"], ["api", "import"])

    def test_failure_holds_only_dependent_work(self):
        self.tracks["import"]["state"] = "blocked"
        self.tracks["summary"] = {"writes": ["report"], "needs": ["end-to-end"]}
        result = recommend(self.plan)
        self.assertEqual(result["blocked"], ["end-to-end", "import", "summary"])
        self.assertEqual(result["start"], ["ui", "api"])

    def test_completed_run(self):
        for track in self.tracks.values():
            track["state"] = "accepted"
        self.assertFalse(any(recommend(self.plan).values()))

    def test_limits(self):
        for slots, left, expected in [(0, 4, 0), (4, 0, 0), (3, 1, 1), (2, 5, 2)]:
            self.plan.update(max_parallel=slots, assignments_left=left)
            self.assertEqual(len(recommend(self.plan)["start"]), expected)

    def test_long_chain_first(self):
        self.tracks["summary"] = {"writes": ["report"], "needs": ["audit"]}
        self.plan["max_parallel"] = 1
        self.assertEqual(recommend(self.plan)["start"], ["ui"])

    def test_readers_can_share_and_writer_waits(self):
        self.tracks["api"]["state"] = "running"
        self.tracks["ui"]["writes"] = ["contract"]
        result = recommend(self.plan)
        self.assertEqual(result["start"], ["import"])
        self.assertEqual(result["held"]["ui"]["conflicts_with"], ["api"])

    def test_writer_blocks_new_reader_and_writer(self):
        self.tracks["ui"]["reads"].append("server")
        self.tracks["import"]["writes"] = ["server"]
        self.assertEqual(recommend(self.plan)["start"], ["api"])

    def test_active_write_collision(self):
        for key in ("api", "ui"):
            self.tracks[key].update(state="running", writes=["lockfile"])
        with self.assertRaisesRegex(ValueError, "conflicts"):
            recommend(self.plan)

    def test_reject_bad_dependencies(self):
        for needs in [["unknown"], ["end-to-end"], ["api"]]:
            self.tracks["api"]["needs"] = needs
            with self.assertRaises(ValueError):
                recommend(self.plan)

    def test_stale_consumer(self):
        for state in ("running", "accepted"):
            self.tracks["audit"]["state"] = state
            with self.assertRaisesRegex(ValueError, "unmet"):
                recommend(self.plan)

    def test_invalid_schema(self):
        for limit in (-1, True, 0.5, "2"):
            with self.assertRaises(ValueError):
                recommend(dict(self.plan, max_parallel=limit))
        for track in ({}, {"writes": "src"}, {"writes": [], "need": ["api"]},
                      {"writes": [""]}, {"writes": [], "state": "done"}):
            self.tracks["ui"] = track
            with self.assertRaises(ValueError):
                recommend(self.plan)
        with self.assertRaises(ValueError):
            json.loads('{"api": {}, "api": {}}', object_pairs_hook=unique_object)
