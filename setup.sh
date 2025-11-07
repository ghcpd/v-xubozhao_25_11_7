#!/usr/bin/env bash
# Create a venv and install tools for dependency auditing and upgrades
set -euo pipefail
python -m venv .venv
source .venv/bin/activate
python -m pip install -U pip
pip install pip-audit safety pip-tools pip-review

# Optional: install requirements for the project
if [ -f requirements.txt ]; then
  pip install -r requirements.txt || true
fi

echo "Environment ready. Activate with: source .venv/bin/activate"