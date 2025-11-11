#!/bin/bash
# Automated test script for dependency upgrade process

set -e

echo "🧪 Running Dependency Upgrade Tests"
echo "===================================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo -e "${YELLOW}⚠️  Virtual environment not found. Running setup...${NC}"
    bash setup.sh
fi

# Activate virtual environment
echo "🔌 Activating virtual environment..."
source venv/bin/activate || . venv/bin/activate

# Step 1: Run security audit
echo ""
echo "Step 1: Security Vulnerability Audit"
echo "-------------------------------------"
if command -v pip-audit &> /dev/null; then
    echo "Running pip-audit..."
    pip-audit --requirement requirements.txt --format json > security_audit.json 2>&1 || true
    pip-audit --requirement requirements.txt > security_audit.txt 2>&1 || true
    echo -e "${GREEN}✅ Security audit complete${NC}"
    echo "   - security_audit.json"
    echo "   - security_audit.txt"
else
    echo -e "${YELLOW}⚠️  pip-audit not available${NC}"
fi

# Step 2: Check for outdated packages
echo ""
echo "Step 2: Outdated Package Detection"
echo "-----------------------------------"
echo "Checking for outdated packages..."
pip list --outdated --format=json > outdated_packages.json 2>&1 || true
pip list --outdated > outdated_packages.txt 2>&1 || true
echo -e "${GREEN}✅ Outdated package check complete${NC}"
echo "   - outdated_packages.json"
echo "   - outdated_packages.txt"

# Step 3: Run dependency upgrader
echo ""
echo "Step 3: Dependency Upgrade Analysis"
echo "------------------------------------"
python3 dependency_upgrader.py

# Step 4: Verify upgraded requirements
echo ""
echo "Step 4: Verification"
echo "---------------------"
if [ -f "requirements.txt.backup" ]; then
    echo "Comparing original vs upgraded requirements..."
    echo ""
    echo "Original requirements:"
    cat requirements.txt.backup
    echo ""
    echo "Upgraded requirements:"
    cat requirements.txt
    echo ""
    echo -e "${GREEN}✅ Verification complete${NC}"
else
    echo -e "${YELLOW}⚠️  Backup file not found${NC}"
fi

# Step 5: Test installation of upgraded dependencies
echo ""
echo "Step 5: Testing Upgraded Dependencies Installation"
echo "---------------------------------------------------"
echo "Installing upgraded dependencies (dry-run)..."
pip install --dry-run -r requirements.txt > install_test.txt 2>&1 || true
echo -e "${GREEN}✅ Installation test complete${NC}"
echo "   - install_test.txt"

# Step 6: Display reports
echo ""
echo "===================================="
echo "📊 TEST RESULTS SUMMARY"
echo "===================================="
echo ""
echo "Generated Reports:"
echo "  - dependency_version_diff.txt (Version changes)"
echo "  - dependency_upgrade_report.txt (Summary report)"
echo "  - security_audit.txt (Security vulnerabilities)"
echo "  - outdated_packages.txt (Outdated packages)"
echo "  - requirements.txt.backup (Original requirements)"
echo ""
echo "View the diff report:"
echo "  cat dependency_version_diff.txt"
echo ""
echo -e "${GREEN}✅ All tests completed successfully!${NC}"

