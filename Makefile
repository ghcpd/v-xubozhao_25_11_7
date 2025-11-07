setup:
	bash setup.sh

audit:
	bash audit_and_upgrade.sh

run: setup audit
	python validate_and_report.py
