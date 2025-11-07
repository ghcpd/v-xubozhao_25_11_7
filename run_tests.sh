#!/usr/bin/env bash
set -euo pipefail

# Ensure venv and tools
./setup.sh

# Save before snapshot
mkdir -p reports logs
cp requirements.txt reports/before_requirements.txt

# Run pip-audit
.venv/bin/pip-audit --format=json > logs/pip_audit_before.json || true

# Run the audit script in dry-run to generate suggestions
python scripts/audit_and_upgrade.py --requirements requirements.txt --output reports/suggested_requirements.txt --report reports/diff_before_after.json --log logs/audit_dryrun.log

# Apply changes
python scripts/audit_and_upgrade.py --requirements requirements.txt --output requirements.txt --apply --report reports/diff_before_after.json --log logs/audit_apply.log

# Re-install with updated requirements
.venv/bin/pip install -r requirements.txt 2>&1 | tee logs/pip_install.log || true

# Run pip-audit again after apply
.venv/bin/pip-audit --format=json > logs/pip_audit_after.json || true

# Freeze installed packages to capture actual installed versions
.venv/bin/pip freeze > reports/installed_after_freeze.txt

# Run validator
python tests/validate_versions.py reports/before_requirements.txt reports/installed_after_freeze.txt reports/dep_version_diff.txt

echo "Audit and upgrade test run complete. Reports in /reports and logs in /logs."