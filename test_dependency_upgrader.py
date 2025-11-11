#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Pytest tests for dependency_upgrader.py
"""

import pytest
import tempfile
import shutil
from pathlib import Path
from dependency_upgrader import DependencyUpgrader


@pytest.fixture
def temp_dir():
    """Create a temporary directory for testing."""
    temp_path = Path(tempfile.mkdtemp())
    yield temp_path
    shutil.rmtree(temp_path)


@pytest.fixture
def sample_requirements(temp_dir):
    """Create a sample requirements.txt file."""
    req_file = temp_dir / "requirements.txt"
    req_file.write_text("""pandas==1.3.0
numpy==1.20.0
requests==2.24.0
matplotlib==3.3.0

# added test packages to create outdated and vulnerable dependencies
django==2.2.0
flask==1.1.1
PyYAML==3.13
urllib3==1.25.11
cryptography==2.8
boto3==1.14.0
""")
    return req_file


@pytest.fixture
def upgrader(temp_dir, sample_requirements):
    """Create a DependencyUpgrader instance with test requirements."""
    return DependencyUpgrader(str(sample_requirements))


class TestDependencyUpgrader:
    """Test cases for DependencyUpgrader class."""
    
    def test_load_requirements(self, upgrader):
        """Test loading requirements from file."""
        deps = upgrader.load_requirements()
        
        assert len(deps) == 10
        assert deps['pandas'] == '1.3.0'
        assert deps['numpy'] == '1.20.0'
        assert deps['requests'] == '2.24.0'
        assert deps['django'] == '2.2.0'
        assert deps['flask'] == '1.1.1'
    
    def test_load_requirements_with_comments(self, temp_dir):
        """Test loading requirements with comments and empty lines."""
        req_file = temp_dir / "requirements.txt"
        req_file.write_text("""# This is a comment
pandas==1.3.0
# Another comment

numpy==1.20.0
requests==2.24.0
""")
        upgrader = DependencyUpgrader(str(req_file))
        deps = upgrader.load_requirements()
        
        assert len(deps) == 3
        assert 'pandas' in deps
        assert 'numpy' in deps
        assert 'requests' in deps
    
    def test_backup_requirements(self, upgrader):
        """Test creating backup of requirements file."""
        upgrader.backup_requirements()
        
        assert upgrader.backup_file.exists()
        assert upgrader.backup_file.read_text() == upgrader.requirements_file.read_text()
    
    def test_backup_preserves_content(self, upgrader):
        """Test that backup preserves original content."""
        original_content = upgrader.requirements_file.read_text()
        upgrader.backup_requirements()
        
        backup_content = upgrader.backup_file.read_text()
        assert backup_content == original_content
    
    def test_suggest_upgrades(self, upgrader):
        """Test upgrade suggestions."""
        upgrader.original_deps = upgrader.load_requirements()
        upgrades = upgrader.suggest_upgrades()
        
        assert isinstance(upgrades, dict)
        assert len(upgrades) > 0
        
        # Check that suggested versions are different from original
        for pkg, new_version in upgrades.items():
            if pkg in upgrader.original_deps:
                old_version = upgrader.original_deps[pkg]
                assert new_version != old_version, f"{pkg} version unchanged"
    
    def test_suggest_upgrades_contains_expected_packages(self, upgrader):
        """Test that upgrade suggestions include expected packages."""
        upgrader.original_deps = upgrader.load_requirements()
        upgrades = upgrader.suggest_upgrades()
        
        # Check for known packages
        expected_packages = ['pandas', 'numpy', 'requests', 'django', 'flask']
        found_packages = [pkg for pkg in expected_packages if pkg in upgrades]
        assert len(found_packages) > 0, "No expected packages found in upgrades"
    
    def test_update_requirements(self, upgrader):
        """Test updating requirements file with new versions."""
        upgrader.original_deps = upgrader.load_requirements()
        
        # Create upgrade suggestions
        upgrades = {
            'pandas': '2.0.3',
            'numpy': '1.24.3',
            'requests': '2.31.0'
        }
        
        upgrader.update_requirements(upgrades)
        
        # Verify file was updated
        updated_deps = upgrader.load_requirements()
        assert updated_deps['pandas'] == '2.0.3'
        assert updated_deps['numpy'] == '1.24.3'
        assert updated_deps['requests'] == '2.31.0'
    
    def test_update_requirements_preserves_comments(self, upgrader):
        """Test that comments are preserved when updating."""
        original_content = upgrader.requirements_file.read_text()
        upgrader.original_deps = upgrader.load_requirements()
        
        upgrades = {'pandas': '2.0.3'}
        upgrader.update_requirements(upgrades)
        
        updated_content = upgrader.requirements_file.read_text()
        
        # Check that comments are still present
        assert '#' in updated_content
        assert 'added test packages' in updated_content.lower()
    
    def test_update_requirements_preserves_formatting(self, upgrader):
        """Test that file formatting is preserved."""
        upgrader.original_deps = upgrader.load_requirements()
        
        upgrades = {'pandas': '2.0.3'}
        upgrader.update_requirements(upgrades)
        
        updated_content = upgrader.requirements_file.read_text()
        
        # Check that line structure is preserved
        lines = updated_content.split('\n')
        assert any('pandas==2.0.3' in line for line in lines)
    
    def test_generate_diff_report(self, upgrader):
        """Test generating version diff report."""
        upgrader.original_deps = upgrader.load_requirements()
        upgrader.upgraded_deps = {
            'pandas': '2.0.3',
            'numpy': '1.24.3',
            'requests': '2.31.0'
        }
        upgrader.vulnerabilities = []
        upgrader.outdated_packages = []
        
        upgrader.generate_diff_report()
        
        assert upgrader.diff_file.exists()
        content = upgrader.diff_file.read_text()
        
        assert 'DEPENDENCY VERSION UPGRADE DIFF REPORT' in content
        assert 'pandas' in content
        assert '2.0.3' in content
    
    def test_generate_summary_report(self, upgrader):
        """Test generating summary report."""
        upgrader.original_deps = upgrader.load_requirements()
        upgrader.upgraded_deps = {
            'pandas': '2.0.3',
            'numpy': '1.24.3'
        }
        upgrader.vulnerabilities = []
        upgrader.outdated_packages = [('pandas', '1.3.0', '2.0.3')]
        
        upgrader.generate_summary_report()
        
        assert upgrader.report_file.exists()
        content = upgrader.report_file.read_text()
        
        assert 'DEPENDENCY UPGRADE SUMMARY REPORT' in content
        assert 'Total dependencies analyzed' in content
        assert 'Packages upgraded' in content
    
    def test_diff_report_shows_upgraded_packages(self, upgrader):
        """Test that diff report shows upgraded packages correctly."""
        upgrader.original_deps = {'pandas': '1.3.0', 'numpy': '1.20.0'}
        upgrader.upgraded_deps = {'pandas': '2.0.3', 'numpy': '1.20.0'}
        upgrader.vulnerabilities = []
        upgrader.outdated_packages = []
        
        upgrader.generate_diff_report()
        
        content = upgrader.diff_file.read_text()
        assert 'UPGRADED' in content
        assert 'UNCHANGED' in content
        assert 'pandas' in content
        assert '1.3.0' in content
        assert '2.0.3' in content
    
    def test_diff_report_includes_vulnerabilities(self, upgrader):
        """Test that diff report includes vulnerability information."""
        upgrader.original_deps = {'pandas': '1.3.0'}
        upgrader.upgraded_deps = {'pandas': '2.0.3'}
        upgrader.vulnerabilities = [
            {
                'name': 'pandas',
                'id': 'CVE-2023-12345',
                'severity': 'HIGH',
                'description': 'Test vulnerability',
                'fix_versions': ['2.0.0']
            }
        ]
        upgrader.outdated_packages = []
        
        upgrader.generate_diff_report()
        
        content = upgrader.diff_file.read_text()
        assert 'SECURITY VULNERABILITIES FOUND' in content
        assert 'CVE-2023-12345' in content
        assert 'HIGH' in content
    
    def test_diff_report_includes_outdated_packages(self, upgrader):
        """Test that diff report includes outdated packages list."""
        upgrader.original_deps = {'pandas': '1.3.0'}
        upgrader.upgraded_deps = {'pandas': '2.0.3'}
        upgrader.vulnerabilities = []
        upgrader.outdated_packages = [
            ('pandas', '1.3.0', '2.0.3'),
            ('numpy', '1.20.0', '1.24.3')
        ]
        
        upgrader.generate_diff_report()
        
        content = upgrader.diff_file.read_text()
        assert 'OUTDATED PACKAGES DETECTED' in content
        assert 'pandas' in content
        assert 'numpy' in content


class TestRequirementsParsing:
    """Test cases for requirements file parsing."""
    
    def test_parse_package_with_version(self, temp_dir):
        """Test parsing package with version."""
        req_file = temp_dir / "requirements.txt"
        req_file.write_text("pandas==1.3.0\n")
        
        upgrader = DependencyUpgrader(str(req_file))
        deps = upgrader.load_requirements()
        
        assert 'pandas' in deps
        assert deps['pandas'] == '1.3.0'
    
    def test_parse_multiple_packages(self, temp_dir):
        """Test parsing multiple packages."""
        req_file = temp_dir / "requirements.txt"
        req_file.write_text("""pandas==1.3.0
numpy==1.20.0
requests==2.24.0
""")
        
        upgrader = DependencyUpgrader(str(req_file))
        deps = upgrader.load_requirements()
        
        assert len(deps) == 3
        assert all(pkg in deps for pkg in ['pandas', 'numpy', 'requests'])
    
    def test_parse_ignores_comments(self, temp_dir):
        """Test that comments are ignored during parsing."""
        req_file = temp_dir / "requirements.txt"
        req_file.write_text("""# This is a comment
pandas==1.3.0
# Another comment
numpy==1.20.0
""")
        
        upgrader = DependencyUpgrader(str(req_file))
        deps = upgrader.load_requirements()
        
        assert len(deps) == 2
        assert 'pandas' in deps
        assert 'numpy' in deps
    
    def test_parse_ignores_empty_lines(self, temp_dir):
        """Test that empty lines are ignored."""
        req_file = temp_dir / "requirements.txt"
        req_file.write_text("""pandas==1.3.0

numpy==1.20.0

requests==2.24.0
""")
        
        upgrader = DependencyUpgrader(str(req_file))
        deps = upgrader.load_requirements()
        
        assert len(deps) == 3


class TestUpgradeLogic:
    """Test cases for upgrade suggestion logic."""
    
    def test_upgrade_suggestions_are_different(self, upgrader):
        """Test that upgrade suggestions differ from original versions."""
        upgrader.original_deps = upgrader.load_requirements()
        upgrades = upgrader.suggest_upgrades()
        
        for pkg, new_version in upgrades.items():
            if pkg in upgrader.original_deps:
                old_version = upgrader.original_deps[pkg]
                assert new_version != old_version
    
    def test_upgrade_suggestions_format(self, upgrader):
        """Test that upgrade suggestions are in correct format."""
        upgrader.original_deps = upgrader.load_requirements()
        upgrades = upgrader.suggest_upgrades()
        
        for pkg, version in upgrades.items():
            # Version should be in semantic version format (x.y.z)
            assert '.' in version
            parts = version.split('.')
            assert len(parts) >= 2
            assert all(part.isdigit() or part.isalnum() for part in parts)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

