import json
from pathlib import Path
import subprocess
import sys
import builtins

import pytest

from scripts import audit_and_upgrade as aa


def make_response(obj):
    class Dummy:
        status_code = 200
        def __init__(self, o):
            self._o = o
        def json(self):
            return self._o
    return Dummy(obj)


class DummyProc:
    def __init__(self, stdout='', stderr='', returncode=0):
        self.stdout = stdout
        self.stderr = stderr
        self.returncode = returncode


def test_integration_main(monkeypatch, tmp_path):
    # create a temp requirements file
    req_file = tmp_path / 'requirements.txt'
    req_file.write_text('mypkg==1.0.0\n')

    # Fake pypi response
    info = {
        'releases': {
            '1.0.0': [{'packagetype': 'sdist', 'requires_python': '>=3.8'}],
            '1.0.1': [{'packagetype': 'bdist_wheel', 'requires_python': '>=3.8'}],
        },
        'info': {'version': '1.0.1'}
    }

    def fake_get(url, timeout=10):
        return make_response(info)

    monkeypatch.setattr('requests.get', fake_get)

    # fake subprocess.run to avoid running pip-audit and safety
    def fake_run(cmd, capture_output=True, text=True):
        # return a DummyProc object with empty output
        return DummyProc(stdout='')

    monkeypatch.setattr('subprocess.run', fake_run)

    out_file = tmp_path / 'req-updated.txt'
    report_file = tmp_path / 'report.md'
    log_file = tmp_path / 'audit_log.txt'

    # Run main with our args
    monkeypatch.setattr('sys.argv', ['audit_and_upgrade.py', '--requirements', str(req_file), '--output', str(out_file), '--report', str(report_file), '--audit-logs', str(log_file)])

    aa.main()

    assert out_file.exists()
    content = out_file.read_text()
    assert 'mypkg==' in content
    # ensure we picked 1.0.1 (since wheel exists)
    assert '1.0.1' in content
    # report was written
    assert report_file.exists()

