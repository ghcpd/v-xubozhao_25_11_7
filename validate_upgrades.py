#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Validation script to test upgraded dependencies.
Checks if upgraded packages can be imported and basic functionality works.
"""

import sys
import importlib
from pathlib import Path

# Fix Windows console encoding
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except:
        pass


def test_import(package_name: str, import_name: str = None) -> tuple[bool, str]:
    """Test if a package can be imported."""
    if import_name is None:
        import_name = package_name
    
    try:
        module = importlib.import_module(import_name)
        version = getattr(module, '__version__', 'unknown')
        return True, version
    except ImportError as e:
        return False, str(e)
    except Exception as e:
        return False, f"Error: {str(e)}"


def main():
    """Run validation tests for upgraded dependencies."""
    print("=" * 80)
    print("DEPENDENCY VALIDATION TEST")
    print("=" * 80)
    print()
    
    # Test packages from requirements.txt
    test_packages = [
        ('pandas', 'pandas'),
        ('numpy', 'numpy'),
        ('requests', 'requests'),
        ('matplotlib', 'matplotlib'),
        ('django', 'django'),
        ('flask', 'flask'),
        ('PyYAML', 'yaml'),
        ('urllib3', 'urllib3'),
        ('cryptography', 'cryptography'),
        ('boto3', 'boto3'),
    ]
    
    results = []
    passed = 0
    failed = 0
    
    print("Testing package imports...")
    print("-" * 80)
    
    for package_name, import_name in test_packages:
        success, info = test_import(package_name, import_name)
        status = "✅ PASS" if success else "❌ FAIL"
        results.append((package_name, status, info))
        
        if success:
            passed += 1
            print(f"{status} {package_name:20} (version: {info})")
        else:
            failed += 1
            print(f"{status} {package_name:20} - {info}")
    
    print()
    print("=" * 80)
    print("VALIDATION SUMMARY")
    print("=" * 80)
    print(f"Total packages tested: {len(test_packages)}")
    print(f"✅ Passed: {passed}")
    print(f"❌ Failed: {failed}")
    print()
    
    if failed == 0:
        print("✅ All packages validated successfully!")
        return 0
    else:
        print("⚠️  Some packages failed validation.")
        print("   This may indicate compatibility issues.")
        return 1


if __name__ == "__main__":
    sys.exit(main())

