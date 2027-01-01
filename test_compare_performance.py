"""Deterministic timing fixtures, independent of host load."""
from contextlib import redirect_stderr, redirect_stdout
import io
import json
from pathlib import Path
import tempfile
import unittest

from benchmark import assemble
from compare_performance import compare, main
from test_benchmark import plan, row


def sample(ms=100, runs=10, **settings):
    return assemble(plan(runs=runs, **settings), [row(100)], [row(ms*1000000)] * runs)


class Comparisons(unittest.TestCase):
    def test_direction_and_boundary(self):
        self.assertEqual(compare(sample(), sample(110))["result"], "within budget")
        self.assertEqual(compare(sample(), sample(111))["result"], "regression")
        self.assertEqual(compare(sample(), sample(111), metric="units_per_second")["result"],
                         "within budget")
        slow = compare(sample(), sample(125), metric="units_per_second")
        self.assertEqual((slow["change_percent"], slow["result"]), (-20, "regression"))
        self.assertEqual(compare(sample(125), sample())["result"], "within budget")

    def test_gate_detects_one_nanosecond_over_budget(self):
        baseline = sample(20000)
        boundary = sample(22000)
        slower = assemble(plan(runs=10), [row(100)], [row(22000000001)] * 10)
        self.assertEqual(compare(baseline, boundary)["result"], "within budget")
        self.assertEqual(compare(baseline, slower)["result"], "regression")

    def test_low_count_percentiles_and_noise(self):
        self.assertEqual(compare(sample(runs=2), sample(200, 2))["result"], "inconclusive")
        self.assertIsNone(compare(sample(), sample(), metric="p95_s")["change_percent"])
        noisy = assemble(plan(runs=10), [row(1)], [row(1)]*9 + [row(5000)])
        self.assertEqual(compare(sample(), noisy)["result"], "inconclusive")

    def test_compatibility_and_failure(self):
        for settings in (dict(units=5), dict(host_id=None), dict(host_id="other"),
                         dict(toolchain_id="v2"), dict(case_id="different"), dict(timeout_seconds=3)):
            with self.assertRaises(ValueError):
                compare(sample(), sample(**settings))
        with self.assertRaises(ValueError):
            compare(sample(host_id=None), sample(host_id=None))
        with self.assertRaises(ValueError):
            compare(sample(), dict(sample(), statistics=None))
        for change in (dict(max_cv=-1), dict(minimum=1), dict(threshold=float("nan"))):
            with self.assertRaises(ValueError):
                compare(sample(), sample(), **change)

    def test_advisory_and_gate_exit_codes(self):
        with tempfile.TemporaryDirectory() as root, redirect_stdout(io.StringIO()), \
                redirect_stderr(io.StringIO()):
            a, b, out = [Path(root) / n for n in ("a", "b", "out")]
            a.write_text(json.dumps(sample()))
            b.write_text(json.dumps(sample(125)))
            args = [str(a), str(b)]
            self.assertEqual(main(args), 0)
            self.assertEqual(main(args + ["--gate", "--json-report", str(out)]), 1)
            self.assertEqual(json.loads(out.read_text())["result"], "regression")
            self.assertEqual(main(args + ["--gate", "--metric", "p99_s"]), 2)
            with self.assertRaises(SystemExit):
                main(args + ["--json-report", str(out)])
            with self.assertRaises(SystemExit):
                main([str(a), str(a)])
