# Setup script for dependency upgrade test environment
# Run: .\setup.ps1

Write-Host "=== Dependency Upgrade Test Environment Setup ===" -ForegroundColor Green
Write-Host "Setting up environment for dependency upgrade testing..." -ForegroundColor Cyan

# Check Python installation
Write-Host "`nChecking Python installation..." -ForegroundColor Cyan
$pythonVersion = & python --version 2>&1
Write-Host "Python version: $pythonVersion" -ForegroundColor Green

# Create virtual environment if it doesn't exist
$venvPath = "venv"
if (-not (Test-Path $venvPath)) {
    Write-Host "`nCreating virtual environment..." -ForegroundColor Cyan
    & python -m venv $venvPath
    Write-Host "Virtual environment created at: $venvPath" -ForegroundColor Green
} else {
    Write-Host "Virtual environment already exists at: $venvPath" -ForegroundColor Yellow
}

# Activate virtual environment
Write-Host "`nActivating virtual environment..." -ForegroundColor Cyan
& ".\$venvPath\Scripts\Activate.ps1"

# Upgrade pip, setuptools, and wheel
Write-Host "`nUpgrading pip, setuptools, and wheel..." -ForegroundColor Cyan
& python -m pip install --upgrade pip setuptools wheel
Write-Host "Pip upgrade complete!" -ForegroundColor Green

# Install pip-audit for security checks
Write-Host "`nInstalling pip-audit for security checks..." -ForegroundColor Cyan
& python -m pip install pip-audit
Write-Host "pip-audit installed!" -ForegroundColor Green

# Create logs directory
if (-not (Test-Path "logs")) {
    New-Item -ItemType Directory -Path "logs" | Out-Null
    Write-Host "Created logs directory" -ForegroundColor Green
}

# Create reports directory
if (-not (Test-Path "reports")) {
    New-Item -ItemType Directory -Path "reports" | Out-Null
    Write-Host "Created reports directory" -ForegroundColor Green
}

# Create backups directory
if (-not (Test-Path "backups")) {
    New-Item -ItemType Directory -Path "backups" | Out-Null
    Write-Host "Created backups directory" -ForegroundColor Green
}

Write-Host "`n=== Setup Complete ===" -ForegroundColor Green
Write-Host "Next steps:" -ForegroundColor Cyan
Write-Host "1. Run: python check_dependencies.py" -ForegroundColor White
Write-Host "2. Run: python upgrade_dependencies.py" -ForegroundColor White
Write-Host "3. Run: python validate_upgrades.py" -ForegroundColor White
Write-Host "Or run: make all (if Makefile available)" -ForegroundColor White
