#!/usr/bin/env python3
"""
Test Execution Summary Report
Comprehensive overview of the dependency upgrade test run
"""

import json
from pathlib import Path
from datetime import datetime

def generate_summary_report():
    """Generate comprehensive test execution summary."""
    
    summary = []
    summary.append("\n" + "=" * 80)
    summary.append("DEPENDENCY UPGRADE TEST - EXECUTION SUMMARY REPORT")
    summary.append("=" * 80)
    summary.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    # Read original requirements
    summary.append("TEST CONFIGURATION")
    summary.append("-" * 80)
    try:
        with open("requirements.txt", "r") as f:
            lines = f.readlines()
        summary.append(f"Original requirements.txt contains {len([l for l in lines if l.strip() and not l.startswith('#')])} packages:")
        for line in lines:
            line = line.strip()
            if line and not line.startswith('#'):
                summary.append(f"  • {line}")
    except Exception as e:
        summary.append(f"Error reading requirements.txt: {e}")
    
    summary.append("")
    
    # Test execution results
    summary.append("TEST EXECUTION RESULTS")
    summary.append("-" * 80)
    
    # Check for backup
    backups = list(Path("backups").glob("*.backup.*"))
    if backups:
        summary.append(f"✓ Backup created: {backups[-1].name}")
    else:
        summary.append("✗ No backup found")
    
    # Check for reports
    diff_reports = list(Path("reports").glob("dependency_diff_*.txt"))
    if diff_reports:
        summary.append(f"✓ Diff report generated: {diff_reports[-1].name}")
        # Try to read summary from diff report
        try:
            with open(diff_reports[-1], "r", encoding="utf-8") as f:
                content = f.read()
                if "Summary:" in content:
                    summary_line = [l for l in content.split("\n") if "Summary:" in l]
                    if summary_line:
                        summary.append(f"  {summary_line[0].strip()}")
        except Exception as e:
            pass
    else:
        summary.append("✗ No diff report found")
    
    # Check for JSON report
    json_reports = list(Path("reports").glob("dependency_diff_*.json"))
    if json_reports:
        summary.append(f"✓ JSON report generated: {json_reports[-1].name}")
    else:
        summary.append("✗ No JSON report found")
    
    # Check for validation report
    val_reports = list(Path("reports").glob("validation_report_*.txt"))
    if val_reports:
        summary.append(f"✓ Validation report generated: {val_reports[-1].name}")
    else:
        summary.append("✗ No validation report found")
    
    summary.append("")
    
    # Key findings
    summary.append("KEY FINDINGS")
    summary.append("-" * 80)
    
    try:
        json_file = sorted(list(Path("reports").glob("dependency_diff_*.json")))[-1]
        with open(json_file, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        old_reqs = data.get("old_requirements", {})
        new_reqs = data.get("new_requirements", {})
        changes = data.get("changes", {})
        
        summary.append(f"Total packages in original requirements: {len(old_reqs)}")
        summary.append(f"Successfully installed/maintained: {len(new_reqs)}")
        summary.append(f"Failed to install: {len(old_reqs) - len(new_reqs)}")
        
        upgraded_list = changes.get("upgraded", [])
        summary.append(f"\nPackage changes detected: {len(upgraded_list)}")
        
        for change in upgraded_list[:5]:
            pkg = change.get("package", "?")
            old_ver = change.get("old_version", "?")
            new_ver = change.get("new_version", "?")
            summary.append(f"  • {pkg}: {old_ver} -> {new_ver}")
        
        if len(upgraded_list) > 5:
            summary.append(f"  ... and {len(upgraded_list) - 5} more changes")
    
    except Exception as e:
        summary.append(f"Error reading JSON report: {e}")
    
    summary.append("")
    
    # Warnings and issues
    summary.append("WARNINGS & ISSUES DETECTED")
    summary.append("-" * 80)
    
    try:
        val_file = sorted(list(Path("reports").glob("validation_report_*.txt")))[-1]
        with open(val_file, "r", encoding="utf-8") as f:
            content = f.read()
        
        if "NOT INSTALLED" in content:
            count = content.count("NOT INSTALLED")
            summary.append(f"⚠ {count} packages failed to install (dependency conflicts or build issues)")
        
        if "CONFLICTS DETECTED" in content or "Dependency conflicts" in content:
            summary.append("⚠ Dependency compatibility issues detected")
            # Extract conflicts
            lines = content.split("\n")
            for i, line in enumerate(lines):
                if "has requirement" in line:
                    summary.append(f"  - {line.strip()}")
        
        if "VALIDATION RESULT: ✗" in content:
            summary.append("⚠ Final validation failed - see validation report for details")
        elif "VALIDATION RESULT:" in content:
            for line in content.split("\n"):
                if "VALIDATION RESULT:" in line:
                    summary.append(f"✓ {line.strip()}")
    
    except Exception as e:
        summary.append(f"Error reading validation report: {e}")
    
    summary.append("")
    
    # Recommendations
    summary.append("RECOMMENDATIONS")
    summary.append("-" * 80)
    summary.append("1. Review the generated reports in the 'reports' directory:")
    summary.append("   - dependency_diff_*.txt: Detailed version changes")
    summary.append("   - dependency_diff_*.json: Machine-readable format")
    summary.append("   - validation_report_*.txt: Detailed validation results")
    summary.append("")
    summary.append("2. For packages that failed to install:")
    summary.append("   - These are very old versions with build dependencies no longer available")
    summary.append("   - Consider upgrading to more recent stable versions")
    summary.append("   - Run: pip install --upgrade pandas numpy matplotlib scipy")
    summary.append("")
    summary.append("3. To resolve dependency conflicts:")
    summary.append("   - Update packages to compatible versions")
    summary.append("   - Use: python -m pip install --upgrade -r requirements.txt")
    summary.append("   - Review pip check output for detailed conflicts")
    summary.append("")
    summary.append("4. For reproducible environments:")
    summary.append("   - Use the generated backup in the 'backups' directory")
    summary.append("   - Pin all transitive dependencies using pip freeze")
    summary.append("   - Run: pip freeze > requirements-locked.txt")
    
    summary.append("")
    summary.append("=" * 80)
    summary.append("FILES GENERATED")
    summary.append("=" * 80)
    
    # List all generated files
    for directory in ["reports", "logs", "backups"]:
        if Path(directory).exists():
            files = list(Path(directory).glob("*"))
            if files:
                summary.append(f"\n{directory.upper()}/ ({len(files)} files)")
                for f in sorted(files)[-5:]:  # Show last 5
                    size_kb = f.stat().st_size / 1024
                    summary.append(f"  • {f.name} ({size_kb:.1f} KB)")
                if len(files) > 5:
                    summary.append(f"  ... and {len(files) - 5} more files")
    
    summary.append("\n" + "=" * 80)
    summary.append("END OF REPORT")
    summary.append("=" * 80 + "\n")
    
    return "\n".join(summary)

def main():
    """Generate and save summary report."""
    report = generate_summary_report()
    print(report)
    
    # Save to file
    report_path = f"reports/EXECUTION_SUMMARY_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    Path("reports").mkdir(exist_ok=True)
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(report)
    
    print(f"\nSummary report saved to: {report_path}")

if __name__ == "__main__":
    main()
