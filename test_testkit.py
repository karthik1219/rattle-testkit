"""End-to-end checks for the command line. Run python3 -m unittest -v."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import call, patch

import testkit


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
        self.assertEqual(
            output.splitlines(),
            [
                "Run 1: PASS (exit 0)",
                "Run 2: FAIL (exit 1)",
                "Run 3: PASS (exit 0)",
                "MIXED: 2/3 passed",
            ],
        )

    def test_success(self):
        output = self.invoke("--runs", "2", "--", sys.executable, "-c", "print('hello')")
        self.assertEqual(output.count("hello"), 2)
        self.assertRegex(output, r"(?m)^Run 1: PASS \(exit 0\) in \d+\.\d{2}s$")
        self.assertRegex(output, r"(?m)^Run 2: PASS \(exit 0\) in \d+\.\d{2}s$")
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
        for run in (1, 2, 3):
            self.assertRegex(output, rf"(?m)^Run {run}: FAIL \(exit 7\) in \d+\.\d{{2}}s$")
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

    def test_fail_fast_first_failure(self):
        output = self.invoke("--runs", "5", "--fail-fast", "--", sys.executable, "-c",
                             "raise SystemExit(7)", expected=1)
        self.assertNotIn("Starting run 2", output)
        self.assertIn("Stopped after 1 of 5 requested runs.", output)
        self.assertTrue(output.rstrip().endswith("ALL FAIL: 0/1 passed"))

    def test_fail_fast_timed_report(self):
        with tempfile.TemporaryDirectory() as folder:
            program = ("from pathlib import Path; p = Path('counter'); "
                       "n = int(p.read_text()) if p.exists() else 0; "
                       "p.write_text(str(n + 1)); raise SystemExit(7 if n else 0)")
            output = self.invoke("--fail-fast", "--json-report", "result.json",
                                 "--include-timings", "--", sys.executable, "-c", program,
                                 cwd=folder, expected=1)
            self.assertEqual((Path(folder) / "counter").read_text(), "2")
            self.assertTrue(output.rstrip().endswith("MIXED: 1/2 passed"))
            data = json.loads((Path(folder) / "result.json").read_text())
            self.assertEqual((data["requested_runs"], data["passed"], data["failed"]), (3, 1, 1))
            self.assertEqual([r["exit_code"] for r in data["runs"]], [0, 7])
            for run in data["runs"]:
                self.assertEqual(set(run), {"run", "exit_code", "seconds"})
                self.assertGreaterEqual(run["seconds"], 0)

    def test_fail_fast_all_pass(self):
        output = self.invoke("--fail-fast", "--", sys.executable, "-c", "pass")
        self.assertNotIn("Stopped", output)
        self.assertTrue(output.rstrip().endswith("ALL PASS: 3/3 passed"))

    def test_real_run_options_require_valid_inputs(self):
        for args in [("--demo", "--fail-fast"),
                     ("--demo", "--include-timings", "--json-report", "out.json"),
                     ("--include-timings", "--", sys.executable, "-c", "pass")]:
            with self.subTest(args=args):
                self.assertIn("error:", self.invoke(*args, expected=2))

    def test_invalid_arguments(self):
        for args in [(), ("--runs", "1", "--demo"), ("--demo", "--", sys.executable),
                     ("--runs", "abc", "--demo"), ("--",)]:
            with self.subTest(args=args):
                self.assertIn("error:", self.invoke(*args, expected=2))

    def test_rattle_target(self):
        target = "//tests/runner/stack:stack_test"
        command = ["bazel", "test", "--nocache_test_results", target]
        results = [subprocess.CompletedProcess(command, code) for code in (0, 7, 0)]
        with patch.object(sys, "argv", ["testkit.py", "--rattle-target", target]), \
                patch.object(subprocess, "run", side_effect=results) as run, \
                patch("builtins.print") as report:
            self.assertEqual(testkit.main(), 1)
        self.assertEqual(run.call_args_list, [call(command, cwd=None)] * 3)
        report.assert_called_with("MIXED: 2/3 passed")

    def test_invalid_rattle_target(self):
        for args in [(), (" ",), ("--demo", "//a:b"), ("//a:b", "--demo"),
                     ("//a:b", "--", "other"), ("//a:b", "--runs", "1")]:
            with self.subTest(args=args):
                self.assertIn("error:", self.invoke("--rattle-target", *args, expected=2))
        self.assertIn("error:", self.invoke("--rattle-target=--cache_test_results", expected=2))

    def test_dry_run_shows_the_plan_without_starting_or_writing(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "MODULE.bazel").touch()
            marker = root / "started"
            bazel = root / "bazel"
            bazel.write_text(f"#!{sys.executable}\nfrom pathlib import Path\nPath({str(marker)!r}).touch()\n")
            bazel.chmod(0o755)
            report = root / "report.json"
            env = os.environ.copy()
            env["PATH"] = str(root) + os.pathsep + env.get("PATH", "")
            result = subprocess.run(
                [sys.executable, str(SCRIPT), "--dry-run", "--runs", "2", "--rattle-dir", folder,
                 "--rattle-target", "//tests/runner/stack:stack_test", "--json-report", str(report)],
                capture_output=True, text=True, timeout=30, env=env,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn(f"Rattle workspace: {folder}", result.stdout)
            self.assertIn("Target: //tests/runner/stack:stack_test", result.stdout)
            self.assertIn("Runs: 2", result.stdout)
            self.assertIn("--nocache_test_results", result.stdout)
            self.assertFalse(marker.exists())
            self.assertFalse(report.exists())

    def test_dry_run_hides_custom_command_arguments(self):
        output = self.invoke("--dry-run", "--runs", "2", "--", sys.executable, "-c", "print('SECRET_TOKEN')")
        self.assertIn("Runs: 2", output)
        self.assertNotIn("SECRET_TOKEN", output)
        self.assertNotIn("Run 1:", output)

    def test_dry_run_still_validates_the_plan(self):
        self.assertIn("error:", self.invoke("--dry-run", "--runs", "1", "--demo", expected=2))
        self.assertIn("error:", self.invoke("--dry-run", "--rattle-target", "--bad", expected=2))

    def test_workspace_selection(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "MODULE.bazel").touch()
            argv = ["testkit.py", "--rattle-target", "//a:b", "--rattle-dir", folder, "--runs", "2"]
            with patch.object(sys, "argv", argv), patch.object(subprocess, "run") as run, \
                    patch("builtins.print"):
                run.return_value.returncode = 0
                self.assertEqual(testkit.main(), 0)
            command = ["bazel", "test", "--nocache_test_results", "//a:b"]
            self.assertEqual(run.call_args_list, [call(command, cwd=root)] * 2)

    def test_workspace_errors(self):
        with tempfile.TemporaryDirectory() as folder:
            for args in [("--demo",), ("--rattle-target", "//a:b")]:
                self.assertIn("error:", self.invoke("--rattle-dir", folder, *args, expected=2))
        with patch.object(sys, "argv", ["testkit.py", "--rattle-target", "//a:b"]), \
                patch.object(subprocess, "run", side_effect=FileNotFoundError), \
                patch("builtins.print") as report:
            self.assertEqual(testkit.main(), 2)
            self.assertIn("Bazelisk", report.call_args[0][0])

    def test_private_mixed_report(self):
        with tempfile.TemporaryDirectory() as folder:
            program = ("from pathlib import Path; p = Path('counter'); "
                       "i = int(p.read_text()) if p.exists() else 0; "
                       "p.write_text(str(i + 1)); print('private output'); "
                       "raise SystemExit(7 if i == 1 else 0)")
            output = self.invoke("--json-report", "results.json", "--", sys.executable,
                                 "-c", program, "private argument", cwd=folder, expected=1)
            self.assertIn("private output", output)
            data = json.loads((Path(folder) / "results.json").read_text())
            self.assertEqual(data, {"demo": False, "passed": 2, "failed": 1, "result": "MIXED",
                                    "runs": [{"run": 1, "exit_code": 0}, {"run": 2, "exit_code": 7},
                                             {"run": 3, "exit_code": 0}]})

    def test_demo_report_and_overwrite_protection(self):
        with tempfile.TemporaryDirectory() as folder:
            report = Path(folder) / "demo.json"
            self.invoke("--demo", "--json-report", str(report))
            before = report.read_bytes()
            self.assertTrue(json.loads(before)["demo"])
            self.invoke("--json-report", str(report), "--", sys.executable, "-c",
                        "open('unexpected', 'w').close()", cwd=folder, expected=2)
            self.assertEqual(report.read_bytes(), before)
            self.assertFalse((Path(folder) / "unexpected").exists())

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
