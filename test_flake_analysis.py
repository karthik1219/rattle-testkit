"""Regression tests for saved evidence and intermittent behavior."""
from contextlib import redirect_stderr, redirect_stdout
import io
import json
import os
from pathlib import Path
import tempfile
import unittest

import flake_analysis as analysis


class FlakeAnalysis(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def save(self, name, codes, **fields):
        path = self.root / name
        passed = codes.count(0)
        label = "ALL PASS" if passed == len(codes) else "ALL FAIL" if not passed else "MIXED"
        data = dict(demo=False, result=label, passed=passed, failed=len(codes) - passed,
                    runs=[dict(run=i, exit_code=c) for i, c in enumerate(codes, 1)])
        data.update(fields)
        path.write_text(json.dumps(data), encoding="utf-8")
        return path

    def test_switches_and_recoveries_from_recorded_stack(self):
        folder = Path(__file__).resolve().parent / "examples/stack-history"
        data = analysis.analyze([folder / (name + ".json")
                                 for name in ("baseline", "regression", "recovery")])
        group = data["groups"][0]
        self.assertEqual(group["overall"]["counts"]["nonzero"], 2)
        cases = list(group["cases"].values())
        self.assertEqual(sum(c["signal"] == "all passed" for c in cases), 3)
        self.assertEqual(cases[-1]["counts"]["fail"], 2)
        self.assertEqual((cases[-1]["switches"], cases[-1]["recoveries"]), (2, 1))

    def test_distinct_inputs_do_not_imply_intermittency(self):
        def batch(name, codes):
            runs = [dict(run=i, exit_code=c, seed=10 + i) for i, c in enumerate(codes, 1)]
            return self.save(name, codes, runs=runs, case_id="orders", seed_mode="sequence",
                             replay=dict(run=2, seed=12, exit_code=0))
        a = batch("first", [0, 3, 0])
        b = batch("again", [0, 3, 0])
        self.assertEqual(analysis.analyze([a])["groups"][1]["overall"]["signal"], "insufficient")
        result = analysis.analyze([a, b])
        self.assertEqual(result["excluded_replays"], 2)
        self.assertEqual([g["overall"]["signal"] for g in result["groups"]],
                         ["all passed", "all unsuccessful", "all passed"])

    def test_hard_link_does_not_repeat_a_seed_observation(self):
        report = self.save("first", [3], case_id="job", requested_runs=3, seed_mode="sequence",
                           runs=[dict(run=1, exit_code=3, seed=7)])
        alias = self.root / "latest"
        os.link(report, alias)

        message = io.StringIO()
        with redirect_stderr(message), self.assertRaises(SystemExit) as error:
            analysis.main([str(report), str(alias)])
        self.assertEqual(error.exception.code, 2)
        self.assertIn("list each report only once", message.getvalue())

    def test_same_seed_can_recover_across_plans(self):
        a = self.save("a", [3], case_id="job", requested_runs=3, seed_mode="sequence",
                      runs=[dict(run=1, exit_code=3, seed=7)])
        b = self.save("b", [0, 0], case_id="job", seed_mode="fixed",
                      runs=[dict(run=i, exit_code=0, seed=7) for i in (1, 2)])
        result = analysis.analyze([a, b])
        self.assertEqual(result["early_stops"], 1)
        self.assertEqual(len(result["groups"]), 1)
        row = result["groups"][0]["overall"]
        self.assertEqual((row["signal"], row["recoveries"]), ("intermittent", 1))
        self.assertEqual(row["counts"]["timeout"], 0)

    def test_verified_target_timeout_is_separate_from_case_timeout(self):
        name = "orders::limit"
        data = [("fail", "timeout"), ("timeout", None), ("pass", "ignored"), ("pass", "pass")]
        cases = [dict(run=i, exit_code=0 if verdict == "pass" else 3, outcome=verdict,
                      case_results={name: status} if status else None)
                 for i, (verdict, status) in enumerate(data, 1)]
        path = self.save("cases", [3, 3, 0, 0], target="//orders:orders_test", case_id="orders",
                         case_names=[name], runs=cases)
        group = analysis.analyze([path])["groups"][0]
        self.assertEqual(group["overall"]["counts"]["fail"], 1)
        self.assertEqual(group["overall"]["counts"]["timeout"], 1)
        case = group["cases"][name]
        self.assertEqual(case["observed"], 2)
        self.assertEqual(case["signal"], "intermittent")
        self.assertEqual(case["switches"], 0)
        self.assertEqual(case["counts"], {"timeout": 1, "fail": 0, "missing": 1,
                                          "nonzero": 0, "ignored": 1, "pass": 1})

    def test_incompatible_or_invalid_samples_are_rejected(self):
        a = self.save("a", [3, 0])
        b = self.save("b", [0, 3])
        c = self.save("c", [0, 3], case_id="a")
        d = self.save("d", [0, 3], case_id="b")
        e = self.save("e", [0, 3], case_id="a", seed_mode="fixed",
                      runs=[dict(run=i, exit_code=code, seed=1) for i, code in enumerate([0, 3], 1)])
        bad = self.save("invalid", [0, 3], failed=0)
        for paths in ([a, b], [a, c], [c, d], [c, e], [bad]):
            with self.assertRaises(ValueError):
                analysis.analyze(paths)

    def test_cli_preserves_prior_output_and_drops_private_fields(self):
        a = self.save("example", [0, 3, 0], target="//private:example", logs="sensitive")
        out = self.root / "summary.json"
        console = io.StringIO()
        args = [str(a), "--json", str(out)]
        with redirect_stdout(console), redirect_stderr(io.StringIO()):
            self.assertEqual(analysis.main(args), 0)
            before = out.read_bytes()
            with self.assertRaises(SystemExit):
                analysis.main(args)
            with self.assertRaises(SystemExit):
                analysis.main([str(a), str(a)])
        self.assertEqual(out.read_bytes(), before)
        for value in ("sensitive", "private", str(self.root)):
            self.assertNotIn(value, console.getvalue() + before.decode())
