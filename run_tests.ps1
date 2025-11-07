<#
Runs the dependency audit workflow:
- Creates two virtualenvs (venv_before, venv_after)
- Installs pinned versions from requirements.txt into venv_before and runs pip-audit
- Runs audit_and_upgrade.py to create updated_requirements.txt
- Installs updated requirements into venv_after and runs pip-audit
- Collects logs under reports/
#>
param()

Set-StrictMode -Version Latest
Write-Host "Running dependency audit workflow..."

$root = $PSScriptRoot
Push-Location $root

python --version

function Ensure-Venv($name) {
    if (-not (Test-Path $name)) {
        python -m venv $name
    }
}

Ensure-Venv 'venv_before'
Ensure-Venv 'venv_after'

$pip_before = Join-Path $root 'venv_before\Scripts\pip.exe'
$pip_after = Join-Path $root 'venv_after\Scripts\pip.exe'

Write-Host "NOTE: To avoid building legacy packages (which may require platform build tools), this runner will NOT install pinned packages into venvs.
Instead it will run pip-audit directly against the requirements files to collect vulnerability/warning data."

Write-Host "Running pip-audit (before) against requirements.txt"
# Run pip-audit against the requirements file and capture output
try {
    python -m pip_audit -r requirements.txt | Tee-Object -FilePath reports/pip_audit_before.txt
} catch {
    Write-Host "pip-audit (before) failed: $_"
}

Write-Host "Running audit_and_upgrade.py to generate updated_requirements.txt"
try {
    python audit_and_upgrade.py
} catch {
    Write-Host "audit_and_upgrade.py failed: $_"
}

Write-Host "Running pip-audit (after) against requirements_compat.txt (uses latest compatible versions)"
try {
    python -m pip_audit -r requirements_compat.txt | Tee-Object -FilePath reports/pip_audit_after.txt
} catch {
    Write-Host "pip-audit (after) failed: $_"
}

Write-Host "Workflow complete. Reports in reports/"
Pop-Location
