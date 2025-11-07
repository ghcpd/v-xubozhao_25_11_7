import subprocess
import sys
from pathlib import Path
import tempfile


def run_validate(before_text: str, installed_text: str):
    tmpdir = tempfile.TemporaryDirectory()
    before_path = Path(tmpdir.name) / "before.txt"
    installed_path = Path(tmpdir.name) / "installed.txt"
    out_path = Path(tmpdir.name) / "out.txt"
    before_path.write_text(before_text)
    installed_path.write_text(installed_text)
    # Run the Python script
    res = subprocess.run([sys.executable, "tests/validate_versions.py", str(before_path), str(installed_path), str(out_path)], cwd=Path(__file__).resolve().parents[1], capture_output=True, text=True)
    return res, out_path


def test_validate_detects_difference():
    before = "pkgA==1.0.0\n"
    installed = "pkgA==1.0.1\n"
    res, out_path = run_validate(before, installed)
    assert res.returncode == 1
    # The script prints 'Differences detected' when there are diffs
    assert 'Differences detected' in res.stdout
    # If the script wrote an output file, it should contain the difference
    if out_path.exists():
        content = out_path.read_text()
        assert "pkgA: before=1.0.0 -> installed=1.0.1" in content



def test_validate_no_difference():
    before = "pkgA==1.0.0\n"
    installed = "pkgA==1.0.0\n"
    res, out_path = run_validate(before, installed)
    assert res.returncode == 0
    # The script prints 'No diffs' when there are no differences
    assert 'No diffs' in res.stdout

