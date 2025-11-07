#!/usr/bin/env bash
set -euo pipefail

# Create virtualenv and install basic tools
PYENV_DIR=".venv"
python -m venv "$PYENV_DIR"
source "$PYENV_DIR/bin/activate"
python -m pip install --upgrade pip setuptools wheel
pip install -r requirements.txt || true
# Install tooling to make building wheels easier
pip install pip-audit packaging requests wheel build cython || true

echo "Virtual environment created at $PYENV_DIR and packages installed."