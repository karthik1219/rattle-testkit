# Contributing to Rattle Testkit

You can work on the Python CLI with Python 3.8+ and the standard library.
No Rattle installation is needed for the 24 local checks.

1. Pick a [good first issue](https://github.com/karthik1219/rattle-testkit/issues?q=is%3Aopen+label%3A%22good+first+issue%22). Comment with your approach so others can coordinate.
2. Fork the repository, clone your fork and create a branch.
3. From the repository root, try the demo and run the suite.

```sh
python3 testkit.py --demo
python3 -m unittest -v
```

On Windows, use `py` instead of `python3`. The demo intentionally shows
a mixed result. Without `RATTLE_DIR`, expect 24 checks to pass and
the live integration check to skip. Report that skip in your pull request.

For live testing, follow the [Linux setup](README.md#reproduce-the-source-build-and-suite).
Set `RATTLE_DIR` to the inner Rattle directory and run `python3 verify_live.py`.
Only claim live verification when the integration check passes with zero skips.

## Before opening a pull request

- Add a test in the relevant `test_*.py` file for any behavior change and update the README examples if output changes.
- Preserve the exit codes and use only trusted commands that are safe to repeat.
- Link the issue, explain the change and include the test command and outcome.
  Remove personal paths and secrets from logs.

For bugs, include a minimal reproducer, expected and actual output,
your operating system and Python version. Include the Rattle revision
for integration problems.
