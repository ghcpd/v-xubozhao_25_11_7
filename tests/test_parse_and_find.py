import json
import builtins
from pathlib import Path
import sys
import types

import pytest

from scripts import audit_and_upgrade as aa


def test_parse_requirements(tmp_path):
    p = tmp_path / 'requirements.txt'
    p.write_text('# comment\nrequests==2.18.4\nFlask==0.12.2\n')
    entries = aa.parse_requirements(str(p))
    assert isinstance(entries, list)
    names = [e['name'] for e in entries]
    assert 'requests' in names
    assert 'Flask' in names


def make_response(json_obj):
    class Dummy:
        status_code = 200
        def __init__(self, obj):
            self._obj = obj
        def json(self):
            return self._obj
    return Dummy(json_obj)


def test_find_safe_latest_prefers_wheel_and_compat(monkeypatch):
    # Create fake PyPI info
    info = {
        'releases': {
            '1.0.0': [{'packagetype': 'sdist', 'requires_python': '>=3.8'}],
            '1.0.1': [{'packagetype': 'bdist_wheel', 'requires_python': '>=3.8'}],
            '1.0.2': [{'packagetype': 'bdist_wheel', 'requires_python': '>=4.0'}],
            '2.0.0': [{'packagetype': 'bdist_wheel', 'requires_python': '>=3.8'}]
        },
        'info': {'version': '2.0.0'}
    }
    # Old version 1.0.0 - candidates 1.0.1 and 1.0.2 & 2.0.0. Same major is '1'
    latest = aa.find_safe_latest('1.0.0', list(info['releases'].keys()), info)
    # 1.0.2 has requires_python '>=4.0', not compatible with Python3.13, so prefer 1.0.1
    assert latest == '1.0.1'


def test_wheel_availability_and_compatibility(monkeypatch):
    info = {
        'releases': {
            '1.2.3': [
                {'packagetype': 'bdist_wheel', 'requires_python': '>=3.6'},
                {'packagetype': 'sdist'}
            ],
            '1.2.4': [
                {'packagetype': 'sdist', 'requires_python': '>=3.6'}
            ],
        }
    }
    assert aa.wheel_available_for_version(info, '1.2.3') is True
    assert aa.wheel_available_for_version(info, '1.2.4') is False
    assert aa.version_compatible_with_current_python(info, '1.2.3') is True
    assert aa.version_compatible_with_current_python(info, '1.2.4') is True
