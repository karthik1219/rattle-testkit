"""Run the full suite and require a passing live Rattle integration test."""
import os
from pathlib import Path
import sys
import unittest


LIVE_TEST = "test_testkit.TestKit.test_live_rattle_stack"


class ReleaseResult(unittest.TextTestResult):
    live_passed = False

    def addSuccess(self, test):
        super().addSuccess(test)
        if test.id() == LIVE_TEST:
            self.live_passed = True

    def wasSuccessful(self):
        return (super().wasSuccessful() and self.live_passed
                and not self.skipped and not self.expectedFailures)


def main():
    root = os.environ.get("RATTLE_DIR")
    if not root or not (Path(root) / "tests/runner/stack/BUILD.bazel").is_file():
        print("Set RATTLE_DIR to the inner Rattle folder containing "
              "tests/runner/stack/BUILD.bazel.", file=sys.stderr)
        return 2

    suite = unittest.TestLoader().discover(str(Path(__file__).resolve().parent))
    result = unittest.TextTestRunner(verbosity=2, resultclass=ReleaseResult).run(suite)
    if not result.live_passed:
        print(f"Required live check did not pass: {LIVE_TEST}", file=sys.stderr)
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main())
