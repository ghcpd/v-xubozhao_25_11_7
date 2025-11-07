param()
$venv = '.venv'
if (-not (Test-Path $venv)) {
    python -m venv $venv
}
$activate = Join-Path $venv 'Scripts\Activate.ps1'
. $activate
pip install --upgrade pip
pip install -r requirements.txt -q
pip install pip-audit safety -q

$OutDir = '.\dependency_audit'
if (-not (Test-Path $OutDir)) { New-Item -ItemType Directory -Path $OutDir | Out-Null }

pip freeze > "$OutDir\before_freeze.txt"

pip list --outdated --format=columns > "$OutDir\pip_outdated.txt" 2>$null
pip-audit -f json > "$OutDir\pip_audit.json" 2>$null
safety check --full-report > "$OutDir\safety_report.txt" 2>$null

Get-Content "$OutDir\pip_outdated.txt" | Select-Object -Skip 2 | ForEach-Object {
    $pkg = ($_ -split '\s+')[0]
    if ($pkg) { pip install --upgrade $pkg }
}

pip freeze > "$OutDir\after_freeze.txt"

$before = Get-Content "$OutDir\before_freeze.txt"
$after = Get-Content "$OutDir\after_freeze.txt"
$d = [System.String]::Join("`n", [System.Linq.Enumerable]::ToArray((New-Object System.Collections.Generic.List[string])) )
$d = [System.String]::Join("`n", [System.Linq.Enumerable]::ToArray([System.Collections.Generic.List[string]]::new()))
# Use Python for diff
$diffScript = @'
import difflib
with open("dependency_audit/before_freeze.txt") as f: before=f.readlines()
with open("dependency_audit/after_freeze.txt") as f: after=f.readlines()
for line in difflib.unified_diff(before, after, fromfile="before_freeze.txt", tofile="after_freeze.txt"):
    print(line, end="")
'@
$diffScript | python -

Write-Host "Audit complete. Reports in $OutDir"
Get-Content "$OutDir\pip_outdated.txt" -ErrorAction SilentlyContinue
