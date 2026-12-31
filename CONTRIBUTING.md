# Contributing to repocheck

Thanks for taking a look! Issues and pull requests are welcome.

## Getting set up

1. Fork and clone the repository.
2. Make sure you have Python 3.10 or newer. No dependencies need to be installed.
3. Run the tests from the repository root:

   ```bash
   python -m unittest discover -s tests -t . -v
   ```

4. Check the project with itself:

   ```bash
   python -m repocheck . --min-score 100
   ```

## Adding a new check

1. Write a `check_<name>(root: Path) -> CheckResult` function in
   `repocheck/checks.py`. It should never raise for missing files; return a
   failed `CheckResult` with a short `detail` instead.
2. Add the function to `ALL_CHECKS` in `repocheck/checks.py`.
3. Adjust weights so the total stays at 100, and update the table in
   `README.md`.
4. Add tests in `tests/test_checks.py` covering both the passing and failing
   cases.
5. Add an entry to `CHANGELOG.md`.

## Pull request checklist

- [ ] Tests pass locally.
- [ ] `python -m repocheck . --min-score 100` still passes.
- [ ] Behaviour changes are documented in `README.md` and `CHANGELOG.md`.

## Code style

- Keep the standard library only.
- Use type hints on public functions.
- Prefer small, focused functions and descriptive names.
- Write commit messages in the imperative mood, for example
  `Add manifest check for Rust projects`.
