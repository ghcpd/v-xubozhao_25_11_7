#!/usr/bin/env python3
"""
Apply a best-effort mapping for safe upgrades for the sample requirements and produce a diff.
This script contains a curated mapping and is meant for demonstration; adjust versions for
your codebase if needed.
"""
from pathlib import Path
import json

REQ = Path('requirements.txt')
UPDATED = Path('requirements-updated.txt')
DIFFMD = Path('dependency_diff.md')
DIFFJSON = Path('dependency_diff.json')

mapping = {
    'pandas': '1.5.3',
    'numpy': '1.24.4',
    'requests': '2.32.5',
    'matplotlib': '3.7.2',
    'django': '3.2.20',
    'flask': '2.3.3',
    'pyyaml': '6.0',
    'urllib3': '2.5.0',
    'cryptography': '46.0.3',
    'boto3': '1.26.164'
}

orig = {}
for line in REQ.read_text().splitlines():
    l = line.strip()
    if not l or l.startswith('#'):
        continue
    if '==' in l:
        pkg, ver = l.split('==', 1)
        orig[pkg.lower()] = ver
    else:
        orig[l.lower()] = None

new_lines = []
diff = []
for pkg, ver in orig.items():
    suggested = mapping.get(pkg)
    if suggested and suggested != ver:
        new_lines.append(f'{pkg}=={suggested}')
        diff.append({'package': pkg, 'current': ver, 'suggested': suggested})
    else:
        new_lines.append(f'{pkg}=={ver}' if ver else pkg)

UPDATED.write_text('\n'.join(new_lines) + '\n')
DIFFJSON.write_text(json.dumps(diff, indent=2))

md = ['# Dependency version diff', '\n', 'Package | Current | Suggested', '\n', '---|---:|---']
for d in diff:
    md.append(f"{d['package']} | {d['current']} | {d['suggested']}")
DIFFMD.write_text('\n'.join(md) + '\n')

print('Applied suggested mapping -> requirements-updated.txt and dependency_diff.md written')