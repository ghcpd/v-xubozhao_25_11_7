import importlib.util
import sys
import importlib
from pathlib import Path
import tempfile
import json


def load_module_from_path(name, path):
    spec = importlib.util.spec_from_file_location(name, str(path))
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def test_audit_suggests_upgrades(monkeypatch):
    repo_root = Path(__file__).resolve().parents[1]
    module_path = repo_root / "scripts" / "audit_and_upgrade.py"
    module = load_module_from_path('audit_and_upgrade', module_path)

    # Monkeypatch get_pypi_versions to avoid network access
    def fake_get_pypi_versions(pkg):
        from packaging.version import Version
        if pkg.lower() == 'requests':
            return [Version('2.24.0'), Version('2.25.0'), Version('2.26.0')]
        if pkg.lower() == 'numpy':
            return [Version('1.19.2'), Version('1.19.5'), Version('1.20.0')]
        return []

    monkeypatch.setattr(module, 'get_pypi_versions', fake_get_pypi_versions)

    tmpdir = tempfile.TemporaryDirectory()
    req_file = Path(tmpdir.name) / 'requirements.txt'
    out_file = Path(tmpdir.name) / 'suggested.txt'
    report_file = Path(tmpdir.name) / 'diff.json'

    req_file.write_text('requests==2.24.0\nnumpy==1.19.2\n')

    sys_argv = sys.argv
    try:
        sys.argv = ['audit_and_upgrade.py', '--requirements', str(req_file), '--output', str(out_file), '--report', str(report_file)]
        module.main()
    finally:
        sys.argv = sys_argv

    assert out_file.exists()
    out_text = out_file.read_text()
    assert 'requests==2.26.0' in out_text
    assert 'numpy==1.19.5' in out_text or 'numpy==1.20.0' in out_text
    rep = json.loads(report_file.read_text())
    assert any(d['package'] == 'requests' for d in rep.get('diffs', []))
