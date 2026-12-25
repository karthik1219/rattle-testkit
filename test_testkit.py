"""End-to-end checks for the command line. Run python3 -m unittest -v."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().with_name("testkit.py")


class TestKit(unittest.TestCase):
    def invoke(self, *args, expected=0, cwd=None):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), *args], cwd=cwd,
            capture_output=True, text=True, timeout=30,
        )
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
        return result.stdout + result.stderr

    def test_demo(self):
        output = self.invoke("--demo")
        self.assertIn("Run 2: FAIL (exit 1)", output)
        self.assertIn("MIXED: 2/3 passed", output)

    def test_success(self):
        output = self.invoke("--runs", "2", "--", sys.executable, "-c", "print('hello')")
        self.assertEqual(output.count("hello"), 2)
        self.assertIn("ALL PASS: 2/2 passed", output)

    def test_heading_prints_before_each_run(self):
        output = self.invoke("--runs", "2", "--", sys.executable, "-c", "print('marker')")
        self.assertEqual(output.count("Starting run 1/2"), 1)
        self.assertEqual(output.count("Starting run 2/2"), 1)
        self.assertLess(output.index("Starting run 1/2"), output.index("marker"))
        self.assertLess(output.index("marker"), output.index("Run 1: PASS"))
        self.assertLess(output.index("Run 1: PASS"), output.index("Starting run 2/2"))
        self.assertLess(output.index("Starting run 2/2"), output.rindex("marker"))
        self.assertLess(output.rindex("marker"), output.index("Run 2: PASS"))

    def test_failure_preserves_exit_code_in_report(self):
        output = self.invoke("--", sys.executable, "-c", "raise SystemExit(7)", expected=1)
        self.assertEqual(output.count("FAIL (exit 7)"), 3)
        self.assertIn("ALL FAIL: 0/3 passed", output)

    def test_recovers_after_failure_but_returns_nonzero(self):
        program = """from pathlib import Path
p = Path('counter')
n = int(p.read_text()) if p.exists() else 0
p.write_text(str(n + 1))
raise SystemExit(int(n == 1))
"""
        with tempfile.TemporaryDirectory() as folder:
            output = self.invoke("--", sys.executable, "-c", program, expected=1, cwd=folder)
        self.assertIn("Run 2: FAIL (exit 1)", output)
        self.assertIn("Run 3: PASS (exit 0)", output)
        self.assertIn("MIXED: 2/3 passed", output)

    def test_missing_executable(self):
        with tempfile.TemporaryDirectory() as folder:
            output = self.invoke("--", str(Path(folder) / "absent"), expected=2)
        self.assertIn("Cannot start command", output)

    def test_invalid_arguments(self):
        for args in [(), ("--runs", "1", "--demo"), ("--demo", "--", sys.executable),
                     ("--runs", "abc", "--demo"), ("--",)]:
            with self.subTest(args=args):
                self.assertIn("error:", self.invoke(*args, expected=2))

    def test_forward_bazel_arguments_unchanged(self):
        # Check argument forwarding independently of the optional live build.
        args = ["test", "--nocache_test_results", "//tests/runner/stack:stack_test"]
        program = "import sys; print(repr(sys.argv[1:]))"
        output = self.invoke("--", sys.executable, "-c", program, *args)
        self.assertEqual(output.count(repr(args)), 3)

    @unittest.skipUnless(os.environ.get("RATTLE_DIR"), "set RATTLE_DIR for live Rattle")
    def test_live_rattle_stack(self):
        root = Path(os.environ["RATTLE_DIR"]).resolve()
        self.assertTrue((root / "tests/runner/stack/BUILD.bazel").is_file(), str(root))
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "--runs", "2", "--", "bazel", "test",
             "--nocache_test_results", "//tests/runner/stack:stack_test"],
            cwd=root, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
            timeout=3600,
        )
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertTrue(result.stdout.rstrip().endswith("ALL PASS: 2/2 passed"), result.stdout)
