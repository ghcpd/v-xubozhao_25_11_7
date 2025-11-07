#!/usr/bin/env python3
"""Validate that installed versions match expected or at least report differences.

Usage: python tests/validate_versions.py before_requirements.txt installed_freeze.txt output_diff.txt
"""
import sys
import re
from packaging.version import parse as parse_version

REQ_LINE_RE = re.compile(r"^\s*([A-Za-z0-9_.-]+)\s*==\s*([A-Za-z0-9_.+-]+)\s*$")
FREEZE_RE = re.compile(r"^\s*([A-Za-z0-9_.-]+)\s*==\s*([A-Za-z0-9_.+-]+)\s*$")


def parse_map(path, regex):
    m = {}
    with open(path, 'r', encoding='utf-8') as fh:
        for line in fh:
            ln=line.strip()
            if not ln or ln.startswith('#'):
                continue
            match = regex.match(ln)
            if match:
                m[match.group(1).lower()] = match.group(2)
    return m


def main():
    if len(sys.argv) != 4:
        print('Usage: validate_versions.py before_requirements.txt installed_freeze.txt output_diff.txt')
        sys.exit(2)
    before_path = sys.argv[1]
    freeze_path = sys.argv[2]
    out_path = sys.argv[3]

    before = parse_map(before_path, REQ_LINE_RE)
    installed = parse_map(freeze_path, FREEZE_RE)

    diffs = []
    for pkg, before_ver in before.items():
        inst_ver = installed.get(pkg)
        if not inst_ver:
            diffs.append((pkg, before_ver, None))
        elif inst_ver != before_ver:
            diffs.append((pkg, before_ver, inst_ver))

    with open(out_path, 'w', encoding='utf-8') as fh:
        if not diffs:
            fh.write('No diffs: all packages match the original versions.\n')
        else:
            fh.write('Differences between before requirements and installed packages:\n')
            for p, b, i in diffs:
                fh.write(f'{p}: before={b} -> installed={i}\n')

    if diffs:
        print('Differences detected, see', out_path)
        sys.exit(1)
    else:
        print('No diffs. Installed versions match before specifications.')
        sys.exit(0)

if __name__ == '__main__':
    main()
