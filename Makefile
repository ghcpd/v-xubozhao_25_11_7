VENV=.venv
PY=${PY:-python3}

.PHONY: setup audit validate ci clean

setup:
	$(PY) -m venv $(VENV)
	. $(VENV)/bin/activate; pip install -U pip; pip install -r requirements.txt; pip install pip-audit safety packaging requests

audit:
	. $(VENV)/bin/activate; python scripts/audit_and_upgrade.py --requirements requirements.txt --output requirements-updated.txt --report report.md --audit-logs audit_logs.txt

validate:
	. $(VENV)/bin/activate; python scripts/validate_versions.py --requirements requirements-updated.txt --report validation_report.txt

ci: setup audit validate

clean:
	rm -rf $(VENV) requirements-updated.txt report.md audit_logs.txt validation_report.txt
