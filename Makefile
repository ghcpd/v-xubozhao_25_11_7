.PHONY: help setup audit upgrade validate clean report all

# Default target
help:
	@echo "Dependency Upgrade Test Suite"
	@echo "============================="
	@echo ""
	@echo "Available targets:"
	@echo "  make setup       - Setup virtual environment and install tools"
	@echo "  make audit       - Audit current dependencies for issues"
	@echo "  make upgrade     - Upgrade dependencies and generate diff report"
	@echo "  make validate    - Validate upgraded dependencies"
	@echo "  make report      - Generate final reports"
	@echo "  make clean       - Clean generated files"
	@echo "  make all         - Run complete pipeline (setup -> audit -> upgrade -> validate)"
	@echo ""

# Setup virtual environment
setup:
	@echo "Setting up environment..."
	python -m venv venv
	. venv/Scripts/activate && python -m pip install --upgrade pip setuptools wheel
	. venv/Scripts/activate && python -m pip install pip-audit packaging
	mkdir -p logs reports backups
	@echo "Setup complete!"

# Audit dependencies
audit: setup
	@echo "Auditing current dependencies..."
	. venv/Scripts/activate && python check_dependencies.py 2>&1 | tee logs/audit_$(shell date +%Y%m%d_%H%M%S).log

# Upgrade dependencies
upgrade: audit
	@echo "Upgrading dependencies..."
	. venv/Scripts/activate && python upgrade_dependencies.py 2>&1 | tee logs/upgrade_$(shell date +%Y%m%d_%H%M%S).log

# Validate upgrades
validate: upgrade
	@echo "Validating upgraded dependencies..."
	. venv/Scripts/activate && python validate_upgrades.py 2>&1 | tee logs/validate_$(shell date +%Y%m%d_%H%M%S).log

# Generate comprehensive report
report: validate
	@echo "Generating final report..."
	@echo "Report files are in the 'reports' directory"
	@ls -la reports/
	@echo ""
	@echo "Log files are in the 'logs' directory"
	@ls -la logs/

# Clean generated files
clean:
	@echo "Cleaning generated files..."
	rm -rf venv __pycache__ *.pyc
	rm -rf logs/* reports/* backups/*
	@echo "Clean complete!"

# Run complete pipeline
all: setup audit upgrade validate report
	@echo ""
	@echo "===================================="
	@echo "Dependency Upgrade Pipeline Complete"
	@echo "===================================="
	@echo "Check the following for results:"
	@echo "  - Reports: reports/"
	@echo "  - Logs: logs/"
	@echo "  - Backups: backups/"
