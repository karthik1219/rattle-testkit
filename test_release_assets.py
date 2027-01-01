"""Release packaging exercises synthetic data only."""
from contextlib import redirect_stdout, redirect_stderr
import hashlib
import io
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import release_assets as release


class ReleaseAssets(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name) / "out"

    def invoke(self, action):
        stream = io.StringIO()
        with redirect_stdout(stream), redirect_stderr(stream):
            result = release.main([action, str(self.folder)])
        self.assertNotIn(str(self.folder), stream.getvalue())
        return result

    def test_changelog_has_current_version(self):
        headings = (release.ROOT / "CHANGELOG.md").read_text(encoding="utf-8").splitlines()
        self.assertEqual(headings.count("## " + release.version()), 1)

    def test_invalid_versions(self):
        for value in ("0.1", "0.01.0", "../1.0.0", "v1.0.0"):
            with patch.object(Path, "read_text", return_value=value), self.assertRaises(ValueError):
                release.version()

    def test_exact_assets_and_digests(self):
        self.assertEqual(self.invoke("--output"), 0)
        self.assertEqual(self.invoke("--verify"), 0)
        files = list(self.folder.iterdir())
        prefix = "rattle-testkit-" + release.version()
        self.assertCountEqual([p.name for p in files],
                              [prefix + "-exercise.html", prefix + "-guide.html", "SHA256SUMS"])
        hashes = (self.folder / "SHA256SUMS").read_text(encoding="ascii").splitlines()
        self.assertEqual(len(hashes), 2)
        for line in hashes:
            digest, name = line.split("  ")
            self.assertEqual(hashlib.sha256((self.folder / name).read_bytes()).hexdigest(), digest)
        demo = (self.folder / (prefix + "-exercise.html")).read_text(encoding="utf-8")
        self.assertIn("Synthetic exercise", demo)
        self.assertIn("No compiler run", demo)

    def test_stale_guide_is_rejected(self):
        with patch.object(release.build_guide, "digest", return_value="stale"):
            self.assertEqual(self.invoke("--output"), 2)
            self.assertFalse(self.folder.exists())

    def test_preserve_directory_and_reject_unlisted_files(self):
        self.assertEqual(self.invoke("--output"), 0)
        extra = self.folder / "notes.txt"
        extra.write_bytes(b"private")
        self.assertEqual(self.invoke("--output"), 2)
        self.assertEqual(self.invoke("--verify"), 2)
        self.assertEqual(extra.read_bytes(), b"private")

    def test_changed_files(self):
        self.assertEqual(self.invoke("--output"), 0)
        manifest = self.folder / "SHA256SUMS"
        manifest.write_bytes(b"x" * manifest.stat().st_size)
        self.assertEqual(self.invoke("--verify"), 2)

    def test_same_size_exercise_change_is_rejected(self):
        self.assertEqual(self.invoke("--output"), 0)
        self.assertEqual(self.invoke("--verify"), 0)
        exercise = self.folder / ("rattle-testkit-" + release.version() + "-exercise.html")
        original = exercise.read_bytes()
        changed = bytearray(original)
        changed[0] ^= 1
        exercise.write_bytes(changed)
        self.assertEqual(exercise.stat().st_size, len(original))
        self.assertEqual(self.invoke("--verify"), 2)
        exercise.write_bytes(original)
        self.assertEqual(self.invoke("--verify"), 0)

    def test_absent_download(self):
        self.assertEqual(self.invoke("--verify"), 2)
