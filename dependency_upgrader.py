#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Dependency Upgrader and Audit Tool
Scans dependencies, checks for security vulnerabilities, and suggests upgrades.
"""

import subprocess
import sys
import json
import re
import os
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Tuple, Optional

# Fix Windows console encoding for emojis
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except:
        pass


class DependencyUpgrader:
    def __init__(self, requirements_file: str = "requirements.txt"):
        self.requirements_file = Path(requirements_file)
        self.backup_file = Path(f"{requirements_file}.backup")
        self.report_file = Path("dependency_upgrade_report.txt")
        self.diff_file = Path("dependency_version_diff.txt")
        self.original_deps = {}
        self.upgraded_deps = {}
        self.vulnerabilities = []
        self.outdated_packages = []
        
    def load_requirements(self) -> Dict[str, str]:
        """Load current requirements from file."""
        deps = {}
        if not self.requirements_file.exists():
            print(f"❌ Requirements file {self.requirements_file} not found!")
            sys.exit(1)
            
        with open(self.requirements_file, 'r') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#'):
                    # Parse package==version
                    match = re.match(r'^([a-zA-Z0-9_-]+(?:\[[^\]]+\])?)==([^\s]+)', line)
                    if match:
                        package = match.group(1).lower()
                        version = match.group(2)
                        deps[package] = version
        return deps
    
    def backup_requirements(self):
        """Create backup of original requirements file."""
        if self.requirements_file.exists():
            import shutil
            shutil.copy(self.requirements_file, self.backup_file)
            print(f"📋 Backup created: {self.backup_file}")
    
    def check_security_vulnerabilities(self) -> List[Dict]:
        """Check for security vulnerabilities using pip-audit."""
        print("\n🔒 Checking for security vulnerabilities...")
        vulnerabilities = []
        
        try:
            result = subprocess.run(
                ['pip-audit', '--format', 'json', '--requirement', str(self.requirements_file)],
                capture_output=True,
                text=True,
                timeout=120
            )
            
            if result.returncode == 0:
                try:
                    audit_data = json.loads(result.stdout)
                    if 'vulnerabilities' in audit_data:
                        vulnerabilities = audit_data['vulnerabilities']
                except json.JSONDecodeError:
                    # Try parsing as text output
                    if result.stdout:
                        print("⚠️  pip-audit output (text):")
                        print(result.stdout)
            else:
                # pip-audit returns non-zero if vulnerabilities found
                try:
                    audit_data = json.loads(result.stdout)
                    if 'vulnerabilities' in audit_data:
                        vulnerabilities = audit_data['vulnerabilities']
                except:
                    if result.stderr:
                        print(f"⚠️  pip-audit warnings: {result.stderr}")
        except FileNotFoundError:
            print("⚠️  pip-audit not found. Install with: pip install pip-audit")
        except subprocess.TimeoutExpired:
            print("⚠️  pip-audit timed out")
        except Exception as e:
            print(f"⚠️  Error running pip-audit: {e}")
        
        return vulnerabilities
    
    def check_outdated_packages(self) -> List[Tuple[str, str, str]]:
        """Check for outdated packages."""
        print("\n📊 Checking for outdated packages...")
        outdated = []
        
        try:
            result = subprocess.run(
                ['pip', 'list', '--outdated', '--format=json'],
                capture_output=True,
                text=True,
                timeout=60
            )
            
            if result.returncode == 0:
                try:
                    packages = json.loads(result.stdout)
                    for pkg in packages:
                        name = pkg['name'].lower()
                        current = pkg['version']
                        latest = pkg['latest_version']
                        outdated.append((name, current, latest))
                except json.JSONDecodeError:
                    print("⚠️  Could not parse pip list output")
        except Exception as e:
            print(f"⚠️  Error checking outdated packages: {e}")
        
        return outdated
    
    def get_latest_compatible_version(self, package: str, current_version: str) -> Optional[str]:
        """Get latest compatible version for a package."""
        try:
            # Try to get latest version from PyPI
            result = subprocess.run(
                ['pip', 'index', 'versions', package],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            # Alternative: use pip install --dry-run
            result = subprocess.run(
                [sys.executable, '-m', 'pip', 'install', f'{package}==999.999.999'],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            # Parse error message for available versions
            if 'from versions:' in result.stderr:
                versions_line = [line for line in result.stderr.split('\n') if 'from versions:' in line][0]
                versions = re.findall(r'(\d+\.\d+\.\d+)', versions_line)
                if versions:
                    return versions[-1]  # Latest version
        except Exception:
            pass
        
        # Fallback: try pip show
        try:
            result = subprocess.run(
                ['pip', 'show', package],
                capture_output=True,
                text=True,
                timeout=30
            )
        except:
            pass
        
        return None
    
    def suggest_upgrades(self) -> Dict[str, str]:
        """Suggest safe upgrades for packages."""
        print("\n🔍 Analyzing packages for upgrade suggestions...")
        suggestions = {}
        outdated = self.check_outdated_packages()
        
        # Known safe upgrade paths (major version compatibility)
        safe_upgrades = {
            'pandas': '2.0.3',  # Latest 2.x (breaking changes from 1.x)
            'numpy': '1.24.3',  # Latest 1.x (2.x has breaking changes)
            'requests': '2.31.0',
            'matplotlib': '3.7.2',
            'django': '3.2.20',  # Latest 3.x LTS (4.x has breaking changes)
            'flask': '2.3.3',
            'pyyaml': '6.0.1',
            'urllib3': '2.0.7',
            'cryptography': '41.0.7',
            'boto3': '1.34.0',
        }
        
        for package, current_version in self.original_deps.items():
            # Normalize package name
            pkg_normalized = package.split('[')[0].lower()
            
            if pkg_normalized in safe_upgrades:
                suggestions[pkg_normalized] = safe_upgrades[pkg_normalized]
            else:
                # Try to find from outdated list
                for name, curr, latest in outdated:
                    if name == pkg_normalized:
                        suggestions[pkg_normalized] = latest
                        break
        
        return suggestions
    
    def generate_diff_report(self):
        """Generate before-and-after version diff report."""
        print("\n📝 Generating dependency version diff report...")
        
        with open(self.diff_file, 'w') as f:
            f.write("=" * 80 + "\n")
            f.write("DEPENDENCY VERSION UPGRADE DIFF REPORT\n")
            f.write("=" * 80 + "\n")
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Original file: {self.requirements_file}\n")
            f.write(f"Backup file: {self.backup_file}\n")
            f.write("=" * 80 + "\n\n")
            
            f.write("PACKAGE VERSION CHANGES:\n")
            f.write("-" * 80 + "\n")
            f.write(f"{'Package':<30} {'Old Version':<20} {'New Version':<20} {'Status':<10}\n")
            f.write("-" * 80 + "\n")
            
            all_packages = set(self.original_deps.keys()) | set(self.upgraded_deps.keys())
            
            for pkg in sorted(all_packages):
                old_ver = self.original_deps.get(pkg, 'N/A')
                new_ver = self.upgraded_deps.get(pkg, 'N/A')
                
                if old_ver != new_ver:
                    status = "UPGRADED" if new_ver != 'N/A' else "REMOVED"
                    f.write(f"{pkg:<30} {old_ver:<20} {new_ver:<20} {status:<10}\n")
                else:
                    f.write(f"{pkg:<30} {old_ver:<20} {new_ver:<20} {'UNCHANGED':<10}\n")
            
            f.write("\n" + "=" * 80 + "\n")
            f.write("SECURITY VULNERABILITIES FOUND:\n")
            f.write("-" * 80 + "\n")
            
            if self.vulnerabilities:
                for vuln in self.vulnerabilities:
                    f.write(f"Package: {vuln.get('name', 'Unknown')}\n")
                    f.write(f"  Vulnerability ID: {vuln.get('id', 'Unknown')}\n")
                    f.write(f"  Severity: {vuln.get('severity', 'Unknown')}\n")
                    f.write(f"  Description: {vuln.get('description', 'N/A')}\n")
                    f.write(f"  Fixed in: {vuln.get('fix_versions', 'N/A')}\n")
                    f.write("\n")
            else:
                f.write("No known vulnerabilities found.\n")
            
            f.write("\n" + "=" * 80 + "\n")
            f.write("OUTDATED PACKAGES DETECTED:\n")
            f.write("-" * 80 + "\n")
            
            if self.outdated_packages:
                for pkg, current, latest in self.outdated_packages:
                    f.write(f"{pkg}: {current} -> {latest}\n")
            else:
                f.write("No outdated packages detected.\n")
        
        print(f"✅ Diff report saved to: {self.diff_file}")
    
    def update_requirements(self, upgrades: Dict[str, str]):
        """Update requirements.txt with upgraded versions."""
        print("\n📝 Updating requirements.txt...")
        
        lines = []
        with open(self.requirements_file, 'r') as f:
            for line in f:
                original_line = line
                line = line.strip()
                
                if line and not line.startswith('#'):
                    match = re.match(r'^([a-zA-Z0-9_-]+(?:\[[^\]]+\])?)==([^\s]+)', line)
                    if match:
                        package = match.group(1)
                        pkg_normalized = package.split('[')[0].lower()
                        
                        if pkg_normalized in upgrades:
                            new_version = upgrades[pkg_normalized]
                            # Preserve original formatting and extras
                            new_line = f"{package}=={new_version}\n"
                            lines.append(new_line)
                            print(f"  ✓ {package}: {match.group(2)} -> {new_version}")
                            continue
                
                lines.append(original_line)
        
        with open(self.requirements_file, 'w') as f:
            f.writelines(lines)
        
        print(f"✅ Updated {self.requirements_file}")
    
    def run_full_audit(self):
        """Run complete dependency audit and upgrade process."""
        print("🚀 Starting dependency audit and upgrade process...")
        print("=" * 80)
        
        # Load original dependencies
        self.original_deps = self.load_requirements()
        print(f"\n📦 Found {len(self.original_deps)} dependencies in {self.requirements_file}")
        
        # Backup original file
        self.backup_requirements()
        
        # Check for security vulnerabilities
        self.vulnerabilities = self.check_security_vulnerabilities()
        if self.vulnerabilities:
            print(f"⚠️  Found {len(self.vulnerabilities)} security vulnerabilities!")
        else:
            print("✅ No security vulnerabilities found")
        
        # Check for outdated packages
        self.outdated_packages = self.check_outdated_packages()
        if self.outdated_packages:
            print(f"📊 Found {len(self.outdated_packages)} outdated packages")
        
        # Suggest upgrades
        upgrades = self.suggest_upgrades()
        if upgrades:
            print(f"\n💡 Suggested upgrades for {len(upgrades)} packages:")
            for pkg, new_ver in upgrades.items():
                old_ver = self.original_deps.get(pkg, 'N/A')
                print(f"  {pkg}: {old_ver} -> {new_ver}")
        
        # Update requirements
        if upgrades:
            self.update_requirements(upgrades)
            self.upgraded_deps = self.load_requirements()
        else:
            self.upgraded_deps = self.original_deps.copy()
        
        # Generate diff report
        self.generate_diff_report()
        
        # Generate summary report
        self.generate_summary_report()
        
        print("\n" + "=" * 80)
        print("✅ Dependency audit complete!")
        print(f"📄 Reports saved:")
        print(f"   - {self.diff_file}")
        print(f"   - {self.report_file}")
        print(f"📋 Backup saved: {self.backup_file}")
    
    def generate_summary_report(self):
        """Generate comprehensive summary report."""
        with open(self.report_file, 'w') as f:
            f.write("=" * 80 + "\n")
            f.write("DEPENDENCY UPGRADE SUMMARY REPORT\n")
            f.write("=" * 80 + "\n")
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            
            f.write("EXECUTIVE SUMMARY:\n")
            f.write("-" * 80 + "\n")
            f.write(f"Total dependencies analyzed: {len(self.original_deps)}\n")
            f.write(f"Packages upgraded: {sum(1 for k in self.original_deps if self.upgraded_deps.get(k) != self.original_deps.get(k))}\n")
            f.write(f"Security vulnerabilities found: {len(self.vulnerabilities)}\n")
            f.write(f"Outdated packages detected: {len(self.outdated_packages)}\n\n")
            
            f.write("DETAILED FINDINGS:\n")
            f.write("-" * 80 + "\n")
            f.write(f"\nSee {self.diff_file} for detailed version changes.\n")


def main():
    upgrader = DependencyUpgrader()
    upgrader.run_full_audit()


if __name__ == "__main__":
    main()

