# Troubleshooting

Start with the earliest place where the observation differed from your expectation. Use the [cookbook](COOKBOOK.md) to reproduce one small case.

| Symptom | Check first | Action |
| --- | --- | --- |
| WSL cannot find the workspace | Is this the inner directory containing `MODULE.bazel`? | Follow the [WSL setup checks](../../examples/inventory/SETUP.md). Run from the Linux shell. Use Linux paths. The starter preparation script instead takes the outer Git clone. |
| A proof passes but a requirement fails | Compare the original requirement with the new postcondition | [Check the packing boundaries](COMPATIBILITY.md) |
| All compiler modes give the same wrong answer | Check the independent model and mutation setting | [Repeat without the deliberate defect](COMPATIBILITY.md) |
| A second compiler demo exits 2 without a new dashboard | Does the folder given to `--output` already exist? | The first result is kept. Run `compatibility_lab.py --demo` again with a [fresh folder](COMPATIBILITY.md), such as `--output tour-2`. Both dashboards stay readable. |
| Compiler evidence is missing | Check the core interface, action freshness, digest and complete set of files | [Run a fresh collection](COMPATIBILITY.md) in a disposable module |
| A worker stalls | Check progress counters and active wait edges | [Try the slow owner and opposing locks](RELIABILITY.md) before calling a timeout a deadlock |
| A retry deducts twice | Check the balance immediately after the lost reply | [Replay the same key](RELIABILITY.md) and compare the second balance |
| Worker rates change sharply | Check process startup, trial count, input and background work | [Use matched cohorts](RELIABILITY.md) and retain every observation |
| A performance result is inconclusive | Check sample count, tail requirements and variability on both sides | [Repeat the control experiment](PERFORMANCE.md) under comparable conditions |
| No compiler or proof timings appear | Check the label, build success, cache and event settings | [Inspect the selected actions](PERFORMANCE.md). Missing times cannot support a speed claim. |
| A command hangs | Check which process is blocked | Set a [process deadline](../../README.md#bound-a-hung-command). Check separate Bazel test and case verdicts. |
| First attempt passes and later ones fail | Check for files or other state shared across invocations | Try [isolated working directories](../../examples/isolation/README.md) with the same input |
| A replay passes | Check its seed and case list | Keep the original result. Check [local failure evidence](../../README.md#keep-only-unsuccessful-output) for the first failed attempt |
| Setup check passes but Bazel fails | The setup check inspects metadata only | Check the local toolchain, dependencies, available memory and the first build diagnostic. |
| No completed candidate and CI exits 2 | Setup, build, event collection or reporting may have failed | Check for a matching uncached result and a writable, new output directory. Ignore incomplete output. Inspect the actual proof diagnostic before reporting a contract failure. |
| An older report shows N/A for test failures and timeouts | Look for `runs[].outcome` | Keep the measured rate. Never infer a timeout from exit 3 or duration. |
| A case timed out but target timeouts show zero | Compare the per-case entry with the Bazel target verdict | A project case can time out inside a target marked `fail`. Count the failure once at target level. |
| The entire Bazel target timed out | Look for a matching `TIMEOUT` event and exit 3 | The target outcome is `timeout` and case evidence is unavailable. A collector deadline instead invalidates the sample. |
| A passing target shows N/A for its cases | Check the expected names and local log freshness | Require an exact case list, matching footer and fresh, matching local log up to 64 KiB. Extra diagnostic lines may prevent parsing. Keep the target verdict and report the gap. |
| JUnit shows just one test in a suite | Check whether `case_results` is null | That record represents the target. Do not count it as an observed case. |
| A saved baseline is rejected | Check the target, case ID, names and report completeness | Use the same manifest and measurement scope. Never strip labels to force a comparison. |
| A retry passes but CI still fails | Read all attempts | A verified unsuccessful attempt makes the CI command exit 1. The comparison command exits 1 only for an increased failure rate. |
| macOS stays queued or is cancelled | Did GitHub start any test steps? | Check runner availability and annotations. Retry an allocation failure without changing test expectations. |

## Where did the run stop?

Use [Evidence lab 5](LABS.md) to try `--diagnose`. Inspect `summary.md` and `diagnostics.json`. A compilation or proof failure has no test rate. A runtime failure has a completed Bazel test result. Keep incomplete samples out of the dashboard and rerun privately to inspect the original tool output.

## What can I share?

Use public names only. Review JSON, XML, HTML and summaries before publication. Retain private paths, raw logs, credentials, Bazel events, caches and compilers on the trusted host. If a reproduction needs sensitive inputs, substitute a small public example and label it synthetic.

For a reproducible issue, include the revisions, host type, test target, intended behavior, observed layer, control and smallest safe reproduction. See [reporting guidance](../../SUPPORT.md).
