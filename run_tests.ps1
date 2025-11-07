# PowerShell test runner
. .\.venv\Scripts\Activate.ps1
python .\scripts\audit_and_upgrade.py --requirements requirements.txt --output requirements-updated.txt --report report.md --audit-logs audit_logs.txt
# Optionally install updated requirements
pip install -r requirements-updated.txt || Write-Host 'pip install failed - continuing'
python .\scripts\validate_versions.py --requirements requirements-updated.txt --report validation_report.txt
python .\scripts\generate_diff.py --before requirements.txt --after requirements-updated.txt --out version-diff.txt

Get-Content report.md
Write-Host "`nAudit logs:`n"
Get-Content audit_logs.txt
Write-Host "`nValidation report:`n"
Get-Content validation_report.txt
Write-Host "`nVersion diff:`n"
Get-Content version-diff.txt
