venv:
	bash setup.sh

install:
	bash setup.sh

audit:
	python scripts/audit_and_upgrade.py

validate:
	python scripts/validate_deps.py

ci: venv audit validate

.PHONY: venv install audit validate ci
