# Troubleshooting

Use this guide when a test run, report comparison, or live verification in rattle-testkit gives an unexpected result. Start by confirming which part failed: `testkit.py`, `compare_reports.py`, or `verify_live.py`.

## Record your setup first

Note your Python version, operating system, the rattle-testkit commit you are using, and the exact command you ran. Keep the input files and generated JSON results, but remove tokens, private URLs, and personal data before sharing them.

## A test run fails

1. Run the smallest test case that still fails.
2. Confirm that the API or service under test is reachable from the same machine and network.
3. Check the first failure in the output. A failed setup step or authentication response can make later checks fail for the same reason.
4. Confirm that any required token is present in the environment the test process actually uses, without printing the token itself.
5. Rerun the same case once more. If the result changes between runs, record both results and the time of each run.

## Report comparison looks wrong

- Confirm that the baseline and current report files are the pair you intended, and that neither file is an older result with a similar name.
- Check that both files contain complete JSON. A truncated report can look like a large set of missing results.
- Compare one differing entry by hand before trusting a summary count.
- If the same test appears more than once, check whether the reports were generated with the same test selection.

## Live verification fails

- Separate network problems from test problems by checking whether the service responds at all from the same environment.
- Confirm that the target address and environment are the ones you intended, especially when switching between local, staging, and production systems.
- Note the status code and the first error message, with secrets removed.
- Avoid repeated live runs against a shared service while diagnosing. Reduce the run to the smallest check that shows the problem.

## Reporting a problem

Open an issue with the setup details above, the command you ran, the smallest input that reproduces the problem, the expected result, and the actual result. Attach report files only after removing tokens, private addresses, and personal data.
