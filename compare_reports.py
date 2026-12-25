"""Compare observed failure rates in two real Testkit reports for the same test."""
import argparse
from fractions import Fraction
import json
import math
from pathlib import Path
import sys


def unique_fields(pairs):
    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise ValueError("duplicate JSON field")
    return fields


def read_counts(path):
    """Validate the reported totals against the actual completed runs."""
    with path.open(encoding="utf-8") as stream:
        data = json.load(stream, object_pairs_hook=unique_fields)
    if not isinstance(data, dict) or data.get("demo") is not False:
        raise ValueError("expected a real report")
    runs = data.get("runs")
    if not isinstance(runs, list) or not runs:
        raise ValueError("no completed runs")
    requested = data.get("requested_runs", len(runs))
    if type(requested) is not int or requested < max(2, len(runs)):
        raise ValueError("invalid requested run count")
    failed = 0
    for index, run in enumerate(runs, 1):
        if not isinstance(run, dict) or type(run.get("run")) is not int or run["run"] != index:
            raise ValueError("invalid run sequence")
        if type(run.get("exit_code")) is not int:
            raise ValueError("invalid exit code")
        seconds = run.get("seconds", 0)
        if type(seconds) not in (int, float) or seconds < 0 or not math.isfinite(seconds):
            raise ValueError("invalid duration")
        failed += run["exit_code"] != 0

    if "requested_runs" in data:
        if (failed and (failed != 1 or runs[-1]["exit_code"] == 0)) or (not failed and requested > len(runs)):
            raise ValueError("inconsistent early stopping")

    passed = len(runs) - failed
    label = "ALL PASS" if not failed else "ALL FAIL" if not passed else "MIXED"
    if (type(data.get("passed")) is not int or type(data.get("failed")) is not int
            or data["passed"] != passed or data["failed"] != failed or data.get("result") != label):
        raise ValueError("inconsistent summary")
    return failed, len(runs)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("candidate", type=Path)
    args = parser.parse_args()
    rates = []
    for name, path in (("Baseline", args.baseline), ("Candidate", args.candidate)):
        try:
            failed, total = read_counts(path)
        except (OSError, ValueError, RecursionError, OverflowError):
            parser.error(f"{name} must be a readable, consistent, non-demo Testkit report")
        print(f"{name}: {failed}/{total} failed ({failed / total:.2%})")
        rates.append(Fraction(failed, total))

    baseline, candidate = rates
    change = "higher" if candidate > baseline else "lower" if candidate < baseline else "equal"
    print(f"Observed candidate failure rate: {change}")
    return int(candidate > baseline)


if __name__ == "__main__":
    sys.exit(main())
