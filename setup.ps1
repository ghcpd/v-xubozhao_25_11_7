# PowerShell setup for Windows
Param(
  [string]$python = "python"
)
$venv = ".venv"
& $python -m venv $venv
& "$venv/Scripts/Activate.ps1"
python -m pip install --upgrade pip
pip install pip-audit safety packaging requests
if (Test-Path requirements.txt) {
  pip install -r requirements.txt
}
Write-Host "Environment setup complete. Activate with '\$venv\\Scripts\\Activate.ps1'"