# PowerShell setup script for Windows
param(
    [string]$EnvDir = ".venv"
)

python -m venv $EnvDir
$activate = Join-Path $EnvDir 'Scripts\Activate.ps1'
& $activate
python -m pip install --upgrade pip setuptools wheel
pip install -r requirements.txt -q
# Install tooling to make building wheels easier
pip install pip-audit packaging requests wheel build cython -q || true

echo "Virtual environment created at $EnvDir and packages installed."