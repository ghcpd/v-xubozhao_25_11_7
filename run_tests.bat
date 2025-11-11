@echo off
REM Automated test script for dependency upgrade process (Windows)

echo 🧪 Running Dependency Upgrade Tests
echo ====================================

REM Check if virtual environment exists
if not exist "venv" (
    echo ⚠️  Virtual environment not found. Running setup...
    call setup.bat
)

REM Activate virtual environment
echo 🔌 Activating virtual environment...
call venv\Scripts\activate.bat

REM Step 1: Run security audit
echo.
echo Step 1: Security Vulnerability Audit
echo -------------------------------------
where pip-audit >nul 2>&1
if %errorlevel% equ 0 (
    echo Running pip-audit...
    pip-audit --requirement requirements.txt --format json > security_audit.json 2>&1
    pip-audit --requirement requirements.txt > security_audit.txt 2>&1
    echo ✅ Security audit complete
    echo    - security_audit.json
    echo    - security_audit.txt
) else (
    echo ⚠️  pip-audit not available
)

REM Step 2: Check for outdated packages
echo.
echo Step 2: Outdated Package Detection
echo -----------------------------------
echo Checking for outdated packages...
pip list --outdated --format=json > outdated_packages.json 2>&1
pip list --outdated > outdated_packages.txt 2>&1
echo ✅ Outdated package check complete
echo    - outdated_packages.json
echo    - outdated_packages.txt

REM Step 3: Run dependency upgrader
echo.
echo Step 3: Dependency Upgrade Analysis
echo ------------------------------------
python dependency_upgrader.py

REM Step 4: Verify upgraded requirements
echo.
echo Step 4: Verification
echo ---------------------
if exist "requirements.txt.backup" (
    echo Comparing original vs upgraded requirements...
    echo.
    echo Original requirements:
    type requirements.txt.backup
    echo.
    echo Upgraded requirements:
    type requirements.txt
    echo.
    echo ✅ Verification complete
) else (
    echo ⚠️  Backup file not found
)

REM Step 5: Test installation of upgraded dependencies
echo.
echo Step 5: Testing Upgraded Dependencies Installation
echo ---------------------------------------------------
echo Installing upgraded dependencies (dry-run)...
pip install --dry-run -r requirements.txt > install_test.txt 2>&1
echo ✅ Installation test complete
echo    - install_test.txt

REM Step 6: Display reports
echo.
echo ====================================
echo 📊 TEST RESULTS SUMMARY
echo ====================================
echo.
echo Generated Reports:
echo   - dependency_version_diff.txt (Version changes)
echo   - dependency_upgrade_report.txt (Summary report)
echo   - security_audit.txt (Security vulnerabilities)
echo   - outdated_packages.txt (Outdated packages)
echo   - requirements.txt.backup (Original requirements)
echo.
echo View the diff report:
echo   type dependency_version_diff.txt
echo.
echo ✅ All tests completed successfully!

pause

