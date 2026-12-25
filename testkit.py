"""Repeat a trusted test command and report inconsistent exit statuses."""
import argparse
import subprocess
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--demo", action="store_true")
    parser.add_argument("--runs", type=int, default=3)
    parser.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    cmd = args.command
    if cmd and cmd[0] == "--":
        cmd = cmd[1:]
    if args.runs < 2 or args.demo == bool(cmd):
        parser.error("choose --demo or -- COMMAND and use at least two runs")

    passed = 0
    for i in range(args.runs):
        if not args.demo:
            print(f"Starting run {i + 1}/{args.runs}", flush=True)
        try:
            status = i % 2 if args.demo else subprocess.run(cmd).returncode
        except OSError as exc:
            print(f"Cannot start command: {exc}", file=sys.stderr)
            return 2
        passed += status == 0
        print(f"Run {i+1}: {'PASS' if status == 0 else 'FAIL'} (exit {status})", flush=True)

    label = "ALL PASS" if passed == args.runs else "ALL FAIL" if not passed else "MIXED"
    print(f"{label}: {passed}/{args.runs} passed")
    return 0 if args.demo or passed == args.runs else 1


if __name__ == "__main__":
    sys.exit(main())
