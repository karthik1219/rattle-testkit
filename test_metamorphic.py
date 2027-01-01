from pathlib import Path
import subprocess
import unittest
from unittest.mock import patch

import metamorphic as lab


def model(a, b, divisor=10):
    return (min(a, b), max(a, b), a - b if a >= b else a,
            a // divisor, b, a, a // 2, a >> 1, b, a)


def packing(a, b):
    return model(a, b, 11)


def inventory(a, b):
    out = list(model(a, b))
    if b > a:
        out[2] = 0
    return tuple(out)


class RelationTests(unittest.TestCase):
    def test_generated(self):
        inputs = lab.generate(42, 32)
        self.assertEqual(inputs, lab.generate(42, 32))
        self.assertNotEqual(inputs, lab.generate(43, 32))
        self.assertTrue(all(map(lab.valid, inputs)))

    def test_bounds(self):
        for seed, count in [(-1, 1), (2**32, 1), (0, 0), (1, 257)]:
            with self.assertRaises(ValueError):
                lab.generate(seed, count)
        for pair in [(-1, 1), (246, 1), (0, 256), (1, True), (0,)]:
            with self.assertRaises(ValueError):
                lab.evaluate(model, pair)

    def test_boundary_controls(self):
        for pair in [(0, 0), (245, 255), (245, 245), (9, 10)]:
            self.assertEqual(lab.evaluate(model, pair), ())

    def test_six_relations(self):
        for index, name in [(0, "sort_twice"), (2, "rejected_order"), (3, "another_box"),
                            (4, "reverse_twice"), (6, "halve"), (8, "push_pop")]:
            def altered(a, b):
                row = list(model(a, b))
                row[index] = (row[index] + 1) % 256 if index != 3 else 0
                return tuple(row)
            self.assertIn(name, lab.evaluate(altered, (2, 10)))

    def test_no_failure(self):
        result = lab.exercise(model, lab.generate(42, 32))
        self.assertIsNone(result["witness"])
        self.assertEqual(sum(result["failures"].values()), 0)

    def test_packing(self):
        data = lab.exercise(packing, [(143, 101)])
        self.assertEqual(data["witness"]["reduced"], [0, 0])
        self.assertEqual(lab.evaluate(packing, (0, 0)), ("another_box",))

    def test_inventory(self):
        data = lab.exercise(inventory, [(163, 57), (1, 0)])
        self.assertEqual(data["failures"]["rejected_order"], 2)
        self.assertEqual(data["witness"]["reduced"], [1, 0])
        self.assertEqual(lab.evaluate(inventory, (0, 0)), ())

    def test_different_failure_cannot_replace_original(self):
        def check(pair):
            return ("a",) if pair[0] >= 2 else ("b",)
        self.assertEqual(lab.reduce_failure((5, 3), check, ("a",))[0], (2, 0))

    def test_two_broken_relations_stay_together(self):
        """A pair that breaks only one of two relations is smaller, but another failure."""
        both = ("first", "second")
        seen = {}

        def check(pair):
            broken = []
            if pair[0] >= 2:
                broken.append("first")
            if pair[1] >= 3:
                broken.append("second")
            seen[pair] = tuple(broken)
            return seen[pair]

        reduced, trials = lab.reduce_failure((5, 6), check, both)
        self.assertEqual(reduced, (2, 3))
        self.assertGreater(trials, 0)
        self.assertEqual(seen[(0, 6)], ("second",))
        self.assertEqual(seen[(2, 0)], ("first",))
        self.assertEqual(check(reduced), both)

    def test_revisit_coordinates(self):
        def check(pair):
            return ("a",) if pair[0] >= pair[1] else ()
        self.assertEqual(lab.reduce_failure((4, 3), check, ("a",))[0], (0, 0))

    def test_unstable(self):
        for outcomes in [[()], [("a",), ()]]:
            with self.assertRaises(ValueError):
                lab.reduce_failure((0, 0), lambda p: outcomes.pop(0), ("a",))

    def test_budget(self):
        with self.assertRaises(ValueError):
            lab.reduce_failure((1, 1), lambda p: ("a",), ("a",), budget=0)

    def test_driver_error(self):
        for code, raw in [(1, b"1 " * 10), (0, b"2"), (0, b"256 " * 10), (0, b"x " * 10)]:
            with patch("subprocess.run", return_value=subprocess.CompletedProcess([], code, raw)):
                with self.assertRaises(ValueError):
                    lab.execute(Path("."), 0, 0)

    def test_timeout_never_shrinks(self):
        with patch("subprocess.run", side_effect=subprocess.TimeoutExpired("driver", 5)):
            with self.assertRaises(subprocess.TimeoutExpired):
                lab.execute(Path("."), 0, 0)

    def test_mutations_apply_once(self):
        source = lab.SOURCE.read_text(encoding="utf-8")
        for old, new in lab.MUTANTS.values():
            self.assertEqual(source.count(old), 1)
            self.assertNotEqual(old, new)
