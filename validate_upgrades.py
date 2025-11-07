#!/usr/bin/env python3
"""
Dependency Validation Script
Validates that all upgraded dependencies are correctly installed and functional.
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

def validate_installed_packages(expected_packages):
    """Validate that all expected packages are installed."""
    log_message("Validating installed packages...")
    
    validation_report = []
    validation_report.append("\n" + "=" * 70)
    validation_report.append("DEPENDENCY VALIDATION REPORT")
    validation_report.append("=" * 70)
    validation_report.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    # Get pip list in JSON format
    result = subprocess.run(
        [sys.executable, "-m", "pip", "list", "--format=json"],
        capture_output=True,
        text=True
    )
    
    installed = {}
    try:
        packages = json.loads(result.stdout)
        for pkg in packages:
            installed[pkg['name'].lower()] = pkg['version']
    except json.JSONDecodeError:
        log_message("Could not parse pip list output", "ERROR")
        return False, validation_report
    
    # Validate each expected package
    all_valid = True
    validation_report.append("PACKAGE VALIDATION:")
    validation_report.append("-" * 70)
    
    for pkg_name, expected_version in expected_packages.items():
        pkg_lower = pkg_name.lower()
        if pkg_lower in installed:
            actual_version = installed[pkg_lower]
            status = "✓ INSTALLED"
            version_match = actual_version == expected_version
            version_status = "EXACT MATCH" if version_match else f"INSTALLED: {actual_version}"
            
            validation_report.append(f"  {pkg_name}")
            validation_report.append(f"    Status: {status}")
            validation_report.append(f"    Expected: {expected_version}")
            validation_report.append(f"    Result: {version_status}")
            
            if not version_match:
                all_valid = False
                validation_report[-1] += " [WARNING]"
        else:
            validation_report.append(f"  {pkg_name}")
            validation_report.append(f"    Status: ✗ NOT INSTALLED [ERROR]")
            validation_report.append(f"    Expected: {expected_version}")
            all_valid = False
    
    validation_report.append("")
    
    # Test imports
    validation_report.append("\nIMPORT VALIDATION:")
    validation_report.append("-" * 70)
    
    import_mapping = {
        'numpy': 'numpy',
        'pandas': 'pandas',
        'requests': 'requests',
        'matplotlib': 'matplotlib',
        'scipy': 'scipy',
        'scikit-learn': 'sklearn',
        'flask': 'flask',
        'jinja2': 'jinja2',
        'click': 'click',
        'urllib3': 'urllib3'
    }
    
    for pkg_name in expected_packages.keys():
        import_name = import_mapping.get(pkg_name, pkg_name)
        try:
            __import__(import_name)
            validation_report.append(f"  ✓ {pkg_name} (import: {import_name}) - OK")
        except ImportError as e:
            validation_report.append(f"  ✗ {pkg_name} (import: {import_name}) - FAILED: {e}")
            all_valid = False
        except Exception as e:
            validation_report.append(f"  ? {pkg_name} (import: {import_name}) - ERROR: {e}")
    
    validation_report.append("")
    
    # Run pip check
    validation_report.append("\nDEPENDENCY COMPATIBILITY CHECK:")
    validation_report.append("-" * 70)
    
    result = subprocess.run(
        [sys.executable, "-m", "pip", "check"],
        capture_output=True,
        text=True
    )
    
    if result.returncode == 0:
        validation_report.append("  ✓ All dependencies are compatible (no conflicts detected)")
    else:
        validation_report.append("  ✗ Dependency conflicts detected:")
        for line in result.stdout.split('\n'):
            if line.strip():
                validation_report.append(f"    {line}")
        all_valid = False
    
    validation_report.append("")
    validation_report.append("=" * 70)
    
    if all_valid:
        validation_report.append("VALIDATION RESULT: ✓ ALL CHECKS PASSED")
    else:
        validation_report.append("VALIDATION RESULT: ✗ SOME CHECKS FAILED")
    
    validation_report.append("=" * 70)
    
    return all_valid, validation_report

def generate_version_table():
    """Generate a table of all installed versions."""
    log_message("Generating version table...")
    
    result = subprocess.run(
        [sys.executable, "-m", "pip", "list", "--format=json"],
        capture_output=True,
        text=True
    )
    
    table = []
    table.append("\n" + "=" * 70)
    table.append("INSTALLED PACKAGES VERSION TABLE")
    table.append("=" * 70)
    table.append(f"{'Package Name':<40} {'Version':<30}")
    table.append("-" * 70)
    
    try:
        packages = json.loads(result.stdout)
        for pkg in sorted(packages, key=lambda x: x['name'].lower()):
            name = pkg['name'][:39]
            version = pkg['version'][:29]
            table.append(f"{name:<40} {version:<30}")
    except json.JSONDecodeError:
        table.append("Could not parse pip list output")
    
    table.append("=" * 70)
    
    return "\n".join(table)

def main():
    """Main validation function."""
    log_message("Starting dependency validation...")
    
    # Parse requirements
    expected_packages = parse_requirements()
    if not expected_packages:
        log_message("Failed to parse requirements.txt", "ERROR")
        sys.exit(1)
    
    log_message(f"Validating {len(expected_packages)} dependencies")
    
    # Validate packages
    all_valid, validation_report = validate_installed_packages(expected_packages)
    
    # Print reports
    report_text = "\n".join(validation_report)
    print(report_text)
    
    # Generate and print version table
    version_table = generate_version_table()
    print(version_table)
    
    # Save validation report
    report_path = f"reports/validation_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    Path("reports").mkdir(exist_ok=True)
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(report_text)
        f.write("\n\n")
        f.write(version_table)
    log_message(f"Validation report saved to {report_path}")
    
    # Summary
    if all_valid:
        log_message("✓ All validation checks passed!", "SUCCESS")
        sys.exit(0)
    else:
        log_message("✗ Some validation checks failed. Review the report above.", "ERROR")
        sys.exit(1)

if __name__ == "__main__":
    main()
