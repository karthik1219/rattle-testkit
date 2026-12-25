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
