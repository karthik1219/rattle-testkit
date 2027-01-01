"""Compare compatible benchmark samples and optionally gate reliable regressions."""
import argparse
import json
import math
from pathlib import Path
import sys

from benchmark import LABELS, read_benchmark
from testkit import publish_text


METRICS = ("median_s", "p90_s", "p95_s", "p99_s", "units_per_second")
ERRORS = (OSError, ValueError, TypeError, KeyError, RecursionError, OverflowError)


def compare(before, after, *, metric="median_s", threshold=10.0, minimum=10, max_cv=0.20):
    if (metric not in METRICS or not math.isfinite(threshold) or threshold < 0
            or not math.isfinite(max_cv) or max_cv < 0 or not 2 <= minimum <= 10000):
        raise ValueError("invalid comparison policy")
    plan = before["plan"]
    if plan != after["plan"] or not all(plan[key] for key in LABELS):
        raise ValueError("incompatible or unidentified plans")
    a, b = before["statistics"], after["statistics"]
    if a is None or b is None:
        raise ValueError("unsuccessful benchmark")
    reasons = []
    if plan["runs"] < minimum:
        reasons.append("insufficient samples")
    if a[metric] is None or b[metric] is None:
        reasons.append("insufficient percentile observations")
    if any(s["cv"] is None or s["cv"] > max_cv for s in (a, b)):
        reasons.append("variability exceeds policy or is unknown")
    change = None
    result = "inconclusive"
    if a[metric] is not None and b[metric] is not None:
        change = 100 * (b[metric] - a[metric]) / a[metric]
        slowdown = -change if metric == "units_per_second" else change
        if not reasons:
            exceeds = slowdown > threshold and not math.isclose(slowdown, threshold, rel_tol=0, abs_tol=1e-10)
            result = "regression" if exceeds else "within budget"
    return {"metric": metric, "threshold_percent": threshold, "minimum": minimum, "max_cv": max_cv,
            "baseline": a[metric], "candidate": b[metric], "change_percent": change,
            "result": result, "warnings": reasons}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("--metric", choices=METRICS, default="median_s")
    parser.add_argument("--threshold", type=float, default=10.0, help="allowed deterioration in percent")
    parser.add_argument("--min-samples", type=int, default=10)
    parser.add_argument("--max-cv", type=float, default=0.20)
    parser.add_argument("--gate", action="store_true", help="fail on a regression or inconclusive sample")
    parser.add_argument("--json-report", type=Path)
    args = parser.parse_args(argv)
    try:
        if args.baseline.samefile(args.candidate):
            parser.error("use two independent benchmark files")
        result = compare(read_benchmark(args.baseline), read_benchmark(args.candidate),
                         metric=args.metric, threshold=args.threshold, minimum=args.min_samples,
                         max_cv=args.max_cv)
        if args.json_report:
            publish_text(args.json_report, json.dumps(result, indent=2, allow_nan=False) + "\n")
    except ERRORS:
        parser.error("check healthy benchmarks, matching plans and IDs, policy and new output path")
    print("Gate" if args.gate else "Advisory", args.metric, result["result"])
    if result["change_percent"] is not None:
        print(f'Baseline {result["baseline"]:.6g}, candidate {result["candidate"]:.6g}, '
              f'change {result["change_percent"]:+.2f}%')
    for reason in result["warnings"]:
        print("Warning:", reason)
    if args.gate:
        return {"within budget": 0, "regression": 1, "inconclusive": 2}[result["result"]]
    return 0


if __name__ == "__main__":
    sys.exit(main())
