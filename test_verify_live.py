"""Check the release policy using tiny in-memory test suites."""
import io
import os
import unittest
from unittest.mock import patch

import verify_live


class ReleaseChecks(unittest.TestCase):
    def test_missing_workspace(self):
        with patch.dict(os.environ, {"RATTLE_DIR": ""}), patch("sys.stderr", io.StringIO()):
            self.assertEqual(verify_live.main(), 2)

    def test_required_check_must_run_and_pass(self):
        def required():
            pass

        def other():
            pass

        def skipped():
            raise unittest.SkipTest("unavailable")

        def failed():
            raise AssertionError("failure")

        runner = unittest.TextTestRunner(stream=io.StringIO(), resultclass=verify_live.ReleaseResult)
        with patch.object(verify_live, "LIVE_TEST", unittest.FunctionTestCase(required).id()):
            for checks, expected in [
                ([required, other], True),
                ([other], False),
                ([required, skipped], False),
                ([required, failed], False),
            ]:
                with self.subTest(checks=checks):
                    suite = unittest.TestSuite(unittest.FunctionTestCase(fn) for fn in checks)
                    self.assertEqual(runner.run(suite).wasSuccessful(), expected)
