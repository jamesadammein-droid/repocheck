# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.0] - 2027-01-01

### Added

- `repocheck` command line tool with nine repository checks totalling 100 points.
- `--json` output for scripts and CI pipelines.
- `--min-score` flag to fail CI when a repository drops below a quality bar.
- Test suite covering checks, scoring, and the CLI.
- GitHub Actions workflow running tests on Python 3.10, 3.12, and 3.14.
