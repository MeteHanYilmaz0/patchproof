import pathlib, shutil, subprocess, sys, tempfile, unittest

HERE = pathlib.Path(__file__).resolve().parents[1]

class CliTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.project = pathlib.Path(self.tmp.name) / "project"
        shutil.copytree(HERE / "demo", self.project)
        self.report = pathlib.Path(self.tmp.name) / "report.html"

    def run_cli(self):
        result = subprocess.run([sys.executable, str(HERE / "patchproof.py"),
                                 str(self.project), "shipping.py",
                                 str(self.project / "before.txt"), "--html", str(self.report)],
                                capture_output=True, text=True)
        self.assertIn(result.returncode, (0, 2), result.stderr)
        return result

    def test_surviving_mutation_and_source_preserved(self):
        original = (self.project / "shipping.py").read_text()
        result = self.run_cli()
        self.assertEqual(result.returncode, 0)
        self.assertIn("MISSED", result.stdout)
        self.assertIn("total = 500", result.stdout)
        self.assertIn("MISSED", self.report.read_text())
        self.assertEqual((self.project / "shipping.py").read_text(), original)

    def test_stronger_test_catches_mutation(self):
        with (self.project / "test_shipping.py").open("a") as f:
            f.write("\n    def test_exact_threshold(self):\n        self.assertTrue(free_shipping(500))\n")
        self.assertIn("CAUGHT", self.run_cli().stdout)

    def test_unchanged_line_not_mutated(self):
        shutil.copyfile(self.project / "shipping.py", self.project / "before.txt")
        self.assertIn("No supported changed boundaries", self.run_cli().stdout)

    def test_failed_baseline_has_no_mutation_result(self):
        with (self.project / "test_shipping.py").open("a") as f:
            f.write("\n    def test_fail(self):\n        self.fail()\n")
        result = self.run_cli()
        self.assertEqual(result.returncode, 2)
        self.assertNotIn("MISSED", result.stdout)
        self.assertIn("baseline", result.stderr.lower())

    def test_zero_tests_does_not_claim_a_survivor(self):
        (self.project / "test_shipping.py").unlink()
        result = self.run_cli()
        self.assertEqual(result.returncode, 2)
        self.assertNotIn("MISSED", result.stdout)

    def test_runtime_error_on_mutated_case_is_inconclusive(self):
        with (self.project / "test_shipping.py").open("a") as f:
            f.write("\n    def test_exact_threshold(self):\n        if not free_shipping(500):\n            raise ValueError('example runtime error')\n")
        self.assertIn("INCONCLUSIVE", self.run_cli().stdout)

    def test_all_skipped_is_not_a_valid_baseline(self):
        (self.project / "test_shipping.py").write_text(
            "import unittest\nclass Suite(unittest.TestCase):\n"
            "    @unittest.skip('demo')\n    def test_skipped(self): pass\n")
        self.assertEqual(self.run_cli().returncode, 2)
