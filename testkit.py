"""Repeat a trusted test command and report inconsistent exit statuses."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import time


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--demo", action="store_true")
    parser.add_argument("--rattle-target", metavar="TARGET",
                        help="repeat a Bazel test without cached test results in the current workspace")
    parser.add_argument("--runs", type=int, default=3)
    parser.add_argument("--fail-fast", action="store_true",
                        help="stop after the first nonzero exit from a real command")
    parser.add_argument("--rattle-dir", type=Path, metavar="DIR",
                        help="Bazel workspace for --rattle-target (defaults to current directory)")
    parser.add_argument("--json-report", type=Path, metavar="FILE",
                        help="save exit statuses to a new file without command or output")
    parser.add_argument("--dry-run", action="store_true",
                        help="print the workspace, target, runs and cache setting without running or writing")
    parser.add_argument("--include-timings", action="store_true",
                        help="include elapsed seconds for each real run in --json-report")
    parser.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    if args.demo and (args.fail_fast or args.include_timings):
        parser.error("--fail-fast and --include-timings require a real command")
    if args.include_timings and not args.json_report:
        parser.error("--include-timings requires --json-report")
    cmd = args.command
    if cmd and cmd[0] == "--":
        cmd = cmd[1:]
    target = args.rattle_target
    if args.runs < 2 or sum((args.demo, target is not None, bool(cmd))) != 1:
        parser.error("choose --demo, --rattle-target TARGET or -- COMMAND and use at least two runs")
    if args.rattle_dir is not None:
        if target is None:
            parser.error("--rattle-dir requires --rattle-target")
        if not any((args.rattle_dir / marker).is_file()
                   for marker in ("MODULE.bazel", "WORKSPACE.bazel", "WORKSPACE")):
            parser.error("--rattle-dir must point to a Bazel workspace root containing MODULE.bazel or WORKSPACE")
    if target is not None:
        if not target.strip() or target.lstrip().startswith("-"):
            parser.error("expected a Bazel target such as //tests/runner/stack:stack_test")
        cmd = ["bazel", "test", "--nocache_test_results", target]

    if args.json_report and (args.json_report.exists() or args.json_report.is_symlink()
                             or not args.json_report.parent.is_dir()):
        parser.error("--json-report needs a new file in an existing directory")

    if args.dry_run:
        print("Dry run: no command is started and no report is written.")
        if target is not None:
            workspace = args.rattle_dir if args.rattle_dir is not None else Path.cwd()
            print(f"Rattle workspace: {workspace}")
            print(f"Target: {target}")
            print(f"Runs: {args.runs}")
            print("Cache: disabled (--nocache_test_results)")
        elif args.demo:
            print("Mode: demo")
            print(f"Runs: {args.runs}")
        else:
            print("Command: custom command (arguments not shown)")
            print(f"Runs: {args.runs}")
        if args.json_report:
            print(f"Report: {args.json_report} (not written)")
        return 0

    statuses = []
    passed = 0
    for completed in range(1, args.runs + 1):
        elapsed = None
        if args.demo:
            status = (completed - 1) % 2
        else:
            print(f"Starting run {completed}/{args.runs}", flush=True)
            start = time.monotonic()
            try:
                status = subprocess.run(cmd, cwd=args.rattle_dir).returncode
            except FileNotFoundError as exc:
                if target is not None:
                    print("Cannot start Bazel. Check the workspace and install Bazelisk as bazel on PATH.", file=sys.stderr)
                else:
                    print(f"Cannot start command: {exc}", file=sys.stderr)
                return 2
            except OSError as exc:
                print(f"Cannot start command: {exc}", file=sys.stderr)
                return 2
            elapsed = time.monotonic() - start
        passed += status == 0
        if args.json_report:
            entry = {"run": completed, "exit_code": status}
            if args.include_timings:
                entry["seconds"] = elapsed
            statuses.append(entry)
        result = f"Run {completed}: {'PASS' if status == 0 else 'FAIL'} (exit {status})"
        if elapsed is not None:
            result = f"{result} in {elapsed:.2f}s"
        print(result, flush=True)
        if args.fail_fast and status != 0 and completed < args.runs:
            print(f"Stopped after {completed} of {args.runs} requested runs.")
            break

    label = "ALL PASS" if passed == completed else "ALL FAIL" if not passed else "MIXED"
    print(f"{label}: {passed}/{completed} passed")
    if args.json_report:
        report = {"demo": args.demo, "result": label, "passed": passed,
                  "failed": completed - passed, "runs": statuses}
        if args.fail_fast:
            report["requested_runs"] = args.runs
        try:
            with args.json_report.open("x", encoding="utf-8") as stream:
                json.dump(report, stream, indent=2)
                stream.write("\n")
        except OSError as exc:
            print(f"Cannot save report: {exc}", file=sys.stderr)
            return 2
    return 0 if args.demo or passed == completed else 1


if __name__ == "__main__":
    sys.exit(main())
