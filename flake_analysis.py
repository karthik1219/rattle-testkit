"""Find intermittent results in comparable Testkit attempts, grouped by input seed."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys

from compare_reports import read_report
import stack_cases
from testkit import publish_text


def summarize(values):
    counts = Counter(values)
    passed = counts["pass"]
    unsuccessful = counts["fail"] + counts["timeout"] + counts["nonzero"] + counts["process_timeout"]
    if passed + unsuccessful < 2:
        signal = "insufficient"
    elif passed and unsuccessful:
        signal = "intermittent"
    elif passed:
        signal = "all passed"
    else:
        signal = "all unsuccessful"
    # Missing and ignored results break an adjacent transition.
    switches = recoveries = 0
    previous = None
    for value in values:
        current = None if value in ("missing", "ignored") else value == "pass"
        if previous is not None and current is not None and previous != current:
            switches += 1
            recoveries += int(current)
        previous = current
    keys = ["pass", "fail", "timeout", "nonzero", "ignored", "missing"]
    if counts["process_timeout"]:
        keys.append("process_timeout")
    return {"signal": signal, "observed": passed + unsuccessful, "switches": switches,
            "recoveries": recoveries, "counts": {k: counts[k] for k in keys}}


def analyze(paths):
    reports = [read_report(p) for p in paths]
    first = reports[0]
    scope = {(r.get("target"), r.get("case_id"), frozenset(r.get("case_names", [])),
              "seed_mode" in r, r.get("timeout_seconds")) for r in reports}
    if len(scope) != 1 or (len(paths) > 1 and not (first.get("target") or first.get("case_id"))):
        raise ValueError("incompatible test identity")
    names = first.get("case_names", [])
    field = "case_results"
    if not names and first.get("target") == stack_cases.TARGET:
        field, names = "stack_cases", stack_cases.CASES
    groups = defaultdict(list)
    for report in reports:
        for run in report["runs"]:
            groups[run.get("seed")].append(run)
    result = []
    for seed, runs in groups.items():
        outcomes = ["process_timeout" if r.get("process_timeout") else
                    r.get("outcome", "nonzero" if r["exit_code"] else "pass") for r in runs]
        cases = {name: summarize([(r.get(field) or {}).get(name, "missing") for r in runs])
                 for name in names}
        result.append({"seed": seed, "attempts": len(runs), "overall": summarize(outcomes),
                       "cases": cases})
    return {"schema": 1, "excluded_replays": sum("replay" in r for r in reports),
            "early_stops": sum(len(r["runs"]) < r.get("requested_runs", 0) for r in reports),
            "groups": result}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reports", type=Path, nargs="+", help="one scope, oldest first")
    parser.add_argument("--json", type=Path, help="new analysis file")
    args = parser.parse_args(argv)
    try:
        seen = set()
        for path in args.reports:
            info = path.stat()
            key = (info.st_dev, info.st_ino) if info.st_ino else path.resolve()
            if key in seen:
                parser.error("list each report only once")
            seen.add(key)
        data = analyze(args.reports)
        if args.json:
            publish_text(args.json, json.dumps(data, indent=2) + "\n")
    except (OSError, ValueError, OverflowError, RecursionError, RuntimeError):
        parser.error("check report validity, shared identity, seed presence and new output path")
    print("Observed variation cannot establish flakiness. Check inputs, revision and environment.")
    print(f"Excluded replays: {data['excluded_replays']} | Early stops: {data['early_stops']}")
    for group in data["groups"]:
        seed = group["seed"]
        print(f"Seed {seed}" if seed is not None else "Unseeded")
        for name, row in [("Overall", group["overall"]), *group["cases"].items()]:
            counts = ", ".join(f"{n} {k}" for k, n in row["counts"].items() if n)
            print(f"  {name} | {row['signal']} | {counts} | "
                  f"switches {row['switches']}, recoveries {row['recoveries']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
