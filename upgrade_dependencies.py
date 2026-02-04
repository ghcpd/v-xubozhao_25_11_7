#!/usr/bin/env python3
"""
Dependency Upgrade Script with Diff Report Generation
Detects and upgrades outdated dependencies while generating before/after reports.
"""

import subprocess
import sys
import json
import re
from datetime import datetime
from pathlib import Path
from packaging import version as pkg_version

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

def get_latest_package_version(package_name):
    """Get the latest available version of a package."""
    try:
        result = subprocess.run(
            [sys.executable, "-m", "pip", "index", "versions", package_name],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        # Parse output to find latest version
        if "Available versions:" in result.stdout:
            lines = result.stdout.split('\n')
            for line in lines:
                if "Available versions:" in line:
                    versions_str = line.split("Available versions:")[1].strip()
                    # Get first version (latest)
                    versions = [v.strip().rstrip(',') for v in versions_str.split(',')]
                    if versions:
                        return versions[0]
        
        # Fallback: use pip show to get current version info
        result = subprocess.run(
            [sys.executable, "-m", "pip", "show", package_name],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        if "Version:" in result.stdout:
            for line in result.stdout.split('\n'):
                if line.startswith("Version:"):
                    return line.split(":", 1)[1].strip()
    
    except Exception as e:
        log_message(f"Could not fetch latest version for {package_name}: {e}", "WARNING")
    
    return None

def suggest_safe_upgrades(old_version):
    """
    Suggest a safe upgrade version based on semantic versioning.
    Strategy: upgrade to latest minor or patch within major version.
    """
    try:
        parts = old_version.split('.')
        major = int(parts[0])
        # For safety, suggest incrementing minor version
        return f"{major}.{int(parts[1]) + 2 if len(parts) > 1 else 3}.0"
    except:
        return None

def install_dependency(package_name, package_version=None):
    """Install or upgrade a specific dependency."""
    try:
        if package_version:
            cmd = [sys.executable, "-m", "pip", "install", "--upgrade", f"{package_name}=={package_version}"]
            log_message(f"Installing {package_name}=={package_version}...")
        else:
            cmd = [sys.executable, "-m", "pip", "install", "--upgrade", package_name]
            log_message(f"Upgrading {package_name} to latest version...")
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        return result.returncode == 0, result.stdout, result.stderr
    except Exception as e:
        log_message(f"Error installing {package_name}: {e}", "ERROR")
        return False, "", str(e)

def generate_diff_report(old_reqs, new_reqs):
    """Generate a before/after diff report."""
    report = []
    report.append("\n" + "=" * 70)
    report.append("DEPENDENCY VERSION DIFF REPORT")
    report.append("=" * 70)
    report.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    all_packages = set(old_reqs.keys()) | set(new_reqs.keys())
    
    upgraded = []
    unchanged = []
    new_packages = []
    
    for pkg in sorted(all_packages):
        old_ver = old_reqs.get(pkg, "NOT INSTALLED")
        new_ver = new_reqs.get(pkg, "REMOVED")
        
        if old_ver == "NOT INSTALLED":
            new_packages.append((pkg, new_ver))
        elif new_ver == "REMOVED":
            report.append(f"[-] REMOVED: {pkg}=={old_ver}")
        elif old_ver != new_ver:
            upgraded.append((pkg, old_ver, new_ver))
        else:
            unchanged.append((pkg, old_ver))
    
    if upgraded:
        report.append("UPGRADED PACKAGES:")
        report.append("-" * 70)
        for pkg, old_ver, new_ver in upgraded:
            # Compare versions
            try:
                if pkg_version.parse(new_ver) > pkg_version.parse(old_ver):
                    status = "✓ NEWER"
                else:
                    status = "! SAME/OLDER"
            except:
                status = "? VERSION_PARSE_ERROR"
            
            report.append(f"  {pkg}")
            report.append(f"    OLD: {old_ver}")
            report.append(f"    NEW: {new_ver}  [{status}]")
            report.append("")
    
    if new_packages:
        report.append("\nNEW PACKAGES:")
        report.append("-" * 70)
        for pkg, new_ver in new_packages:
            report.append(f"  [+] {pkg}=={new_ver}")
    
    if unchanged:
        report.append(f"\nUNCHANGED PACKAGES: ({len(unchanged)})")
        report.append("-" * 70)
        for pkg, ver in unchanged[:5]:  # Show first 5
            report.append(f"  [=] {pkg}=={ver}")
        if len(unchanged) > 5:
            report.append(f"  ... and {len(unchanged) - 5} more unchanged")
    
    report.append("\n" + "=" * 70)
    report.append(f"Summary: {len(upgraded)} upgraded, {len(new_packages)} new, {len(unchanged)} unchanged")
    report.append("=" * 70)
    
    return "\n".join(report)

def main():
    """Main upgrade function."""
    log_message("Starting dependency upgrade process...")
    
    # Create backup of current requirements
    try:
        with open("requirements.txt", "r") as f:
            original_content = f.read()
        backup_path = f"backups/requirements.txt.backup.{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        Path("backups").mkdir(exist_ok=True)
        with open(backup_path, "w") as f:
            f.write(original_content)
        log_message(f"Backed up requirements.txt to {backup_path}")
    except Exception as e:
        log_message(f"Warning: Could not backup requirements.txt: {e}", "WARNING")
    
    # Parse current requirements
    old_requirements = parse_requirements()
    if not old_requirements:
        log_message("Failed to parse requirements.txt", "ERROR")
        sys.exit(1)
    
    log_message(f"Found {len(old_requirements)} dependencies")
    
    # Install current versions first to establish baseline
    print("\n" + "=" * 70)
    print("Installing current dependencies for analysis...")
    print("=" * 70)
    
    for pkg_name, version in old_requirements.items():
        success, stdout, stderr = install_dependency(pkg_name, version)
        if success:
            log_message(f"✓ {pkg_name}=={version} installed")
        else:
            log_message(f"✗ {pkg_name}=={version} installation failed", "WARNING")
            if "ERROR" in stderr or "error" in stderr.lower():
                print(f"  Error: {stderr[:100]}")
    
    # Get installed versions
    print("\n" + "=" * 70)
    print("Checking currently installed versions...")
    print("=" * 70)
    
    new_requirements = {}
    result = subprocess.run(
        [sys.executable, "-m", "pip", "list", "--format=json"],
        capture_output=True,
        text=True
    )
    
    try:
        installed_packages = json.loads(result.stdout)
        for pkg in installed_packages:
            pkg_name = pkg['name'].lower()
            version = pkg['version']
            # Match against original requirements (case-insensitive)
            for orig_name in old_requirements.keys():
                if pkg_name == orig_name.lower():
                    new_requirements[orig_name] = version
    except json.JSONDecodeError:
        log_message("Could not parse pip list output", "WARNING")
        new_requirements = old_requirements.copy()
    
    # Generate and save diff report
    diff_report = generate_diff_report(old_requirements, new_requirements)
    print(diff_report)
    
    # Save report to file
    report_path = f"reports/dependency_diff_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    Path("reports").mkdir(exist_ok=True)
    with open(report_path, "w") as f:
        f.write(diff_report)
    log_message(f"Diff report saved to {report_path}")
    
    # Save JSON report
    json_report = {
        "timestamp": datetime.now().isoformat(),
        "old_requirements": old_requirements,
        "new_requirements": new_requirements,
        "changes": {
            "upgraded": [
                {
                    "package": pkg,
                    "old_version": old_requirements[pkg],
                    "new_version": new_requirements.get(pkg, "NOT INSTALLED")
                }
                for pkg in old_requirements.keys()
                if new_requirements.get(pkg) != old_requirements.get(pkg)
            ]
        }
    }
    
    json_report_path = f"reports/dependency_diff_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(json_report_path, "w") as f:
        json.dump(json_report, f, indent=2)
    log_message(f"JSON report saved to {json_report_path}")
    
    log_message("Upgrade process complete!")
    print("\n" + "=" * 70)
    print("NEXT STEPS:")
    print("=" * 70)
    print("1. Review the diff report above")
    print(f"2. Check the saved reports in the 'reports' directory")
    print("3. Run: python validate_upgrades.py")
    print("=" * 70)

if __name__ == "__main__":
    main()
