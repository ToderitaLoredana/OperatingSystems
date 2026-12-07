import subprocess
import tempfile
import unittest
from pathlib import Path


LAB = Path(__file__).resolve().parents[1]


class Lab18InstallerTests(unittest.TestCase):
    def make_fixture(self, root: Path) -> None:
        (root / "user").mkdir()
        (root / "kernel").mkdir()
        (root / "Makefile").write_text(
            "UPROGS=\\\n"
            "\t$U/_zombie\\\n\n"
            "$U/_zombie: $U/zombie.o $(ULIB) $U/user.ld\n"
        )

    def install(self, root: Path) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            ["python3", LAB / "apply_lab18.py", root],
            check=True,
            text=True,
            capture_output=True,
        )

    def test_installer_adds_complete_uthread_program(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_fixture(root)
            self.install(root)

            self.assertTrue((root / "user/uthread.c").is_file())
            self.assertTrue((root / "user/uthread_switch.S").is_file())
            makefile = (root / "Makefile").read_text()
            self.assertIn("\t$U/_uthread\\\n", makefile)
            self.assertIn("$U/_uthread: $U/uthread.o $U/uthread_switch.o", makefile)

    def test_installer_is_idempotent(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_fixture(root)
            self.install(root)
            self.install(root)

            makefile = (root / "Makefile").read_text()
            self.assertEqual(makefile.count("\t$U/_uthread\\\n"), 1)
            self.assertEqual(makefile.count("$U/_uthread:"), 1)


if __name__ == "__main__":
    unittest.main()
