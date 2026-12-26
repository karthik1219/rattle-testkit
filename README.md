# Rattle Testkit

**Does the same test sometimes pass and sometimes fail?** Rattle Testkit helps QA engineers and developers spot inconsistent results by running the same test command several times and showing each outcome.

Designed for projects using [Rattle](https://github.com/anthropics/rattle), a programming language that lets developers prove properties of their code. This independent Python tool works with any command that returns zero on success. It checks repeatability and does not verify proofs.

## Try it in 30 seconds

With Python 3.8+ installed, run these commands in a terminal. No Rattle installation or extra packages are needed for the demo.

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

### Compare two reports

Run the same test before and after a change with different report filenames, then compare the observed failure rates.

```sh
python3 compare_reports.py before.json after.json
```

One failure in ten attempts is a higher rate than one in twenty. The command exits 1 for a higher rate in the second report, 0 for equal or lower and 2 for unreadable, invalid or demo reports. A higher observed rate is a reason to investigate. Small samples and stopping early can distort the comparison. Use the same test and conditions, preferably without `--fail-fast`. Reports omit command identity, so the tool cannot check that for you.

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

## Test the toolkit

From the Testkit repository root, run `python3 -m unittest -v`. Twenty-four checks run without Bazel, including a real subprocess that fails only on its second run. Argument and workspace checks alone do not demonstrate live compatibility.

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
