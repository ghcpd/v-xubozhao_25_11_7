#!/usr/bin/env python3
"""
Validate installed package versions against provided requirements file and log results.
"""
import argparse
import subprocess
import sys
import re

RE_LINE = re.compile(r"^\s*([-_.a-zA-Z0-9]+)\s*==\s*([0-9a-zA-Z.]+)\s*")


def parse_requirements(path):
    items = []
    with open(path, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            m = RE_LINE.match(line)
            if not m:
                continue
            items.append((m.group(1), m.group(2)))
    return items


def get_installed_version(pkg):
    try:
        p = subprocess.run([sys.executable, '-m', 'pip', 'show', pkg], capture_output=True, text=True)
        if p.returncode != 0:
            return None
        for line in p.stdout.splitlines():
            if line.startswith('Version:'):
                return line.split(':', 1)[1].strip()
        return None
    except Exception:
        return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--requirements', '-r', default='requirements-updated.txt')
    ap.add_argument('--report', default='validation_report.txt')
    args = ap.parse_args()

    reqs = parse_requirements(args.requirements)
    lines = []
    lines.append('Validation Report')
    lines.append('=================')
    for pkg, expected in reqs:
        installed = get_installed_version(pkg)
        if installed is None:
            lines.append(f'{pkg}: MISSING (expected {expected})')
        elif installed != expected:
            lines.append(f'{pkg}: VERSION MISMATCH (expected {expected}, installed {installed})')
        else:
            lines.append(f'{pkg}: OK ({installed})')

    # also run pip-audit and safety to append the warnings
    try:
        p = subprocess.run([sys.executable, '-m', 'pip_audit', '--progress', 'off'], capture_output=True, text=True)
        lines.append('\n=== pip-audit ===')
        lines.append(p.stdout)
    except Exception as e:
        lines.append('pip-audit unavailable: ' + str(e))

    try:
        p = subprocess.run(['safety', 'check', '--bare'], capture_output=True, text=True)
        lines.append('\n=== safety ===')
        lines.append(p.stdout)
    except Exception as e:
        lines.append('safety unavailable: ' + str(e))

    with open(args.report, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))

    print('Wrote validation report to', args.report)


if __name__ == '__main__':
    main()
