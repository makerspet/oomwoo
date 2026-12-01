"""Run with python3 test_sampler_patch.py; only the standard library is required."""
import csv
import io
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
import uuid

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SCRIPT = Path("contributions/compute-benchmark/xbattlax/scripts/measure_ros_processes.sh")


class SamplerPatchTest(unittest.TestCase):
    def test_self_exclusion_and_real_target(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            destination = root / SCRIPT
            destination.parent.mkdir(parents=True)
            shutil.copyfile(ROOT / SCRIPT, destination)
            subprocess.run(
                ["patch", "--batch", "-p1", "-i", str(HERE / "sampler-self-match.patch")],
                cwd=root, check=True, capture_output=True, text=True,
            )
            subprocess.run(["bash", "-n", str(destination)], check=True)
            marker = "oomwoo_sampler_test_" + uuid.uuid4().hex

            def sample():
                result = subprocess.run(
                    ["bash", str(destination), "--pattern", marker,
                     "--duration", "1", "--interval", "1"],
                    check=True, capture_output=True, text=True, timeout=15,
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
