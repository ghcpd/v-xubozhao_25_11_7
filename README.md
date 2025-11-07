# Dependency Audit & Upgrade Workspace

This workspace contains scripts to audit outdated or insecure dependencies, propose safe upgrades (same major), and generate a before/after diff report.

Quick start (Linux/macOS):

1. ./setup.sh
2. source .venv/bin/activate
3. ./run_tests.sh

Quick start (Windows PowerShell):

1. \\.\setup.ps1
2. .\.venv\Scripts\Activate.ps1
3. .\run_tests.ps1

Outputs:
- `requirements-updated.txt`: Updated pinned versions (safe upgrades)
- `report.md`: Human-readable report with changes and pip-audit/safety logs
- `audit_logs.txt` & `validation_report.txt`: Additional logs
- `version-diff.txt`: A simple tab-separated before/after diff

See `sample_outputs/` for example output files generated from the included sample `requirements.txt`.
