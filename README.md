# Dependency Upgrade Testing Suite

This project provides automated tools for detecting outdated dependencies, checking for security vulnerabilities, and safely upgrading Python package versions.

## 🎯 Features

- **Security Vulnerability Scanning**: Uses `pip-audit` to detect known security issues
- **Outdated Package Detection**: Identifies packages with newer versions available
- **Safe Upgrade Suggestions**: Recommends compatible version upgrades
- **Version Diff Reports**: Generates before-and-after comparison reports
- **Automated Testing**: Complete test suite for reproducible dependency management

## 📋 Prerequisites

- Python 3.7+
- pip
- bash (for shell scripts)

## 🚀 Quick Start

### 1. Setup Environment

```bash
# Option 1: Using setup script
bash setup.sh

# Option 2: Using Makefile
make setup
```

This will:
- Create a virtual environment
- Install dependency analysis tools (pip-audit, safety, etc.)
- Install current dependencies from `requirements.txt`

### 2. Run Full Test Suite

```bash
# Option 1: Using test script
bash run_tests.sh

# Option 2: Using Makefile
make test
```

### 3. Run Individual Tasks

```bash
# Security audit only
make audit

# Dependency upgrade analysis
make upgrade

# View version diff report
make diff

# Verify upgraded dependencies
make verify
```

## 📊 Generated Reports

After running the tests, you'll find:

- **`dependency_version_diff.txt`**: Detailed before-and-after version comparison
- **`dependency_upgrade_report.txt`**: Executive summary of findings
- **`security_audit.txt`**: Security vulnerability warnings
- **`outdated_packages.txt`**: List of outdated packages
- **`requirements.txt.backup`**: Backup of original requirements file

## 🔧 Manual Usage

### Run Python Script Directly

```bash
source venv/bin/activate
python3 dependency_upgrader.py
```

### Check Security Vulnerabilities

```bash
source venv/bin/activate
pip-audit --requirement requirements.txt
```

### Check Outdated Packages

```bash
source venv/bin/activate
pip list --outdated
```

## 📝 Project Structure

```
.
├── requirements.txt              # Original dependencies (will be updated)
├── requirements.txt.backup       # Backup of original (created automatically)
├── setup.sh                      # Environment setup script
├── run_tests.sh                  # Automated test runner
├── dependency_upgrader.py        # Main upgrade analysis script
├── Makefile                      # Automation commands
├── README.md                     # This file
└── Generated Reports:
    ├── dependency_version_diff.txt
    ├── dependency_upgrade_report.txt
    ├── security_audit.txt
    └── outdated_packages.txt
```

## 🧹 Cleanup

```bash
# Remove generated reports (keeps backup)
make clean

# Remove everything including backup
make clean-all
```

## ⚠️ Important Notes

1. **Backup**: The original `requirements.txt` is automatically backed up before any changes
2. **Virtual Environment**: All operations run in an isolated virtual environment
3. **Dry-Run Testing**: Upgraded dependencies are tested with `--dry-run` to avoid breaking installations
4. **Compatibility**: Upgrade suggestions prioritize backward compatibility where possible

## 🔍 Understanding the Output

### Security Audit
- Shows known CVEs (Common Vulnerabilities and Exposures)
- Indicates severity levels (CRITICAL, HIGH, MEDIUM, LOW)
- Provides fix version recommendations

### Version Diff Report
- **UPGRADED**: Package version was increased
- **UNCHANGED**: Package version remains the same
- **REMOVED**: Package was removed (shouldn't happen in normal operation)

### Outdated Packages
- Lists packages with newer versions available on PyPI
- Shows current vs. latest version

## 🐛 Troubleshooting

### Virtual Environment Issues
```bash
# Recreate virtual environment
rm -rf venv
make setup
```

### Missing Tools
```bash
# Reinstall analysis tools
source venv/bin/activate
pip install pip-audit safety pip-check pip-review pipdeptree
```

### Permission Errors
```bash
# Make scripts executable
chmod +x setup.sh run_tests.sh
```

## 📚 Additional Resources

- [pip-audit Documentation](https://github.com/trailofbits/pip-audit)
- [Python Packaging Guide](https://packaging.python.org/)
- [Semantic Versioning](https://semver.org/)

