param()
$venv = '.venv'
if (-not (Test-Path $venv)) { python -m venv $venv }
. "$venv/Scripts/Activate.ps1"
python -m pip install --upgrade pip
pip install -r requirements.txt
pip install pip-audit safety -q
Write-Host "Environment setup complete."
