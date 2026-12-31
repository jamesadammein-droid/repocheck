# repocheck

[![CI](https://github.com/jamesadammein-droid/repocheck/actions/workflows/ci.yml/badge.svg)](https://github.com/jamesadammein-droid/repocheck/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](pyproject.toml)

A tiny, zero-dependency command line tool that scores a repository on the
things that make it easy to use, trust, and contribute to.

Point it at any project folder and it checks nine signals — README, license,
tests, CI, `.gitignore`, git history, contributor docs, changelog, and a
package manifest — then prints a 0–100 score with concrete next steps.

## Why

Small projects often lose contributors over boring gaps: no license, no
README, no tests, no CI. `repocheck` turns those gaps into a short checklist
you can fix in an afternoon, and its `--min-score` flag lets you keep a
repository above a quality bar in CI.

## Quick start

Requires Python 3.10 or newer. There are no runtime dependencies.

```bash
git clone https://github.com/jamesadammein-droid/repocheck.git
cd repocheck

# Run straight from the checkout
python -m repocheck .

# Or install the `repocheck` command
pip install -e .
repocheck ~/projects/my-app
```

## Usage

```text
repocheck [PATH] [--json] [--min-score N] [--version]
```

| Option | Description |
| --- | --- |
| `PATH` | Repository directory to check. Defaults to the current directory. |
| `--json` | Print the full report as JSON instead of text. |
| `--min-score N` | Exit with status `1` when the score is below `N` (0–100). |
| `--version` | Print the version and exit. |

Exit codes: `0` success, `1` score below `--min-score`, `2` invalid path or arguments.

### Example output

```text
repocheck - /home/dev/projects/repocheck
Score: 100/100 (A)

  [PASS]  20 pts  README present       README.md (2574 chars)
  [PASS]  15 pts  License file         LICENSE (1085 chars)
  [PASS]  15 pts  Automated tests      3 test file(s)
  [PASS]  15 pts  CI workflow          1 workflow file(s)
  [PASS]  10 pts  .gitignore           14 rule(s)
  [PASS]  10 pts  Git history          4 commits
  [PASS]   5 pts  Contributor docs     CONTRIBUTING.md
  [PASS]   5 pts  Changelog            CHANGELOG.md
  [PASS]   5 pts  Package manifest     pyproject.toml

All checks passed. Nice repository!
```

### Keep a repo above a quality bar

Use `--min-score` and `--json` in CI or a pre-commit hook:

```bash
python -m repocheck . --min-score 80 --json
```

## What it checks

| Check | Weight | Passes when |
| --- | --- | --- |
| README present | 20 | A README file exists with at least 200 characters. |
| License file | 15 | A `LICENSE`, `LICENCE`, or `COPYING` file exists. |
| Automated tests | 15 | At least one test file is found (Python, JS/TS, Go, Java, Ruby). |
| CI workflow | 15 | `.github/workflows/` contains a non-empty YAML file. |
| `.gitignore` | 10 | `.gitignore` exists and has at least one rule. |
| Git history | 10 | The folder is a git repository with at least 3 commits. |
| Contributor docs | 5 | `CONTRIBUTING*` or a non-empty `docs/` directory exists. |
| Changelog | 5 | A `CHANGELOG*` or `HISTORY.md` file exists. |
| Package manifest | 5 | A manifest such as `pyproject.toml`, `package.json`, `Cargo.toml`, or `go.mod` exists. |

Grades: **A** 90+, **B** 80+, **C** 70+, **D** 60+, **F** below 60.

## Development

```bash
# Run the test suite
python -m unittest discover -s tests -t . -v

# Check repocheck with itself
python -m repocheck . --min-score 100
```

## Roadmap

- [ ] Configuration file (`.repocheck.toml`) to adjust weights and disable checks
- [ ] Ignore specific directories or checks from the command line
- [ ] Markdown report output for pull request comments
- [ ] Shell completion for common shells
- [ ] More test-runner conventions (Rust, PHP, C#)

## Contributing

Contributions are welcome — see [CONTRIBUTING.md](CONTRIBUTING.md) for how to
run the tests and add a new check.

## License

[MIT](LICENSE)
