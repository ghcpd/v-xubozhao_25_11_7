#!/usr/bin/env python3
"""
Dependency Audit Script
Scans requirements.txt for outdated and insecure dependencies.
"""

import subprocess
import sys
import json
from datetime import datetime
from pathlib import Path

def log_message(message, level="INFO"):
    """Print timestamped log messages."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{timestamp}] [{level}] {message}")

def check_pip_audit():
    """Run pip audit to detect security vulnerabilities."""
    log_message("Running pip audit for security vulnerabilities...")
    try:
        result = subprocess.run(
            [sys.executable, "-m", "pip", "audit"],
            capture_output=True,
            text=True
        )
        print("\n=== PIP AUDIT RESULTS ===")
        print(result.stdout)
        if result.stderr:
            print("STDERR:", result.stderr)
        return result.returncode == 0
    except Exception as e:
        log_message(f"pip audit not available: {e}", "WARNING")
        return None

def check_pip_list_outdated():
    """Check for outdated packages using pip list."""
    log_message("Checking for outdated packages...")
    try:
        result = subprocess.run(
            [sys.executable, "-m", "pip", "list", "--outdated"],
            capture_output=True,
            text=True
        )
        print("\n=== OUTDATED PACKAGES ===")
        print(result.stdout)
        return result.stdout
    except Exception as e:
        log_message(f"Error checking outdated packages: {e}", "ERROR")
        return None

def parse_requirements(filename="requirements.txt"):
    """Parse requirements.txt file."""
    requirements = {}
    try:
        with open(filename, 'r') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#'):
                    if '==' in line:
                        pkg_name, version = line.split('==')
                        requirements[pkg_name.strip()] = version.strip()
    except FileNotFoundError:
        log_message(f"File not found: {filename}", "ERROR")
        return None
    return requirements

def get_latest_versions(packages):
    """Get latest available versions for packages."""
    log_message(f"Fetching latest versions for {len(packages)} packages...")
    latest = {}
    for pkg_name in packages.keys():
        try:
            result = subprocess.run(
                [sys.executable, "-m", "pip", "index", "versions", pkg_name],
                capture_output=True,
                text=True,
                timeout=10
            )
            # Try alternative method if index command doesn't work
            if "ERROR" in result.stderr or result.returncode != 0:
                result = subprocess.run(
                    [sys.executable, "-m", "pip", "download", pkg_name, "--no-deps", "-d", "/tmp", "--dry-run"],
                    capture_output=True,
                    text=True,
                    timeout=10
                )
        except Exception as e:
            log_message(f"Could not fetch version for {pkg_name}: {e}", "WARNING")
    return latest

def generate_audit_report(requirements):
    """Generate comprehensive audit report."""
    log_message("Generating audit report...")
    report = {
        "timestamp": datetime.now().isoformat(),
        "current_requirements": requirements,
        "total_packages": len(requirements)
    }
    
    print("\n=== DEPENDENCY AUDIT REPORT ===")
    print(f"Timestamp: {report['timestamp']}")
    print(f"Total Packages: {report['total_packages']}")
    print("\nCurrent Dependencies:")
    for pkg, version in requirements.items():
        print(f"  - {pkg}=={version}")
    
    return report

def main():
    """Main audit function."""
    log_message("Starting dependency audit...")
    
    # Parse current requirements
    requirements = parse_requirements()
    if not requirements:
        log_message("Failed to parse requirements.txt", "ERROR")
        sys.exit(1)
    
    # Generate initial report
    generate_audit_report(requirements)
    
    # Check for security issues
    audit_result = check_pip_audit()
    
    # Check for outdated packages
    outdated = check_pip_list_outdated()
    
    log_message("Audit complete!")
    print("\n=== NEXT STEPS ===")
    print("1. Run: python upgrade_dependencies.py")
    print("2. Review the generated diff report")
    print("3. Validate upgrades with: python validate_upgrades.py")

if __name__ == "__main__":
    main()
