import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import compatibility as kit


class CompatibilityTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        binary = self.root / "build" / "rattle"
        binary.parent.mkdir()
        binary.write_bytes(b"example")
        self.sample = self.observe()
        self.path = self.root / "sample.json"

    def observe(self, version="bazel 9.3.1", help_text="  mir ROOT\n  theorem ROOT",
                machine="AMD64"):
        with patch.object(kit, "probe", side_effect=[help_text, version]), \
                patch("platform.machine", return_value=machine), \
                patch("platform.system", return_value="Linux"):
            return kit.observe(self.root, "a"*40, "//a:b", "rt", "proved", "default")

    def test_roundtrip(self):
        kit.save_report(self.path, self.sample)
        self.assertEqual(kit.compare(self.sample, kit.load_report(self.path))["status"], "match")

    def test_no_clobber(self):
        kit.save_report(self.path, self.sample)
        with self.assertRaises(FileExistsError):
            kit.save_report(self.path, {})

    def test_revision_and_binary_are_independent(self):
        for field in ("revision", "compiler_sha256"):
            other = dict(self.sample, **{field: "b"*len(self.sample[field])})
            self.assertEqual(kit.compare(self.sample, other)["changed"], [field])

    def test_mode_and_target(self):
        other = dict(self.sample, target="//b:c", mode="baseline")
        self.assertEqual(kit.compare(self.sample, other)["changed"], ["target", "mode"])

    def test_changed_and_unknown(self):
        other = dict(self.sample, revision=None, verification="unproved")
        self.assertEqual(kit.compare(self.sample, other),
                         dict(status="inconclusive", missing=["revision"], changed=["verification"]))

    def test_absent_tool_metadata(self):
        other = self.observe("private", "")
        self.assertEqual(kit.compare(other, other)["missing"], ["bazel", "steps"])

    def test_allowlisted_probes(self):
        self.assertNotIn("private", json.dumps(self.observe("bazel 0.1.0 private", "  mir private")))
        self.assertEqual(self.sample["steps"], ["mir", "theorem"])
        self.assertEqual(self.sample["arch"], "x86_64")

    def test_unknown_cpu_is_missing_evidence(self):
        unknown = self.observe(machine="UNSUPPORTED-MOCK-CPU")
        self.assertIsNone(unknown["arch"])
        kit.save_report(self.path, unknown)
        raw = self.path.read_text(encoding="utf-8")
        self.assertIsNone(json.loads(raw)["arch"])
        self.assertNotIn("unsupported-mock-cpu", raw.lower())
        for before, after in ((unknown, unknown), (self.sample, unknown),
                              (unknown, self.sample)):
            self.assertEqual(kit.compare(before, after),
                             dict(status="inconclusive", missing=["arch"], changed=[]))
        self.assertEqual(self.sample["arch"], "x86_64")
        self.assertEqual(kit.compare(self.sample, self.sample)["status"], "match")

    def test_reject_public_field_injection(self):
        for key, value in (("target", "//../secret:a"), ("revision", 12),
                           ("arch", "<script>"), ("steps", ["mir", "mir"]), ("log", "raw")):
            with self.assertRaises(ValueError):
                kit.snapshot(dict(self.sample, **{key: value}))

    def test_duplicate_and_large_inputs(self):
        for data in (b'{"x":0,"x":1}', b" "*65536 + b"1"):
            self.path.write_bytes(data)
            with self.assertRaises(ValueError):
                kit.load_report(self.path)

    def test_schema_required(self):
        with self.assertRaises(ValueError):
            kit.compare(self.sample, {"schema": 1})

    def test_compare_exit_codes(self):
        kit.save_report(self.path, self.sample)
        for version, code in [("9.3.1", 0), ("9.4.0", 1), (None, 2)]:
            other = self.root / str(code)
            kit.save_report(other, dict(self.sample, bazel=version))
            with patch("builtins.print"):
                self.assertEqual(kit.main(["compare", str(self.path), str(other)]), code)

    def test_no_diagnostic_leak(self):
        with patch("builtins.print") as printer:
            self.assertEqual(kit.main(["compare", str(self.path), str(self.path)]), 2)
            self.assertNotIn(str(self.path), str(printer.call_args))
