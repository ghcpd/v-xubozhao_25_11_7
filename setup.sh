#!/usr/bin/env bash
set -euo pipefail
PYTHON=${PYTHON:-python3}
# Create venv
$PYTHON -m venv .venv
. .venv/bin/activate
pip install -U pip
# Install auditing tools and packaging libs
pip install pip-audit safety packaging requests
# Install requirement files (for reproducibility, this is optional)
if [ -f requirements.txt ]; then
  pip install -r requirements.txt
fi

echo "Environment setup complete. Activate with '. .venv/bin/activate'"