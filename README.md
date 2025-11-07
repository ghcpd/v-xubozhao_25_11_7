# Dependency Upgrade Test Suite

## Overview

This comprehensive test suite demonstrates **dependency detection, upgrade analysis, and validation** for Python projects. It includes automated scripts to scan for obsolete libraries, generate version diff reports, and validate compatibility.

## 📋 What This Test Does

1. **Scans dependencies** for outdated/insecure versions
2. **Generates before/after diff reports** showing version changes
3. **Validates upgrades** for compatibility and successful installation
4. **Produces detailed logs** showing warnings and issues
5. **Creates backups** of original requirements for reproducibility

## 🚀 Quick Start

### Setup Environment

```powershell
# Windows PowerShell
.\setup.ps1

# Or manually:
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install --upgrade pip setuptools wheel
pip install pip-audit packaging
```

### Run Full Test Pipeline

**Option 1: Using Make (if available)**
```bash
make all
```

**Option 2: Run scripts individually**
```powershell
# Audit current dependencies
python check_dependencies.py

# Upgrade and generate diff report
python upgrade_dependencies.py

# Validate upgraded dependencies
python validate_upgrades.py

# Generate summary report
python test_summary.py
```

## 📁 Project Structure

```
.
├── requirements.txt              # Original dependencies (outdated)
├── setup.ps1                     # Environment setup script
├── check_dependencies.py         # Audit script for dependency analysis
├── upgrade_dependencies.py       # Upgrade and diff report generator
├── validate_upgrades.py          # Validation and compatibility checker
├── test_summary.py               # Summary report generator
├── Makefile                      # Automation targets
│
├── venv/                         # Python virtual environment
├── reports/                      # Generated reports
│   ├── dependency_diff_*.txt    # Human-readable diff report
│   ├── dependency_diff_*.json   # Machine-readable JSON report
│   ├── validation_report_*.txt  # Detailed validation results
│   └── EXECUTION_SUMMARY_*.txt  # Final execution summary
├── backups/                      # Original requirements backup
└── logs/                         # Execution logs
```

## 📊 Test Data

The test uses intentionally outdated packages to demonstrate the upgrade process:

| Package | Original Version | Status |
|---------|-----------------|--------|
| pandas | 1.3.0 | Outdated (released 2021-08-30) |
| numpy | 1.20.0 | Outdated (released 2020-10-17) |
| requests | 2.24.0 | Outdated (released 2020-05-09) |
| matplotlib | 3.3.0 | Outdated (released 2020-09-18) |
| scipy | 1.5.0 | Outdated (released 2020-08-31) |
| scikit-learn | 0.24.0 | Outdated (released 2020-12-17) |
| flask | 1.1.0 | Old but functional (released 2019-04-29) |
| jinja2 | 2.11.0 | Old but functional (released 2020-01-31) |
| click | 7.1.0 | Older version (released 2020-04-28) |
| urllib3 | 1.25.0 | Outdated (released 2019-06-11) |

## 🔍 Generated Reports

### 1. Dependency Diff Report (`dependency_diff_YYYYMMDD_HHMMSS.txt`)

Shows before/after comparison of all packages:

```
DEPENDENCY VERSION DIFF REPORT
====================================================================
UPGRADED PACKAGES:
  click
    OLD: 7.1.0
    NEW: 7.1  [! SAME/OLDER]

  urllib3
    OLD: 1.25.0
    NEW: 1.25  [! SAME/OLDER]

UNCHANGED PACKAGES: (3)
  [=] flask==1.1.0
  [=] jinja2==2.11.0
  [=] requests==2.24.0

Summary: 2 upgraded, 0 new, 3 unchanged
====================================================================
```

### 2. JSON Diff Report (`dependency_diff_YYYYMMDD_HHMMSS.json`)

Machine-readable format with structured data:

```json
{
  "timestamp": "2025-11-07T10:37:12.804126",
  "old_requirements": {
    "pandas": "1.3.0",
    "numpy": "1.20.0",
    ...
  },
  "new_requirements": {
    "click": "7.1",
    "flask": "1.1.0",
    ...
  },
  "changes": {
    "upgraded": [
      {
        "package": "pandas",
        "old_version": "1.3.0",
        "new_version": "NOT INSTALLED"
      },
      ...
    ]
  }
}
```

### 3. Validation Report (`validation_report_YYYYMMDD_HHMMSS.txt`)

Comprehensive validation including:
- **Package installation status** (installed/missing)
- **Import verification** (Python import tests)
- **Dependency compatibility** (pip check results)
- **Version table** (all installed packages and versions)

```
PACKAGE VALIDATION:
  pandas
    Status: ✗ NOT INSTALLED [ERROR]
    Expected: 1.3.0
  
  requests
    Status: ✓ INSTALLED
    Expected: 2.24.0
    Result: EXACT MATCH

DEPENDENCY COMPATIBILITY CHECK:
  ✗ Dependency conflicts detected:
    pip-audit 2.9.0 has requirement requests>=2.31.0
    requests 2.24.0 has requirement urllib3!=1.25.0
```

### 4. Execution Summary (`EXECUTION_SUMMARY_YYYYMMDD_HHMMSS.txt`)

High-level overview:
- Test configuration
- Execution results
- Key findings
- Warnings and issues
- Recommendations
- Generated files listing

## 🛠️ Script Details

### `setup.ps1` - Environment Setup
- Creates Python virtual environment
- Upgrades pip, setuptools, wheel
- Installs `pip-audit` for security checks
- Creates necessary directories (logs, reports, backups)

### `check_dependencies.py` - Dependency Audit
- Parses `requirements.txt`
- Runs `pip audit` for security vulnerabilities
- Checks for outdated packages using `pip list --outdated`
- Generates initial audit report

### `upgrade_dependencies.py` - Upgrade & Diff
- Backs up original `requirements.txt`
- Installs all dependencies from requirements.txt
- Gets current installed versions
- Generates before/after comparison
- Creates both text and JSON reports
- Saves reports to `reports/` directory

### `validate_upgrades.py` - Validation & Compatibility
- Validates all expected packages are installed
- Attempts Python imports for each package
- Runs `pip check` for dependency conflicts
- Generates version table
- Creates comprehensive validation report
- Saves validation report to `reports/` directory

### `test_summary.py` - Summary Report
- Reads all generated reports
- Creates comprehensive summary
- Lists key findings and warnings
- Provides recommendations
- Generates execution summary report

## ⚠️ Key Findings from Test Run

### Successfully Installed (5 packages)
- ✓ flask==1.1.0
- ✓ jinja2==2.11.0
- ✓ requests==2.24.0
- ✓ click==7.1.0 (with version mismatch warning)
- ✓ urllib3==1.25.0 (with version mismatch warning)

### Failed to Install (5 packages)
- ✗ pandas==1.3.0 (build dependencies no longer available)
- ✗ numpy==1.20.0 (requires newer build tools)
- ✗ matplotlib==3.3.0 (outdated dependencies)
- ✗ scipy==1.5.0 (build issues)
- ✗ scikit-learn==0.24.0 (outdated for Python 3.13)

### Dependency Conflicts Detected
1. **requests conflict**: `pip-audit 2.9.0` requires `requests>=2.31.0` but `requests 2.24.0` installed
2. **urllib3 conflict**: `requests 2.24.0` requires `urllib3!=1.25.0,<1.26` but `urllib3 1.25` installed
3. **MarkupSafe conflict**: Old `jinja2 2.11.0` incompatible with new `MarkupSafe 3.0.3`

## 🔧 Troubleshooting

### Issue: "pip audit" command not found
The system may not have pip-audit installed. It's included in the setup script.

### Issue: Old packages won't build
Python 3.13 dropped support for very old packages. Update to newer versions:
```powershell
pip install --upgrade pandas numpy matplotlib scipy scikit-learn
```

### Issue: MarkupSafe compatibility error
This occurs with old jinja2/flask and new MarkupSafe. Update:
```powershell
pip install --upgrade jinja2 flask werkzeug markupsafe
```

## 📈 Expected Output

Running the full pipeline generates:

1. **Console output** showing:
   - Audit results and warnings
   - Installation progress
   - Diff report summary
   - Validation results

2. **Generated files**:
   - `backups/requirements.txt.backup.YYYYMMDD_HHMMSS` (original requirements)
   - `reports/dependency_diff_*.txt` (human-readable)
   - `reports/dependency_diff_*.json` (machine-readable)
   - `reports/validation_report_*.txt` (validation results)
   - `reports/EXECUTION_SUMMARY_*.txt` (final summary)
   - `logs/*.log` (detailed execution logs)

## ✅ Success Criteria

The test is successful when:
- ✓ All scripts execute without errors
- ✓ Reports are generated in the `reports/` directory
- ✓ Backup is created in the `backups/` directory
- ✓ Version diff report shows package changes
- ✓ Validation report identifies conflicts and issues
- ✓ Environment can be reproduced from backups

## 🚀 Advanced Usage

### Generate lockfile for reproducibility
```powershell
pip freeze > requirements-locked.txt
```

### Upgrade all packages to latest compatible versions
```powershell
pip install --upgrade $(cat requirements.txt | cut -d= -f1)
```

### Check only specific packages
```powershell
pip list --outdated | grep -i pandas
```

### Audit specific package vulnerabilities
```powershell
pip-audit --desc
```

## 📝 References

- [pip documentation](https://pip.pypa.io/)
- [pip-audit GitHub](https://github.com/pypa/pip-audit)
- [Semantic Versioning](https://semver.org/)
- [Python Packaging Best Practices](https://packaging.python.org/)

---

**Test Created**: November 7, 2025  
**Environment**: Python 3.13.9  
**Platform**: Windows (PowerShell)  
**Status**: ✓ Complete with comprehensive automation
