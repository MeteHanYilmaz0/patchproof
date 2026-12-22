import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]


class ZipappTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name)
        self.app = self.work / "path with spaces" / "proof.pyz"
        subprocess.run([sys.executable, str(ROOT / "tools/build_zipapp.py"), str(self.app)],
                       cwd=self.work, check=True, capture_output=True)

    def invoke(self, *args):
        return subprocess.run([sys.executable, "-I", str(self.app), *args],
                              cwd=self.work, capture_output=True, text=True)

    def test_archive_has_only_the_expected_payload_and_a_help_entrypoint(self):
        with zipfile.ZipFile(self.app) as archive:
            self.assertEqual({p for p in archive.namelist() if not p.endswith("/")}, {
                "LICENSE", "__main__.py", "patchproof.py", "demo/before.txt",
                "demo/shipping.py", "demo/test_shipping.py"})
        help_result = self.invoke("--help")
        self.assertEqual(help_result.returncode, 0, help_result.stderr)
        self.assertIn("--demo", help_result.stdout)
        if os.name == "posix":
            self.assertTrue(os.access(self.app, os.X_OK))

    def test_archive_includes_the_complete_repository_license(self):
        expected = (ROOT / "LICENSE").read_bytes()
        self.assertIn("Copyright (c) 2026 Mete Han Yılmaz".encode("utf-8"), expected)
        with zipfile.ZipFile(self.app) as archive:
            self.assertEqual(archive.read("LICENSE"), expected)

    def test_embedded_demo_shows_real_verdict_change_outside_checkout(self):
        root_contents = set(self.work.iterdir())
        result = self.invoke("--demo")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual([line.split()[0] for line in result.stdout.splitlines()
                          if "try total = 500" in line], ["MISSED", "CAUGHT"])
        self.assertIn("2 discovered tests", result.stdout)
        self.assertIn("3 discovered tests", result.stdout)
        self.assertEqual(root_contents, set(self.work.iterdir()))

    def test_positional_report_and_failure_exit_survive_packaging(self):
        project = self.work / "project"
        shutil.copytree(ROOT / "demo", project)
        report = self.work / "report.html"
        inputs = [str(project), "shipping.py", str(project / "before.txt")]
        result = self.invoke(*inputs, "--html", str(report))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("MISSED", report.read_text(encoding="utf-8"))
        (project / "test_shipping.py").unlink()
        result = self.invoke(*inputs)
        self.assertEqual(result.returncode, 2)
        self.assertIn("baseline", result.stderr)
