.PHONY: setup test audit upgrade clean help install verify diff

# Default target
help:
	@echo "Dependency Upgrade Management"
	@echo "=============================="
	@echo ""
	@echo "Available targets:"
	@echo "  make setup      - Set up virtual environment and install tools"
	@echo "  make install    - Install current dependencies"
	@echo "  make audit      - Run security audit only"
	@echo "  make upgrade    - Run full upgrade process"
	@echo "  make test       - Run all tests (audit + upgrade + verify)"
	@echo "  make verify     - Verify upgraded dependencies can be installed"
	@echo "  make diff       - Show version diff report"
	@echo "  make clean      - Clean generated files and reports"
	@echo ""

# Setup virtual environment and tools
setup:
	@echo "🔧 Setting up environment..."
	bash setup.sh

# Install current dependencies
install:
	@echo "📥 Installing dependencies..."
	@if [ ! -d "venv" ]; then \
		echo "⚠️  Virtual environment not found. Run 'make setup' first."; \
		exit 1; \
	fi
	@source venv/bin/activate && pip install -r requirements.txt

# Run security audit only
audit:
	@echo "🔒 Running security audit..."
	@if [ ! -d "venv" ]; then \
		echo "⚠️  Virtual environment not found. Run 'make setup' first."; \
		exit 1; \
	fi
	@source venv/bin/activate && \
		pip-audit --requirement requirements.txt > security_audit.txt 2>&1 || true && \
		echo "✅ Security audit complete. See security_audit.txt"

# Run full upgrade process
upgrade:
	@echo "⬆️  Running dependency upgrade..."
	@if [ ! -d "venv" ]; then \
		echo "⚠️  Virtual environment not found. Run 'make setup' first."; \
		exit 1; \
	fi
	@source venv/bin/activate && python3 dependency_upgrader.py

# Run all tests
test:
	@echo "🧪 Running all tests..."
	bash run_tests.sh

# Verify upgraded dependencies
verify:
	@echo "✅ Verifying upgraded dependencies..."
	@if [ ! -d "venv" ]; then \
		echo "⚠️  Virtual environment not found. Run 'make setup' first."; \
		exit 1; \
	fi
	@if [ ! -f "requirements.txt.backup" ]; then \
		echo "⚠️  No backup found. Run 'make upgrade' first."; \
		exit 1; \
	fi
	@source venv/bin/activate && \
		pip install --dry-run -r requirements.txt > install_test.txt 2>&1 && \
		echo "✅ Verification complete. See install_test.txt"

# Show diff report
diff:
	@if [ -f "dependency_version_diff.txt" ]; then \
		cat dependency_version_diff.txt; \
	else \
		echo "⚠️  Diff report not found. Run 'make upgrade' first."; \
	fi

# Clean generated files
clean:
	@echo "🧹 Cleaning generated files..."
	@rm -f security_audit.txt security_audit.json
	@rm -f outdated_packages.txt outdated_packages.json
	@rm -f dependency_version_diff.txt dependency_upgrade_report.txt
	@rm -f install_test.txt
	@echo "✅ Clean complete"
	@echo "⚠️  Note: requirements.txt.backup is preserved"

# Clean everything including backup
clean-all: clean
	@rm -f requirements.txt.backup
	@echo "✅ Full clean complete"

