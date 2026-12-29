# Security policy

## Reporting a vulnerability

Please do not report a suspected vulnerability in a public issue, pull request or discussion. Public details can put users at risk before a fix is available.

Use GitHub private vulnerability reporting for this repository if the option is shown under the Security tab. If that option is not available, open a public issue that only asks the maintainer for a private contact route. Do not include exploit steps, credentials, tokens, private report data or other sensitive details in that issue.

## What to include in a private report

- The affected file, function or command, such as `testkit.py`, `verify_live.py` or `compare_reports.py`.
- The version or commit you tested.
- A minimal example that shows the problem, using synthetic data.
- The impact you observed and any conditions needed to reproduce it.
- A suggested fix, if you have one.

## Handling reports

Reports should be checked against the current `main` branch before a fix is prepared. A fix should include a regression test where practical, and public notes should avoid details that would help misuse before users have had a reasonable chance to update.

## Safe testing

Only test against systems and data you own or have permission to test. Rattle reports and live verification output can contain environment details, so remove secrets, personal data and internal host names before sharing any example.
