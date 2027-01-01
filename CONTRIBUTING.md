# Contributing to Rattle Testkit

You can work on the Python CLI with Python 3.8+ and the standard library.
No Rattle installation is needed for local checks.

## Start here

Choose a small change and include an example of how you checked it. No assigned issue is required. If you want feedback before coding, [discuss an idea](https://github.com/karthik1219/rattle-testkit/discussions/categories/ideas) or [ask a question](https://github.com/karthik1219/rattle-testkit/discussions/categories/q-a).

Read the [public roadmap](ROADMAP.md) to see how the work fits together. Check the [open good first issues](https://github.com/karthik1219/rattle-testkit/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22) for current availability. These examples show what a small contribution looks like. If one has closed, use the linked work as a reference.

| Your interest | Example task | What to show |
| --- | --- | --- |
| Python | [Unknown CPU in a compiler snapshot](https://github.com/karthik1219/rattle-testkit/issues/78) | A focused test for missing evidence |
| Manual QA | [Keyboard access to the failure filter](https://github.com/karthik1219/rattle-testkit/issues/79) | Browser, steps and visible rows |
| Concurrency | [A waiting worker fails](https://github.com/karthik1219/rattle-testkit/issues/80) | A deterministic watchdog state transition |
| Documentation | [Recover from an occupied output folder](https://github.com/karthik1219/rattle-testkit/issues/81) | A verified troubleshooting entry and updated offline guide |
| Property testing | [Reduce two simultaneous violations](https://github.com/karthik1219/rattle-testkit/issues/82) | An example that keeps both failures during replay |

1. Read the issue and related PRs. Leave a short comment describing your plan to avoid duplicating work. You can also [propose a recipe](https://github.com/karthik1219/rattle-testkit/issues/new?template=testing-recipe.yml).
2. [Fork the repository](https://github.com/karthik1219/rattle-testkit/fork), clone your fork and create a branch. Replace `YOUR-USERNAME` below with your GitHub username.

   ```sh
   git clone https://github.com/YOUR-USERNAME/rattle-testkit.git
   cd rattle-testkit
   git switch -c my-first-test
   ```
3. From the repository root, try the demo and run the suite.

```sh
python3 testkit.py --demo
python3 -m unittest -v
```

On Windows, use `py` instead of `python3`. The demo intentionally shows
a mixed result. The [contributor workflow](.github/workflows/contributors.yml) runs on pull requests
and pushes to main using hosted Ubuntu (Python 3.8), Windows, Apple silicon
and Intel Macs (Python 3.15). No personal devices or credentials are required.
Run `python3 check_contributors.py` to reproduce the Python checks with that interpreter.
It clears `RATTLE_DIR` for this process and requires the live stack test to be
the only skip. Report that skip in your pull request.

On macOS, install Python 3 from [python.org](https://www.python.org/downloads/macos/)
if needed. Open Terminal in the repository and run `python3 --version`,
`python3 testkit.py --demo` and `python3 check_contributors.py`.
The [pinned Rattle compiler](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/README.md)
requires x86-64 Linux with AVX2. Use a prepared Linux host for the live run.
You can copy the resulting JSON report to a Mac for offline analysis.

The Linux job also exercises the dashboard in Chrome. With Chrome and a matching
`chromedriver` on PATH, create the demo HTML as shown in the
[dashboard walkthrough](README.md#see-the-failure-in-your-browser), then run
`python3 .github/checks/browser.py demo.html`. These browser tools are optional locally.

For live testing, follow the [Linux setup](README.md#reproduce-the-source-build-and-suite).
Set `RATTLE_DIR` to the inner Rattle directory and run `python3 verify_live.py`.
Only claim live verification when the integration check passes with zero skips.

## First pull request

For a small change, edit one test or clarify one confusing step. If you prefer hands-on QA, [practice writing a recipe](#practice-writing-a-recipe) first. Pick an example that adds something new before submitting it.

1. Run the focused check from your issue and `python3 check_contributors.py`. Include the number of passes and the expected live skip.
2. Run `git status --short`. Stage just your intended files with `git add` and their filenames. Check `git diff --cached` and `git diff --cached --check`. Leave local reports, scratch drafts and generated binaries out.
3. Commit with a short description of the behavior you checked. Push your branch to your fork with `git push -u origin my-first-test`.
4. Open a pull request to `karthik1219/rattle-testkit` on `main`. Fill in the [PR template](.github/PULL_REQUEST_TEMPLATE.md) and link the issue. For a documentation change, show which instructions you followed.
5. Review the checks on your PR. To address feedback, make another commit on the same branch and push it. Ask in [Q&A](https://github.com/karthik1219/rattle-testkit/discussions/categories/q-a) if you need help interpreting a result.

## Practice writing a recipe

Use Python 3.8+ from the Testkit root. Try a recorded example first. No compiler, account or network connection is needed after cloning.

```sh
python3 dashboard.py examples/stack-history/baseline.json examples/stack-history/regression.json examples/stack-history/recovery.json -o history.html
python3 recipe.py new practice.md --evidence recorded
python3 recipe.py check practice.md
```

Open `history.html` and find the case that failed twice in the middle. Compare these checks before editing the draft. For the last row, use a filename that does not exist.

| Command | Exit code | What to do next |
| --- | --- | --- |
| `python3 recipe.py check practice.md` | 1 | The new draft still contains prompts. Replace the example title with a testing question and fill in the sections. |
| `python3 recipe.py check examples/stack-history/recipe.md` | 0 | The outline is complete. Compare the [worked solution](examples/stack-history/recipe.md) with the recorded results. |
| `python3 recipe.py check missing-draft.md` | 2 | The checker could not open the file. Check the spelling and working directory, then retry with the path to your draft. |

In `practice.md`, explain one control that stayed healthy, which case changed, how it recovered and what this recording cannot establish. Keep the evidence line and five headings. Run the first check again and expect 0.

The checker accepts readable UTF-8 files up to 64 KiB. Invalid encoding, oversized drafts and an occupied output filename for `new` also return 2. It checks headings, evidence labels and remaining prompts. It never runs your commands or verifies the claims. Read every line for privacy and accuracy.

For a new example choose `--evidence recorded`, `synthetic`, `"upstream fixture"`, `source-reviewed` or `live`. Keep the evidence label honest. Bring an original, reviewed example to [Show and tell](https://github.com/karthik1219/rattle-testkit/discussions/categories/show-and-tell) or follow the [recipe contribution instructions](#contribute-a-testing-recipe).

## Before opening a pull request

- Add a test in the relevant `test_*.py` file for any behavior change and update the README examples if output changes.
- Preserve the exit codes and use only trusted commands that are safe to repeat.
- Link any related issue, explain the change and include the test command and outcome.
  Remove personal paths and secrets from logs.

For bugs, include a minimal reproducer, expected and actual output,
your operating system and Python version. Include the Rattle revision
for integration problems.

## Contribute a testing recipe

Start with the [cookbook](docs/community/COOKBOOK.md) and [recipe template](docs/community/RECIPE.md). For a proposal, choose **Testing recipe** on the [issue form](https://github.com/karthik1219/rattle-testkit/issues/new/choose). Include a control, a deliberate defect and a repair. Share only public names and sanitized observations.

### Maintain the offline guide

The Markdown pages under `docs/community/` are the source. Edit `guide.template.html` for layout and interaction. The keyword and area tables must agree with `catalog.json`. To update the Rattle snapshot, review the lexer, AnTT specification, dialect exceptions, runner fixtures, source links and build file counts together.

Run these checks from the Testkit root. The optional last command reads the pinned commit in an existing trusted outer Rattle clone. It never builds the compiler.

```sh
python3 docs/community/check_reference.py --testkit .
python3 -m unittest -v test_community_reference
python3 docs/community/check_reference.py --testkit . --rattle /path/to/outer-clone
```

To regenerate `index.html`, use a separate documentation environment with `markdown-it-py==3.0.0`. Only the page author needs this package. Review HTML changes before publishing, as the renderer permits inline HTML from the source documents.

```sh
python3 -m venv /path/to/docs-venv
/path/to/docs-venv/bin/python -m pip install markdown-it-py==3.0.0
/path/to/docs-venv/bin/python docs/community/build_guide.py
python3 check_contributors.py
```

Open `docs/community/index.html` locally. Check the exercise, navigation and filters at both wide and narrow widths. Commit the generated page with the source changes.
