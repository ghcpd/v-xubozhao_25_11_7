#!/usr/bin/env bash
set -euo pipefail
venv='.venv'
if [ ! -d "$venv" ]; then
  python -m venv "$venv"
fi
source "$venv/bin/activate"
pip install --upgrade pip
pip install -r requirements.txt || true
pip install pip-audit safety || true

OUTDIR=./dependency_audit
mkdir -p "$OUTDIR"

echo "Recording installed packages (before)..."
pip freeze > "$OUTDIR/before_freeze.txt"

echo "--- Running pip list --outdated ---"
pip list --outdated --format=columns > "$OUTDIR/pip_outdated.txt" || true

echo "--- Running pip-audit ---"
pip-audit -f json > "$OUTDIR/pip_audit.json" || true

echo "--- Running safety check ---"
safety check --full-report > "$OUTDIR/safety_report.txt" || true

# Upgrade outdated packages to latest versions
echo "--- Upgrading outdated packages ---"
awk 'NR>2 {print $1}' "$OUTDIR/pip_outdated.txt" | while read -r pkg; do
  echo "Upgrading: $pkg"
  pip install --upgrade "$pkg" || true
done

# Record after state
pip freeze > "$OUTDIR/after_freeze.txt"

# Generate diff report
echo "--- Generating diff report ---"
python - <<'PY'
import difflib, sys
with open('dependency_audit/before_freeze.txt') as f: before=f.readlines()
with open('dependency_audit/after_freeze.txt') as f: after=f.readlines()
d = difflib.unified_diff(before, after, fromfile='before_freeze.txt', tofile='after_freeze.txt')
print('\n'.join(d))
PY

# show summary
echo "Audit complete. Reports in $OUTDIR"
cat "$OUTDIR/pip_outdated.txt" || true
