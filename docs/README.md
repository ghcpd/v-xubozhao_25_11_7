# Dependency Upgrade Test Suite

This workspace includes scripts to detect outdated/insecure dependencies, suggest safe upgrades, and generate a before/after diff.

Quick start (Linux/macOS):

1. Setup environment: bash setup.sh
2. Activate: source .venv/bin/activate
3. Run audit and suggested upgrades: python scripts/audit_and_upgrade.py
4. Apply curated suggested upgrades: python scripts/apply_suggested_upgrades.py
5. Install updated requirements (optional, builds might require compilers): pip install -r requirements-updated.txt
6. Validate installed packages: python scripts/validate_deps.py

On Windows, run `setup.ps1` in PowerShell and follow the same steps.

Notes:
- `pip-audit` and `safety` are used for vulnerability scanning; `pip list --outdated` and `pip index versions` are used to detect latest versions.
- Building packages like `numpy` and `pandas` often requires system packages (C compilers, BLAS/LAPACK). On CI (Ubuntu), GitHub actions typically supports them.
- The `apply_suggested_upgrades.py` script contains curated mapping for sample tests — inspect `dependency_diff.md` before making changes.
