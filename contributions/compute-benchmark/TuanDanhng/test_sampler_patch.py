"""Regression check for the canonical sampler; only the standard library is required."""
import csv
import io
from pathlib import Path
import subprocess
import sys
import unittest
import uuid

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SCRIPT = ROOT / "contributions/compute-benchmark/xbattlax/scripts/measure_ros_processes.sh"


class SamplerPatchTest(unittest.TestCase):
    def test_bash_syntax(self):
        subprocess.run(["bash", "-n", str(SCRIPT)], check=True)

    @unittest.skipUnless(sys.platform.startswith("linux"), "requires Linux /proc")
    def test_self_exclusion_and_real_target(self):
        marker = "oomwoo_sampler_test_" + uuid.uuid4().hex

        def sample():
            result = subprocess.run(
                ["bash", str(SCRIPT), "--pattern", marker,
                 "--duration", "1", "--interval", "1"],
                check=True, capture_output=True, text=True, timeout=30,
            )
            return list(csv.DictReader(io.StringIO(result.stdout)))

        rows = sample()
        self.assertTrue(rows)
        self.assertTrue(all(row["comm"] == "no_process_match" for row in rows), rows)
        # exec -a puts the marker in a real target's argv without dependencies.
        target = subprocess.Popen(
            ["bash", "-c", 'exec -a "$1" sleep 30', "bash", marker]
        )
        try:
            rows = sample()
            self.assertTrue(rows)
            self.assertEqual({row["pid"] for row in rows}, {str(target.pid)}, rows)
        finally:
            target.terminate()
            target.wait(timeout=5)


if __name__ == "__main__":
    unittest.main()
