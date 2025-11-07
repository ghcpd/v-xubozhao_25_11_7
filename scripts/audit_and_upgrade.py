#!/usr/bin/env python3
"""
Audit and suggest safe upgrades for requirements.
- Reads requirements file
- Uses PyPI JSON API to find latest versions
- Proposes upgrades within same major version to preserve compatibility
- Produces updated requirements, report, and runs pip-audit/safety
"""
import argparse
import subprocess
import sys
import json
from packaging import version
from packaging.utils import canonicalize_name
from packaging.specifiers import SpecifierSet
import requests
import re
import platform

RE_LINE = re.compile(r"^\s*([-_.a-zA-Z0-9]+)\s*(==|>=|<=|~=|>|<)\s*([0-9a-zA-Z.]+)\s*(#.*)?$")


def parse_requirements(path):
    entries = []
    with open(path, 'r', encoding='utf-8') as f:
        for raw in f:
            line = raw.strip()
            if not line or line.startswith('#'):
                continue
            m = RE_LINE.match(line)
            if not m:
                # fallback: take full line as pkg without version
                name = line
                op = None
                ver = None
            else:
                name, op, ver, _ = m.groups()
            entries.append({'name': name, 'op': op, 'version': ver, 'line': line})
    return entries


def get_pypi_info(package):
    url = f"https://pypi.org/pypi/{package}/json"
    resp = requests.get(url, timeout=10)
    if resp.status_code != 200:
        return None
    return resp.json()


def wheel_available_for_version(info, v):
    """Return True if a bdist_wheel is available for the version for this platform and Python."""
    releases = info.get('releases', {}).get(v)
    if not releases:
        return False
    for r in releases:
        # prefer wheels
        if r.get('packagetype') == 'bdist_wheel':
            # Some wheels are universal or py3 versions, we'll accept them
            return True
    return False


def release_compatible_with_python(release):
    req = release.get('requires_python')
    if not req:
        # assume compatible if not specified
        return True
    try:
        spec = SpecifierSet(req)
        pyv = f"{sys.version_info.major}.{sys.version_info.minor}"
        if spec.contains(pyv):
            return True
        return False
    except Exception:
        return True


def version_compatible_with_current_python(info, v):
    releases = info.get('releases', {}).get(v)
    if not releases:
        return False
    for r in releases:
        if r.get('packagetype') == 'bdist_wheel':
            if release_compatible_with_python(r):
                return True
    # Fallback: if there's any sdist and its requires_python matches, still allow
    for r in releases:
        if r.get('packagetype') == 'sdist' and release_compatible_with_python(r):
            return True
    return False


def find_safe_latest(current, all_versions, info=None):
    try:
        curv = version.parse(current)
    except Exception:
        return None
    # only pick a newer version with same major
    candidates = []
    for v in all_versions:
        try:
            pv = version.parse(v)
        except Exception:
            continue
        if pv > curv and pv.release[0] == curv.release[0]:
            candidates.append(pv)
    if not candidates:
        return None
    # prefer versions that provide prebuilt wheels for the environment
    # Use the provided info (PyPI JSON) if available
    if info is not None:
        compatible_candidates = []
        for pv in candidates:
            if (wheel_available_for_version(info, str(pv)) and version_compatible_with_current_python(info, str(pv))):
                compatible_candidates.append(pv)
        if compatible_candidates:
            return str(sorted(compatible_candidates)[-1])
        # fallback to wheel-only candidates if compatibility isn't specified
        wheel_candidates = []
        for pv in candidates:
            if wheel_available_for_version(info, str(pv)):
                wheel_candidates.append(pv)
        if wheel_candidates:
            return str(sorted(wheel_candidates)[-1])
    # fallback to latest candidate even if no wheel
    return str(sorted(candidates)[-1])


def run_audit_tools(venv_activate=None):
    # Run pip-audit, safety and pip --outdated if available
    logs = []
    try:
        p = subprocess.run([sys.executable, '-m', 'pip_audit', '--progress', 'off'], capture_output=True, text=True)
        logs.append('=== pip-audit output ===')
        logs.append(p.stdout)
        logs.append(p.stderr)
    except Exception as e:
        logs.append('pip-audit unavailable: ' + str(e))

    try:
        p = subprocess.run(['safety', 'check', '--bare'], capture_output=True, text=True)
        logs.append('=== safety output ===')
        logs.append(p.stdout)
        logs.append(p.stderr)
    except Exception as e:
        logs.append('safety unavailable: ' + str(e))

    try:
        p = subprocess.run([sys.executable, '-m', 'pip', 'list', '--outdated', '--format=columns'], capture_output=True, text=True)
        logs.append('=== pip list --outdated ===')
        logs.append(p.stdout)
        logs.append(p.stderr)
    except Exception as e:
        logs.append('pip list unavailable: ' + str(e))

    return '\n'.join(logs)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--requirements', '-r', default='requirements.txt')
    ap.add_argument('--output', '-o', default='requirements-updated.txt')
    ap.add_argument('--report', default='report.md')
    ap.add_argument('--audit-logs', default='audit_logs.txt')
    args = ap.parse_args()

    entries = parse_requirements(args.requirements)

    report_lines = []
    report_lines.append('# Dependency Upgrade Report\n')
    report_lines.append('## Input requirements\n')
    with open(args.requirements, 'r', encoding='utf-8') as f:
        content = f.read()
        report_lines.append('~~~')
        report_lines.append(content)
        report_lines.append('~~~')

    updated_entries = []
    changes = []

    for e in entries:
        name = e['name']
        old_ver = e['version']
        if old_ver is None:
            updated_entries.append(e['line'])
            continue
        canonical = canonicalize_name(name)
        info = get_pypi_info(canonical)
        if not info:
            updated_entries.append(e['line'])
            changes.append((name, old_ver, None, 'PyPI unreachable'))
            continue
        all_versions = list(info['releases'].keys())
        safe_latest = find_safe_latest(old_ver, all_versions, info)
        if safe_latest:
            new_line = f"{name}=={safe_latest}"
            updated_entries.append(new_line)
            changes.append((name, old_ver, safe_latest, 'minor/patch upgrade'))
        else:
            # no same-major higher release; leave as-is, but include note with latest info
            latest = info.get('info', {}).get('version')
            updated_entries.append(e['line'])
            if latest and latest != old_ver:
                changes.append((name, old_ver, latest, 'major-release-only (breaking)'))
            else:
                changes.append((name, old_ver, None, 'no change'))

    # write updated requirements
    with open(args.output, 'w', encoding='utf-8') as f:
        for ln in updated_entries:
            f.write(ln + '\n')

    # Report: changes table
    report_lines.append('## Proposed dependency changes\n')
    report_lines.append('| Package | Old | New | Note |\n')
    report_lines.append('|---|---|---|---|\n')
    for name, old, new, note in changes:
        report_lines.append(f'| {name} | {old or "-"} | {new or "-"} | {note} |\n')

    # Run audit tools and append logs
    audits = run_audit_tools()
    with open(args.audit_logs, 'w', encoding='utf-8') as f:
        f.write(audits)

    report_lines.append('\n## Audit Logs\n')
    report_lines.append(audits)

    with open(args.report, 'w', encoding='utf-8') as f:
        f.writelines([l + '\n' if not l.endswith('\n') else l for l in report_lines])

    print('Wrote updated requirements to', args.output)
    print('Wrote report to', args.report)
    print('Wrote audit logs to', args.audit_logs)


if __name__ == '__main__':
    main()
