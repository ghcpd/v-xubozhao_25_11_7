# PowerShell run tests script
param(
    [string]$EnvDir = ".venv"
)

Set-StrictMode -Version Latest

# Setup
./setup.ps1 -EnvDir $EnvDir

# Save before snapshot
New-Item -ItemType Directory -Force -Path reports, logs | Out-Null
Copy-Item requirements.txt reports/before_requirements.txt -Force

# Run pip-audit
& "$EnvDir\Scripts\pip-audit.exe" --format=json | Out-File logs\pip_audit_before.json -Encoding utf8 -Force

# Dry-run audit
python scripts/audit_and_upgrade.py --requirements requirements.txt --output reports/suggested_requirements.txt --report reports/diff_before_after.json --log logs/audit_dryrun.log

# Apply changes
python scripts/audit_and_upgrade.py --requirements requirements.txt --output requirements.txt --apply --report reports/diff_before_after.json --log logs/audit_apply.log

# Re-install updated
& "$EnvDir\Scripts\pip.exe" install -r requirements.txt 2>&1 | Tee-Object -FilePath logs\pip_install.log -Encoding utf8 || Write-Host "pip install failed (see logs/pip_install.log)"

# After audit
& "$EnvDir\Scripts\pip-audit.exe" --format=json | Out-File logs\pip_audit_after.json -Encoding utf8 -Force

# Freeze
& "$EnvDir\Scripts\pip.exe" freeze | Out-File reports\installed_after_freeze.txt -Encoding utf8 -Force

# Validate
python tests/validate_versions.py reports/before_requirements.txt reports/installed_after_freeze.txt reports/dep_version_diff.txt

Write-Host "Audit and upgrade test run complete. Reports in /reports and logs in /logs."