#!/usr/bin/env bash
set -euo pipefail
. .venv/bin/activate
python scripts/audit_and_upgrade.py --requirements requirements.txt --output requirements-updated.txt --report report.md --audit-logs audit_logs.txt
# Optionally install the updated requirements to validate them in the venv
pip install -r requirements-updated.txt || true
python scripts/validate_versions.py --requirements requirements-updated.txt --report validation_report.txt
python scripts/generate_diff.py --before requirements.txt --after requirements-updated.txt --out version-diff.txt

cat report.md
echo "\nAudit logs:\n"
cat audit_logs.txt

echo "\nValidation report:\n"
cat validation_report.txt

echo "\nVersion diff:\n"
cat version-diff.txt
