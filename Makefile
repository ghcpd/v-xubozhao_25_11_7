# Simple Makefile for running setup and auditor
.PHONY: setup audit apply report

setup:
	bash setup.sh

audit:
	bash run_tests.sh

apply:
	python scripts/audit_and_upgrade.py --requirements requirements.txt --output requirements.txt --apply --report reports/diff_before_after.json --log logs/audit_apply.log

report:
	@echo "Reports are generated in reports/ and logs/"