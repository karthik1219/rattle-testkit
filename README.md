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

From the Testkit repository root, run `python3 -m unittest -v`. Seven checks exercise the command line, including a real subprocess that fails only on its second run. The Bazel argument check uses Python to inspect the arguments. It does not launch Bazel.

The eighth check runs the upstream stack test twice with cached test results disabled. It is skipped unless you set `RATTLE_DIR`. On a prepared Linux machine, follow the [upstream build instructions](https://github.com/anthropics/rattle/blob/main/rattle/README.md) first. Point the variable at the inner `rattle/` folder containing `tests/runner/stack/BUILD.bazel`.

```sh
RATTLE_DIR=/path/to/checkout/rattle python3 -m unittest -v test_testkit.TestKit.test_live_rattle_stack
```

With the variable set, a missing target, missing Bazel, or a failed run fails the check. A skipped check leaves Rattle compatibility unverified.

### Verified on Ubuntu under WSL2

On 2026-12-25 all **8 tests passed with 0 failures and 0 skips** in
3,513.926 seconds. The live check ran the real stack target twice with
test-result caching disabled. The final Bazel log recorded 4 passing
stack tests. The compiler bootstrap reported identical Stage 4 and 5
binaries. This result covers the two revisions pinned below.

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

Check that all eight lines end in `ok`, including `test_live_rattle_stack`.
The final stack log is under
`$RATTLE_DIR/bazel-testlogs/tests/runner/stack/stack_test/test.log`.
