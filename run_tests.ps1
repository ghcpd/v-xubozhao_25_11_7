Set-StrictMode -Version Latest
# 1. Setup
.\setup.ps1
. .\.venv\Scripts\Activate.ps1

# 2. Audit and upgrade
python .\scripts\audit_and_upgrade.py

# 3. Install updated
pip install -r requirements-updated.txt

# 4. Validate
python .\scripts\validate_deps.py

# 5. Print reports
Get-Content dependency_diff.md -TotalCount 200
Get-Content audit.log -TotalCount 200
Get-Content validate.log -TotalCount 200
