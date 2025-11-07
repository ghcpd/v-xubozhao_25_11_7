#!/usr/bin/env bash
set -euo pipefail
# 1. Setup environment
bash setup.sh
source .venv/bin/activate

# 2. Run audit & upgrade suggestion
python scripts/audit_and_upgrade.py

# 3. Install updated requirements to validate
pip install -r requirements-updated.txt

# 4. Validate installation
python scripts/validate_deps.py

# 5. Show reports
echo "=== DIFF REPORT ==="
cat dependency_diff.md

echo "=== AUDIT LOG (first 200 lines) ==="
head -n 200 audit.log

echo "=== VALIDATE LOG ==="
cat validate.log
