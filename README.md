# Rattle Testkit

**An independent testing toolkit for QA engineers and developers working with [Anthropic’s Rattle](https://github.com/anthropics/rattle).**

Use Testkit to check your development environment, run Bazel tests repeatedly and compare results before and after a code change. Save the results as JSON for CI or open an offline HTML dashboard to see when a failure first appeared and whether it came back.

**[Community field guide](docs/community/README.md)** · [Testing cookbook](docs/community/COOKBOOK.md) · [Troubleshooting](docs/community/TROUBLESHOOTING.md) · [Keyword reference](docs/community/KEYWORDS.md) · [Test area map](docs/community/SUITES.md)

Open `docs/community/index.html` locally for a searchable offline guide and an interactive regression exercise. No compiler or local server is required.

**Contributions welcome.** [Pick a first task](CONTRIBUTING.md#start-here) or [propose a testing recipe](https://github.com/karthik1219/rattle-testkit/issues/new?template=testing-recipe.yml). You can contribute with Python alone.

**New to Rattle?** [Investigate a recorded regression](#find-the-failing-case) with Python alone. You can also [try the demo](#try-it-in-30-seconds) or repeat any trusted command that returns zero on success.

**Want a worked QA project?** [Write your first three tests](examples/even/README.md), then [investigate a stock reservation defect](examples/inventory/README.md). Follow eight requirements through contracts, seeded tests, a deliberate mutation, a repair and a two-target CI suite. Start with [Windows, WSL2 and Linux setup](examples/inventory/SETUP.md).

**Already have a Rattle build?** [Check your setup](#check-setup) and [run a live test](#run-a-real-rattle-test). [Test your own Rattle library](examples/projects/README.md) with a public case list, a CI action and individual results in HTML and JUnit.

**Did a test actually run?** Add [`--diagnose`](RATTLE_CI.md#identify-the-failing-stage) to `rattle_ci.py` to distinguish setup, compilation, contract verification and runtime failures. It records Bazel's exit code separately and keeps incomplete samples out of comparisons.

**Designing tests?** [Work through six Rattle testing techniques](docs/community/TECHNIQUES.md). Predict the failing case offline or run `python3 cookbook.py --workspace "$RATTLE_DIR" --output "$LAB/six"` after [preparing a disposable workspace](examples/projects/README.md#prepare-a-disposable-workspace).

**Checking several packages?** [Run a suite](examples/suites/README.md) to see separate results for each target. Start with a two-target smoke check or run all six healthy cookbook libraries. Open the root dashboard to inspect each project, import the combined JUnit file or [set up pull request and scheduled checks](examples/suites/README.md#run-smoke-tests-before-merge-and-schedule-full-regressions).

```bash
python3 rattle_ci.py --workspace "$RATTLE_DIR" --suite examples/suites/complete.json --output "$LAB/results"
```

Run from the Testkit root after [preparing the examples](examples/projects/README.md#prepare-a-disposable-workspace). The dashboard is at `$LAB/results/dashboard.html`. For an existing command report, [export one JUnit case per attempt](RATTLE_CI.md#export-a-saved-command-report-to-junit).

**Testing concurrency and recovery?** [Try twelve reliability recipes](docs/community/RELIABILITY.md). Run `python3 reliability_lab.py --demo --output review` and open `review/index.html` for a compiler-free simulation. On a prepared Linux or WSL2 module, use the same dashboard for live Rattle workers, inventory races, bounded watchdogs, controlled failures and endurance profiles.

**Checking a compiler change?** [Try twelve compiler recipes](docs/community/COMPATIBILITY.md). Run `python3 compatibility_lab.py --demo --output tour` and open `tour/index.html` for a synthetic exercise. With an existing build, [check diagnostic errors, proofs, native execution and related inputs](COMPATIBILITY.md).

**Measuring performance?** [Try twelve performance recipes](docs/community/PERFORMANCE.md). Introduce and remove a delay with Python, run five checked inventory workloads with Rattle, or separate compiler actions from proof checks. [Benchmark a command or verified Rattle target](examples/performance/README.md) with separate warmups and measured samples.

## Choose a starting point

| What do you want to do? | Start here | What you need |
| --- | --- | --- |
| Compare compiler and build settings | [Capture an environment](COMPATIBILITY.md) | Prepared module or two saved snapshots |
| Test generated inputs and measure nine mutations | [Property and mutation lab](examples/properties/README.md) | Existing Linux or WSL2 build |
| Catch a boundary error in a library | [Admission example](examples/projects/README.md#how-do-i-catch-an-off-by-one-error) | Existing Linux or WSL2 build |
| Diagnose an unsatisfied contract | [Packing example](examples/projects/README.md#what-does-a-rejected-contract-look-like) | Existing Linux or WSL2 build |
| Investigate a real, recorded failure | [Explore six stack runs](#find-the-failing-case) | Python 3.8+ |
| Diagnose shared state and limit inherited variables | [Process and working directory isolation](examples/isolation/README.md) | Python or a prepared Rattle build |
| Investigate intermittent results by seed and case | [Analyze repeated attempts](examples/intermittent/README.md) | One report or a matching history |
| See how a passing retry can hide a failure | [Try the simulation](#try-it-in-30-seconds) | Python 3.8+ |
| Run tests against your own checkout | [Check setup](#check-setup) and [run a target](#run-a-real-rattle-test) | Prepared Linux or WSL2 build |
| Check a change before merging | [Compare reports](#compare-two-reports) or [investigate a CI failure](RATTLE_CI.md) | Reports from the same test |
| Cover another part of Rattle | [Choose a Bazel target](#choose-a-bazel-target) | Prepared Rattle build |

## Reproduce a randomized failure

Use `--seed 11 --runs 3 --replay-failure` to give a cooperating command inputs 11, 12 and 13 and repeat the first unsuccessful input once. Use `--fixed-seed` to hold the input constant. [Try the Python and Rattle examples](examples/seeded/README.md). The replay stays outside the sample. [Use verified seeds in CI](RATTLE_CI.md#repeat-a-failing-input-in-ci).

## Preview a run

Use `--dry-run` to validate options before an expensive batch. The local preview shows the resolved workspace, target, requested attempts and test cache setting. Keep paths private. It does not launch a command, query Bazel, verify that a target exists or create a report.

```sh
python3 testkit.py --dry-run --rattle-dir "$RATTLE_DIR" --runs 5 \
  --rattle-target //tests/runner/stack:stack_test
python3 rattle_ci.py --dry-run --workspace "$RATTLE_DIR" --target stack --output new-report
```

A target preview requires an explicit local label and a Bazel workspace root. Custom command previews hide the arguments. Remove `--dry-run` to execute the plan. A requested output path must be unused and its parent directory must exist.

### Give each attempt its own scratch directory

Use `--attempt-dir` with a trusted custom command that reads `TESTKIT_ATTEMPT_DIR`. This example creates the same marker exclusively on every attempt.

```sh
python3 testkit.py --attempt-dir --runs 3 -- python3 -c 'import os, pathlib; (pathlib.Path(os.environ["TESTKIT_ATTEMPT_DIR"]) / "marker").touch(exist_ok=False)'
```

The command keeps its working directory and gets a fresh temporary directory in its environment. Testkit removes that directory when the child finishes. Files the command creates elsewhere remain in place. This option provides scratch space only. It does not isolate other process state or forward the variable through Bazel sandboxes.

### Report safety

Testkit writes a private temporary file beside each result, flushes it and publishes it with a hard link. The first writer to publish wins. A competing writer or an unsupported filesystem produces an error without replacing the destination. Use a local filesystem with hard-link support. A crash can leave a hidden `.testkit-*` file. Publication protects individual files and does not guarantee directory durability after a power loss.

## Find the failing case

With Git and Python installed, run these commands once. On Windows, use `py` in place of `python3`. The reports are included in the repository, so you can start without a Rattle compiler.

```sh
git clone https://github.com/karthik1219/rattle-testkit.git
cd rattle-testkit
python3 dashboard.py examples/stack-history/baseline.json examples/stack-history/regression.json examples/stack-history/recovery.json -o history.html
```

Open `history.html` and find the row ending in `calls_both_impls_through_dyn`. Use a fresh output filename if you repeat the command.

| What changed? | Original | Deliberate defect | After restoring the code |
| --- | --- | --- | --- |
| Dynamic dispatch case | 2 passes | 2 failures | 2 passes |
| Other three cases combined | 6 passes | 6 passes | 6 passes |

One push increased the recorded stack length by two. [See how the test caught it](examples/stack-history/README.md). This dashboard replays recorded results. To collect new results for all four stack cases, follow the [live stack guide](RATTLE_CI.md#use-an-existing-linux-or-wsl2-build).

## Try it in 30 seconds

If you already cloned the repository, run only the last command from its root. This simulation uses Python 3.8+ and the standard library. The mixed result is intentional and the demo exits 0.

```sh
git clone https://github.com/karthik1219/rattle-testkit.git
cd rattle-testkit
python3 testkit.py --demo
```

On Windows, use `py` in place of `python3`.

```text
Run 1: PASS (exit 0)
Run 2: FAIL (exit 1)
Run 3: PASS (exit 0)
MIXED: 2/3 passed
```

The demo simulates a failure on the second run. If you only saw the last run, you would miss it. In a real test, inspect the failed run’s output for clues such as shared state or a timeout. Mixed results alone cannot tell you the cause.

### See the failure in your browser

```sh
python3 testkit.py --demo --json-report demo.json
python3 dashboard.py demo.json -o demo.html
```

Open `demo.html` and select **Failures only**. Attempt 2 failed and attempt 3
passed. The dashboard shows when the first failure occurred, when a later
attempt passed and how many failures occurred in a row. No compiler is needed
for this simulation. Both commands require fresh output filenames.

| Your setup | What you can do |
| --- | --- |
| Mac, Windows or Linux with Python 3.8+ | Repeat a trusted command, read reports and generate offline dashboards. |
| Prepared x86-64 Linux host with AVX2 and Bazel | Run the pinned Rattle stack test, save a report and verify the live integration. |

## Check setup

From a trusted Testkit checkout in Linux or WSL2, point to the **inner** Rattle folder.

```sh
python3 -I -B check_setup.py --workspace "$HOME/rattle-check/rattle/rattle"
```

If you already exported `RATTLE_DIR`, run `python3 -I -B check_setup.py`.
An explicit workspace takes precedence. The check looks for `bazel` on PATH,
`MODULE.bazel`, the stack target's BUILD file and an executable `build/rattle`.
It only inspects local file metadata. It never downloads dependencies, runs
workspace code or starts a build. Exit 0 means the prerequisites were found.
Exit 1 lists setup fixes. Invalid arguments exit 2.

This check cannot establish binary compatibility or test success. For the
separate live suite, set `RATTLE_DIR` to the same trusted workspace and run
`python3 verify_live.py`. Review the [upstream build guide](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/README.md)
if you do not have a built checkout.

## Reproduce a stack bug locally

The [Python example](examples/stack_check.py) runs real processes without Bazel. It exercises Testkit only. Push 1, 2, 3 and expect 3, 2, 1 back. The broken stack removes the oldest value first. The fixed stack removes the newest. A control computes the same expected order a different way.

Run from the repository root with fresh filenames. The first command intentionally exits 1. Check that all three failures say `LIFO violation` with the actual order `[1, 2, 3]` before continuing.

```sh
python3 testkit.py --runs 3 --case-id python-stack --json-report broken.json -- python3 examples/stack_check.py broken
```

```sh
python3 testkit.py --runs 3 --case-id python-stack --json-report control.json -- python3 examples/stack_check.py control
python3 testkit.py --runs 3 --case-id python-stack --json-report fixed.json -- python3 examples/stack_check.py fixed
python3 compare_reports.py broken.json fixed.json
python3 dashboard.py broken.json fixed.json -o stack-example.html
```

Expect three passes each for control and fixed, with the failure rate falling from 3/3 to 0/3. Run `python3 -m unittest test_testkit.TestKit.test_stack_example_rejects_only_the_known_defect` to check the messages and all nine exit codes automatically. The fixture is deterministic and does not measure flakiness or Rattle proof correctness.

## Choose a Bazel target

The [CI adapter](rattle_ci.py) supports the stack and bootstrap memory targets and [project manifests](examples/projects/README.md#how-do-i-use-my-own-tests). It records `pass`, `fail` or `timeout` for each verified attempt. A Bazel test failure and a test timeout can both return 3. The general CLI, including `testkit.py --rattle-target`, records exit codes alone. The adapter captures case history for the pinned stack and explicitly configured Rattle runner targets.

[Try a synthetic failure, timeout and recovery](RATTLE_CI.md#try-a-timeout-report-offline) with Python alone. To collect live outcomes from an existing build, follow the [CI walkthrough](RATTLE_CI.md#use-an-existing-linux-or-wsl2-build).

| Test area | Target | What the result covers |
| --- | --- | --- |
| [Stack](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/tests/runner/stack/BUILD.bazel) | `//tests/runner/stack:stack_test` | Language-level stack tests on a built compiler |
| [Bootstrap memory](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/bootstrap/image/BUILD.bazel) | `//bootstrap/image:memory_test` | Rust memory routines used during bootstrap |
| [Test dependencies](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/tests/runner/checked/BUILD.bazel) | `//tests/runner/checked:checked_test` | Additional runner target to try locally |
| [Headers](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/tests/runner/headers/BUILD.bazel) | `//tests/runner/headers:headers_test` | Additional runner target to try locally |
| [Program variants](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/tests/programs/BUILD.bazel) | `//tests/programs:variants_test` | Upstream checks for expected rejection of deliberate defects |

For example, to try the checked target with a trusted, prepared workspace, set `RATTLE_DIR` to the inner Rattle directory and run from the Testkit root.

```sh
python3 testkit.py --runs 2 --case-id runner-checked --json-report checked.json --rattle-dir "$RATTLE_DIR" --rattle-target //tests/runner/checked:checked_test
```

Use a distinct case ID and filename for each target. The last three entries are examples from the pinned upstream build definitions. Their presence here does not establish live compatibility. For variants, the upstream wrapper should succeed when the [expected rejections](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/tests/programs/README.md) occur. Investigate any nonzero wrapper exit. Testkit does not verify proofs or identify the cause of a failure on its own.

**Contribute a test case.** Start with the [contributor guide](CONTRIBUTING.md). Include the Rattle revision, target, expected result and a small reproducible example. Show what should pass and what should fail. Remove private paths and secrets before sharing evidence.

## Run a real Rattle test

From the Testkit folder, point to a trusted, built Rattle workspace and name a Bazel test target. Replace the example path with the inner directory containing `MODULE.bazel`.

```sh
python3 testkit.py --runs 2 --rattle-dir /path/to/checkout/rattle \
  --rattle-target //tests/runner/stack:stack_test --json-report stack.json
```

Each run uses `bazel test --nocache_test_results`. Bazel can reuse build artifacts, but must execute the test again. Without `--rattle-dir`, Bazel runs in the current directory. The CLI does not silently switch projects based on `RATTLE_DIR`. That variable configures the integration test below.

For real commands, Testkit prints a heading before each launch and the elapsed time after it finishes. For example, `Starting run 1/2` appears before the command's output and `Run 1: PASS (exit 0) in 0.42s` follows it. The duration includes the entire command, including any build work.

### Stop on a failure and save timings

If the next run could overwrite evidence, stop as soon as the command fails.

```sh
python3 testkit.py --runs 10 --fail-fast --include-timings --json-report investigation.json \
  --rattle-dir /path/to/checkout/rattle --rattle-target //tests/runner/stack:stack_test
```

- `--fail-fast` exits 1 after the first failed attempt. If the second attempt fails after one pass, the summary is `MIXED: 1/2 passed`. The report records `requested_runs: 10` and only the two completed attempts. Omit this flag to see whether later runs recover.
- `--include-timings` requires `--json-report` and adds `seconds` to each attempt, including failures. Both options work with custom commands too. Neither applies to the demo.


## Windows and WSL2 paths

Keep two cases apart:

- **Python only:** the demo and the unit tests that do not need Bazel can run on Windows with `py`, for example `py testkit.py --demo`.
- **Live Rattle test:** run everything inside Ubuntu under WSL2, with the Linux `python3` and the Linux `bazel` executable. Do not pass a Linux path such as `/home/you/rattle-check/rattle/rattle` to Windows Python, and do not check Rattle out on a Windows filesystem such as `C:\Users\you\rattle`. Windows cannot check out AnTT's `con.rs` file, so clone under your Linux home directory.

From PowerShell or Windows Terminal, enter Ubuntu and go to the folder that holds both checkouts:

```powershell
wsl -d Ubuntu
```

```bash
cd ~/rattle-check
pwd
test -f rattle/rattle/MODULE.bazel && echo "inner workspace found"
export RATTLE_DIR="$PWD/rattle/rattle"
```

`RATTLE_DIR` must point at the inner `rattle/` folder, the one containing `MODULE.bazel` and `tests/runner/stack/BUILD.bazel`, not at the outer checkout folder. If a path contains spaces, quote it every time you use it:

```bash
cd "$HOME/My Projects/rattle-check"
export RATTLE_DIR="$PWD/rattle/rattle"
python3 testkit.py --runs 2 --rattle-dir "$RATTLE_DIR" --rattle-target //tests/runner/stack:stack_test
```

### Safe diagnostics

Run these inside Ubuntu. They only print information and change nothing:

| Problem | Check | What to do |
| --- | --- | --- |
| Missing compiler | `command -v cc; command -v gcc; cc --version` | If nothing prints, install the build tools with `sudo apt-get update && sudo apt-get install -y build-essential`, then run the check again. |
| Wrong directory | `pwd; ls MODULE.bazel tests/runner/stack/BUILD.bazel` | If `ls` cannot find those files, you are not in the inner workspace. Go to the folder with both checkouts and set `RATTLE_DIR="$PWD/rattle/rattle"` as above. |
| Missing executable | `command -v python3; command -v bazel; python3 --version; bazel --version` | If `python3` is missing, install it with `sudo apt-get install -y python3`. If `bazel` is missing, follow the Bazelisk install in "Reproduce the source build and suite" above, then open a new Ubuntu shell and check again. |

If `command -v bazel` prints a path under `/mnt/c/`, you are picking up a Windows executable. Install the Linux Bazel inside Ubuntu so the live test uses that one instead.

### Share a failure report

Add `--json-report FILE` before the command separator to any run. Pick a new file in an existing directory. Relative paths use the folder where you started Testkit. A completed run saves its summary even if a test failed. For example, a command that failed on the second attempt could produce:

```json
{
  "demo": false,
  "result": "MIXED",
  "passed": 2,
  "failed": 1,
  "runs": [
    {"run": 1, "exit_code": 0},
    {"run": 2, "exit_code": 7},
    {"run": 3, "exit_code": 0}
  ]
}
```

The report omits commands, paths, environment variables and program output. Terminal logs may still contain sensitive information. Review them before sharing. A report error returns status 2. A command that cannot start produces no report. Demo reports carry `"demo": true`.

Reports from `rattle_ci.py` also include a Bazel `target` and an `outcome` on each new attempt. `failed` still counts all nonzero exits. The dashboard and comparison show separate test failure and timeout counts when available. Older reports without outcomes retain their original rates. No exit code by itself identifies a timeout.

### Compare two reports

To compare the [upstream stack test](https://github.com/anthropics/rattle/blob/main/rattle/README.md) across Rattle revisions, run this command on the first checkout. Repeat on the second checkout with `after.json`, keeping the label, target, machine and run count the same.

```sh
python3 testkit.py --runs 5 --case-id stack-linux --json-report before.json \
  --rattle-dir /path/to/checkout/rattle --rattle-target //tests/runner/stack:stack_test
```

Use a non-sensitive label. Testkit stores it in JSON as `case_id` and leaves it out of the HTML. Start with an ASCII letter or digit and use up to 64 ASCII letters, digits, dots, underscores or hyphens. The option requires a real command and a JSON report.

Both comparison and dashboard history require identical, case-sensitive IDs or all reports unlabeled. Mixing labels or omitting one returns status 2. Older unlabeled reports still work together. If any report includes a Bazel `target`, every report must include the same target, even if the case IDs match. Labels are supplied by you and cannot verify the underlying commands or environment.

Compare the observed failure rates.

```sh
python3 compare_reports.py before.json after.json
```

One failure in ten attempts is a higher rate than one in twenty. The command exits 1 for a higher rate in the second report, 0 for equal or lower and 2 for unreadable, invalid or demo reports. A higher observed rate is a reason to investigate. Small samples and stopping early can distort the comparison. Use the same test and conditions, preferably without `--fail-fast`. The comparison warns when a sample stopped before the requested count.

### Checking a new Rattle revision

1. Record the upstream commit separately. Check the [build guide](https://github.com/anthropics/rattle/blob/main/rattle/README.md) for changed prerequisites and target names. Confirm the workspace contains `MODULE.bazel`.
2. Run `bazel query //tests/runner/stack:stack_test` in that workspace. A missing target means the integration needs review. Do not count it as a flaky test.
3. Set `RATTLE_DIR` to the prepared workspace and run `python3 verify_live.py` from Testkit. Require the live test to pass without skips. Inspect the [runner](https://github.com/anthropics/rattle/blob/main/rattle/tests/runner/README.md) output to confirm the expected cases ran. A successful command alone does not establish proof correctness.
4. Compare results only if the test still measures the same behavior. Use a new ID and baseline if the scope changed. Keep [deliberately broken variants](https://github.com/anthropics/rattle/blob/main/rattle/tests/programs/README.md) separate from ordinary tests. Check the expected diagnostic before treating a rejection as success.

### Run the equivalent command manually

Once you have [Rattle’s Bazel setup](https://github.com/anthropics/rattle/blob/main/rattle/README.md), open the upstream checkout’s `rattle/` directory and replace the script path below with your local path.

```sh
python3 /path/to/rattle-testkit/testkit.py --runs 5 -- bazel test --nocache_test_results //tests/runner/stack:stack_test
```

The flag disables Bazel’s test result cache so each run executes the test. Use only trusted commands that are safe to repeat. The toolkit reuses the current directory and environment between runs.

| Summary | What it means |
| --- | --- |
| ALL PASS | Every run succeeded in this sample. |
| MIXED | Some runs passed and others failed. |
| ALL FAIL | Every run failed. Check the command and setup as well as the test. |

Real commands return status 0 for all passes, 1 for any failures, and 2 for invalid arguments or a command that could not start. The simulated demo exits successfully.

## View Rattle results offline

Run the stack test on a prepared x86-64 Linux host, then open the report on
Linux, Windows or macOS. From the Testkit folder on Linux:

```sh
python3 testkit.py --runs 5 --rattle-dir /path/to/checkout/rattle \
  --rattle-target //tests/runner/stack:stack_test \
  --include-timings --json-report stack-timed.json
python3 dashboard.py stack-timed.json -o stack.html
```

Open `stack.html` in your browser. On a Mac, you can copy just the JSON into
your Testkit checkout, run the second command in Terminal and use `open stack.html`.
On Windows, use `py` instead of `python3`. The viewer is one self-contained HTML
file with no scripts, external assets or uploads. Choose a new output filename each time.

- Select **Failures only** on a mixed report to find the failed attempts and exit codes.
  With verified timeouts the filter reads **Failures and timeouts** and keeps both kinds of nonzero attempts visible.
  With exit codes alone, check the Bazel log to see whether a test actually ran.
- The first attempt may include a cold build. The median and maximum use all
  measured attempts, including the first and any failures. Ties show the first
  slowest attempt. Missing times are unavailable. No time is inferred from the exit code.
- To compare a series, use `python3 dashboard.py before.json after.json -o history.html`.
  Pass reports oldest first for the same target. The viewer uses completed counts
  and marks early stops. Plain Testkit reports omit target names. The CI adapter records them. Verify the order and conditions yourself.
- [Simulated reports](#see-the-failure-in-your-browser) are labelled and cannot be combined with command reports.

### Reproduce an intermittent failure

Run `python3 -m unittest -v test_dashboard.Dashboard.test_intermittent_command`.
This controlled check launches a Python process five times in a temporary
directory. Attempts 2, 3 and 5 deliberately exit with code 7. The test checks
that Testkit returns status 1 and that the dashboard shows a 60% failure rate,
the next pass on attempt 4 and a longest failure streak of two. This verifies
the reporting pipeline without claiming a defect in Rattle.

## Help expand test coverage

[Choose a first contribution](CONTRIBUTING.md#start-here) or [submit a recipe idea](https://github.com/karthik1219/rattle-testkit/issues/new?template=testing-recipe.yml). Try an offline exercise on a new platform, add a missing diagnostic case, or use the [recipe template](docs/community/RECIPE.md) to teach a control, defect and repair. Label synthetic and live evidence separately. Keep paths, private logs and binaries out of reports.

## Test the toolkit

From the Testkit repository root, run `python3 -m unittest -v`. The local checks include a real subprocess that fails only on its second run and an offline dashboard check with a simulated Bazel process. Argument and workspace checks alone do not demonstrate live compatibility.

The live check runs the upstream stack test twice with cached test results disabled. It is skipped unless you set `RATTLE_DIR`. On a prepared Linux machine, follow the [upstream build instructions](https://github.com/anthropics/rattle/blob/main/rattle/README.md) first. Point the variable at the inner `rattle/` folder containing `tests/runner/stack/BUILD.bazel`.

```sh
RATTLE_DIR=/path/to/checkout/rattle python3 -m unittest -v test_testkit.TestKit.test_live_rattle_stack
```

With the variable set, a missing target, missing Bazel, or a failed run fails the check. A skipped check leaves Rattle compatibility unverified.

For release verification, run the whole suite with the strict check below. It exits 2 for missing or invalid workspace configuration and 1 if the live test is absent or any test skips, fails or errors.

```sh
RATTLE_DIR=/path/to/checkout/rattle python3 verify_live.py
```

### Verified on Ubuntu under WSL2

The [December 26 verification of PR #40](https://github.com/karthik1219/rattle-testkit/pull/40#issuecomment-8111149436) passed 46 tests with zero skips. All five live stack runs passed using the existing compiler with test-result caching disabled. These results apply to the revisions in that report. Formal proofs were not rechecked.

The strict release check passed **25 tests with zero skips** on 2026-12-25. Two additional uncached runs produced a standard report and another two produced a timed report. Both reports recorded zero failures.

#### Original eight-test baseline

On 2026-12-25 all **8 tests passed with 0 failures and 0 skips** in
3,513.926 seconds. The live check ran the real stack target twice with
test-result caching disabled. The final Bazel log recorded 4 passing
stack tests. The compiler bootstrap reported identical Stage 4 and 5
binaries. This result covers the two revisions pinned below.

<details>
<summary>View the test output from 2026-12-25 · 8 passed, 0 skipped</summary>

**Testkit suite** · [Testkit source](https://github.com/karthik1219/rattle-testkit/tree/84f7fbf8e31186921682b1bebc4f3621af04a116) · [Rattle source](https://github.com/anthropics/rattle/tree/3237c1496bb7566637d2bacf51c67d8c984d4e56)

```text
test_demo (test_testkit.TestKit.test_demo) ... ok
test_failure_preserves_exit_code_in_report (test_testkit.TestKit.test_failure_preserves_exit_code_in_report) ... ok
test_forward_bazel_arguments_unchanged (test_testkit.TestKit.test_forward_bazel_arguments_unchanged) ... ok
test_invalid_arguments (test_testkit.TestKit.test_invalid_arguments) ... ok
test_live_rattle_stack (test_testkit.TestKit.test_live_rattle_stack) ... ok
test_missing_executable (test_testkit.TestKit.test_missing_executable) ... ok
test_recovers_after_failure_but_returns_nonzero (test_testkit.TestKit.test_recovers_after_failure_but_returns_nonzero) ... ok
test_success (test_testkit.TestKit.test_success) ... ok

----------------------------------------------------------------------
Ran 8 tests in 3513.926s

OK
```

**Rattle stack test** · Bazel output from the second of two uncached runs.
These four checks ran inside the live integration test.

```text
Executing tests from //tests/runner/stack:stack_test
-----------------------------------------------------------------------------
ok      stack::joins_threads
ok      stack::tests::starts_empty
ok      stack::tests::reads_private_fields
ok      stack::tests::nested::calls_both_impls_through_dyn
4 passed, 0 failed
```

</details>

The initial Windows run failed to launch Bazel. The first Linux build
stalled while compiling AnTT with the default release settings. The
successful retry used the Cargo and Bazel settings below, Python 3.14.4,
GCC 15.2 and Bazel 9.3.1. No test changes were needed.

### Reproduce the source build and suite

Use x86-64 Ubuntu with AVX2 and a fresh Linux account. On Windows,
run the commands inside WSL2 under the Linux home directory because
Windows cannot check out AnTT's `con.rs` file. This laptop had 2.8 GiB
of RAM available to WSL and used an extra 30 GiB of temporary swap.
Allow space for both swap and build artifacts. The live check has a
one-hour timeout, so slower systems may time out.

```bash
set -eo pipefail
sudo apt-get update
sudo apt-get install -y build-essential git python3 curl ca-certificates unzip
curl -fsSL https://sh.rustup.rs | sh -s -- -y --profile minimal --default-toolchain none
source "$HOME/.cargo/env"
curl -fL https://github.com/bazelbuild/bazelisk/releases/latest/download/bazelisk-linux-amd64 -o /tmp/bazelisk
sudo install /tmp/bazelisk /usr/local/bin/bazel
mkdir -p ~/rattle-check
cd ~/rattle-check
git clone https://github.com/karthik1219/rattle-testkit.git
git clone https://github.com/anthropics/rattle.git
git -C rattle-testkit checkout 84f7fbf8e31186921682b1bebc4f3621af04a116
git -C rattle checkout 3237c1496bb7566637d2bacf51c67d8c984d4e56
export RATTLE_DIR="$PWD/rattle/rattle"
export JOBS=1 CARGO_BUILD_JOBS=1 RAYON_NUM_THREADS=1
cd "$RATTLE_DIR"
(cd ../antt && rustup target add x86_64-unknown-linux-musl)

# These settings persist for this Linux account.
test ! -e ~/.cargo/config.toml && test ! -e ~/.bazelrc || exit 1
cat > ~/.cargo/config.toml <<'EOF'
[build]
jobs = 1
[profile.release]
lto = false
codegen-units = 128
opt-level = 1
EOF
cat > ~/.bazelrc <<'EOF'
startup --host_jvm_args=-Xmx768m
build --jobs=1
build --local_resources=cpu=1
EOF
swapfile=$(sudo mktemp /var/tmp/rattle.XXXXXXXX)
sudo fallocate -l 30G "$swapfile"
sudo mkswap "$swapfile"
sudo swapon "$swapfile"
trap 'sudo swapoff "$swapfile" && sudo rm -- "$swapfile"' EXIT
taskset -c 0 ./bootstrap.sh 2>&1 | tee ../../bootstrap.log
cd ../../rattle-testkit
taskset -c 0 python3 -m unittest -v 2>&1 | tee ../tests.log
(cd "$RATTLE_DIR" && bazel shutdown)
sudo swapoff "$swapfile" && sudo rm -- "$swapfile"
trap - EXIT
```

The pinned Testkit checkout reproduces the original eight-test baseline. To run the expanded suite instead, omit the Testkit checkout line and keep the Rattle revision pinned. Confirm every test including `test_live_rattle_stack` ends in `ok` with no skips.
The final stack log is under
`$RATTLE_DIR/bazel-testlogs/tests/runner/stack/stack_test/test.log`.

## Bound a hung command

Pass `--timeout SECONDS` before `--` or `--rattle-target`. Use positive finite seconds. The default remains unlimited for the general runner. This deliberate Python example exits 1 and writes a new report.

```bash
python3 testkit.py --timeout 1 --seed 1 --runs 3 --json-report deadlines.json -- \
  python3 -c 'import os,time;time.sleep(5 if os.environ["TESTKIT_SEED"]=="2" else 0)'
python3 dashboard.py deadlines.json -o deadlines.html
python3 junit.py deadlines.json -o deadlines.xml
```

Each attempt and replay gets a separate deadline. When the wait expires, Python kills and waits for the direct child. Launch and cleanup can take extra time. Descendants and shared services may continue. The runner never calls `bazel shutdown`. Use a trusted command that manages its workers. If lingering work could interfere with the next attempt, use `--fail-fast` and inspect local state before continuing.

The report records `timeout_seconds`. An expired attempt has `process_timeout: true` and a null `exit_code`. It counts as unsuccessful, is shown separately in HTML and becomes a JUnit error. A command returning 3 or 124 still has an ordinary exit. Compare only matching deadlines. See [verified CI deadlines](RATTLE_CI.md#bazel-client-deadlines) for the adapter policy.

## Keep only unsuccessful output

Use `testkit.py --failure-logs DIR` with a trusted command or `--rattle-target`. Choose a **new local directory outside Git and CI artifact folders**. The default still streams child output to the console. Capture mode combines stdout and stderr as bytes, suppresses their console output and discards successful output. A new directory is created even if every attempt passes.

```bash
lab="$(mktemp -d)"
python3 testkit.py --failure-logs "$lab/private" --seed 11 --replay-failure \
  --json-report "$lab/sample.json" -- python3 -c \
  'import os,sys;print("Checking quantity");sys.exit(1 if os.environ["TESTKIT_SEED"]=="12" else 0)'
```

Expect exit 1. Inspect `attempt-000002.log` and `replay-000002.log` locally. Match file numbers to the original attempt and seed. Check the console summary for truncated or omitted logs. For a process timeout the file may be empty if the child never flushed its output. An inherited output handle that stays open after the child exits can prevent capture from completing and cause exit 2.

- `--log-bytes` keeps the first 65,536 bytes per file by default, up to 1 MiB. `--log-total-bytes` defaults to 8 MiB, up to 64 MiB. At most 1,000 files are saved. These budgets cover file contents. Later failures still affect the verdict when storage runs out.
- Files are created exclusively. Keep the directory under your control. A conflicting destination or capture error stops the run with exit 2. Use a fresh path for the next run.
- Logs may contain secrets and machine paths. Never publish them automatically. Only share reviewed, redacted excerpts. The JSON report includes neither log contents nor log paths. The verified CI action keeps raw capture disabled.
