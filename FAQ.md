# Frequently asked questions

## What is rattle-testkit for?

It provides small Python helpers and scripts for checking test reports and live verification results in a repeatable way.

## Which Python version should I use?

Use a current Python 3 release and run the scripts from the repository root so relative paths resolve as expected. If a script fails to start, include the full traceback in your report.

## How do I run the tests?

Run the test files with your usual Python test runner from the repository root. The main test files are test_testkit.py, test_compare_reports.py, and test_verify_live.py.

## What is the difference between testkit.py and verify_live.py?

testkit.py holds the reusable checking helpers. verify_live.py is the script used for live verification runs. compare_reports.py compares report outputs.

## Why did a comparison fail?

Check that both reports use the same format, that the input paths are correct, and that no stale report from an earlier run is being compared. Re-run with the smallest pair of reports that still shows the difference.

## Where can I get help?

See SUPPORT.md for support guidance. Include your Python version, the command you ran, the input file names, and the full error output. Remove secrets or private data from any sample report before sharing it.
