"""Regression tests for sampler self-matching on Linux."""

import csv
import io
import subprocess
import sys
import unittest
import uuid
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "measure_ros_processes.sh"


@unittest.skipUnless(sys.platform.startswith("linux"), "requires Linux /proc")
class SamplerSelfMatchTests(unittest.TestCase):
    def sample(self, marker):
        result = subprocess.run(
            ["bash", str(SCRIPT), "--pattern", marker, "--duration", "1"],
            check=True,
            capture_output=True,
            text=True,
            timeout=30,
        )
        return list(csv.DictReader(io.StringIO(result.stdout)))

    def test_sampler_does_not_match_its_own_pattern(self):
        marker = f"oomwoo_no_target_{uuid.uuid4().hex}"
        rows = self.sample(marker)
        self.assertTrue(rows)
        self.assertTrue(all(row["comm"] == "no_process_match" for row in rows))

    def test_independent_target_is_still_measured(self):
        marker = f"oomwoo_target_{uuid.uuid4().hex}"
        target = subprocess.Popen(
            ["bash", "-c", 'exec -a "$1" sleep 30', "bash", marker]
        )
        try:
            rows = self.sample(marker)
            self.assertTrue(rows)
            self.assertEqual({row["pid"] for row in rows}, {str(target.pid)})
        finally:
            target.terminate()
            target.wait(timeout=5)


if __name__ == "__main__":
    unittest.main()
