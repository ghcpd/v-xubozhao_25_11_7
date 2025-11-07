#!/usr/bin/env bash
set -euo pipefail
./setup.sh
./audit_and_upgrade.sh
python validate_and_report.py
