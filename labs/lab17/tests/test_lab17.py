import re
import subprocess
import tempfile
import unittest
from pathlib import Path


LAB = Path(__file__).resolve().parents[1]
SRC = LAB / "src"


class Lab17Tests(unittest.TestCase):
    def compile_and_run(self, source: str) -> list[str]:
        with tempfile.TemporaryDirectory() as directory:
            binary = Path(directory) / "fire"
            subprocess.run(
                [
                    "cc",
                    "-O0",
                    "-Wall",
                    "-Wextra",
                    "-Werror",
                    "-pthread",
                    "-o",
                    binary,
                    SRC / source,
                ],
                check=True,
                text=True,
                capture_output=True,
            )
            result = subprocess.run(
                [binary], check=True, text=True, capture_output=True, timeout=15
            )
        return result.stdout.splitlines()

    def test_two_thread_baseline_reports_two_million_expected_increments(self):
        lines = self.compile_and_run("fire_two.c")
        starts = [line for line in lines if line.startswith("thread ")]
        self.assertEqual(len(starts), 2)
        self.assertIn("expected: 2000000", lines)
        self.assertRegex(lines[-1], r"^counter: \d+    \(lost updates: the race\)$")

    def test_four_thread_version_reports_four_million_expected_increments(self):
        lines = self.compile_and_run("fire.c")
        starts = [line for line in lines if re.match(r"thread [1-4] sees counter", line)]
        self.assertEqual(len(starts), 4)
        self.assertIn("expected: 4000000", lines)
        self.assertRegex(lines[-1], r"^counter: \d+    \(lost updates: the race\)$")


if __name__ == "__main__":
    unittest.main()
