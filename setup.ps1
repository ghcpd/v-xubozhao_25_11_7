<#
Setup script for Windows PowerShell. Creates a tools virtualenv and installs pip-audit and packaging.
#>
param()

Write-Host "Setting up tools environment..."
$tools = Join-Path $PSScriptRoot 'tools_venv'
if (-not (Test-Path $tools)) {
    python -m venv $tools
}
Write-Host "Upgrading pip and installing tooling into tools_venv..."
python -m pip install --upgrade pip
python -m pip install pip-audit packaging requests
Write-Host "Tools installed in $tools"
