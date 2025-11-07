# Dependency Audit & Upgrade Demo

This workspace includes scripts and test data to detect outdated dependencies, suggest safe upgrades, and produce before/after diffs and logs.

Files of interest:

- `requirements.txt` - sample requirements with intentionally outdated packages.
- `setup.sh` & `setup.ps1` - set up a Python venv and install tools like `pip-audit`.
- `scripts/audit_and_upgrade.py` - Python script that queries PyPI, suggests safe upgrades, and optionally applies them.
- `run_tests.sh` & `run_tests.ps1` - run the full audit, apply suggested upgrades, re-install, run pip-audit, and capture reports/logs.
- `Makefile` - convenience targets to run setup and audit.
- `reports/`, `logs/` - created during runs; contain diffs and pip-audit outputs.

Requirements & recommendations:

- Recommended Python version: 3.10 — some packages do not ship wheels for newer Python versions (e.g., Python 3.13), which can cause build failures on install.
- A working C compiler and build tools may be required to install packages that are only distributed as source.

Usage:

- On Linux/macOS:
  - `bash setup.sh`
  - `bash run_tests.sh`

- On Windows PowerShell:
  - `./setup.ps1`
  - `./run_tests.ps1`

Outputs:

- `reports/diff_before_after.json` - suggested upgrades and diff.
- `reports/diff_before_after.md` - human-readable diff report.
- `logs/pip_audit_before.json` and `logs/pip_audit_after.json` - pip-audit outputs.
- `reports/installed_after_freeze.txt` - frozen installed package versions after applying upgrades (if install succeeded).
- `reports/dep_version_diff.txt` - validation of installed versions vs. original requirements.

Notes & follow-up:

- The audit script prefers non-major upgrades and marks suggested major upgrades explicitly.
- The script also detects whether a release has wheels on PyPI; suggested upgrades lacking wheels are flagged as `no-wheel` and will be skipped when applying unless `--force` is used.
- If alias or packaging mismatches exist (e.g. name differs on PyPI), manual review is recommended.

See `scripts/audit_and_upgrade.py` and `scripts/generate_diff_report.py` for more details on the logic and report generation.