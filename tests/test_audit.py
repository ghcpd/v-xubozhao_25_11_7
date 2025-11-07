import json
from pathlib import Path


def test_dependency_diff_json_exists_and_has_requests():
    p = Path('reports/dependency_diff.json')
    assert p.exists(), f"Missing {p}"
    data = json.loads(p.read_text(encoding='utf-8'))
    # basic sanity check
    assert 'requests' in data, 'requests should be present in dependency diff'
    assert 'latest' in data['requests'], 'requests entry should include latest field'


def test_updated_requirements_contains_requests():
    p = Path('updated_requirements.txt')
    assert p.exists(), 'updated_requirements.txt must exist'
    txt = p.read_text(encoding='utf-8')
    assert 'requests' in txt.lower(), 'updated_requirements should reference requests'


def test_requirements_compat_generated_and_contains_numpy():
    p = Path('requirements_compat.txt')
    assert p.exists(), 'requirements_compat.txt must exist'
    txt = p.read_text(encoding='utf-8')
    assert 'numpy' in txt.lower(), 'compat requirements should include numpy (latest)'
