@echo off
REM Setup script for dependency upgrade testing environment (Windows)

echo 🔧 Setting up dependency upgrade testing environment...

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python is not installed. Please install Python 3 first.
    exit /b 1
)

REM Create virtual environment if it doesn't exist
if not exist "venv" (
    echo 📦 Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
echo 🔌 Activating virtual environment...
call venv\Scripts\activate.bat

REM Upgrade pip
echo ⬆️  Upgrading pip...
python -m pip install --upgrade pip setuptools wheel

REM Install dependency analysis tools
echo 📥 Installing dependency analysis tools...
pip install pip-audit safety pip-check pip-review pipdeptree

REM Install current dependencies (for baseline)
echo 📥 Installing current dependencies from requirements.txt...
pip install -r requirements.txt

echo ✅ Setup complete!
echo.
echo Available tools:
echo   - pip-audit: Security vulnerability scanning
echo   - safety: Security vulnerability checking
echo   - pip-check: Check for outdated packages
echo   - pip-review: Interactive dependency updates
echo   - pipdeptree: Dependency tree visualization

pause

