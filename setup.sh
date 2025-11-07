#!/usr/bin/env bash
set -euo pipefail
python -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
pip install pip-tools||true
pip install pip-audit||true
pip install safety||true
printf "Environment setup complete.\n"
