# PowerShell setup script for Windows
Set-StrictMode -Version Latest
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -U pip
pip install pip-audit safety pip-tools pip-review
if (Test-Path requirements.txt) { pip install -r requirements.txt }
Write-Host "Environment ready. Run: .\.venv\Scripts\Activate.ps1"