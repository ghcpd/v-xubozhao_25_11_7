#!/usr/bin/env python3
"""
Validate that installed packages match the versions in requirements (-updated) and log mismatches.
"""
import json
import subprocess
import sys
from pathlib import Path

REQ = Path('requirements.txt')
UPDATED = Path('requirements-updated.txt')
LOG = Path('validate.log')

if not UPDATED.exists():
    print('No requirements-updated.txt found. Run audit script first.')
    sys.exit(1)

# Get installed packages
out = subprocess.run([sys.executable, '-m', 'pip', 'list', '--format=json'], capture_output=True, text=True)
installed = {p['name'].lower(): p['version'] for p in json.loads(out.stdout)}

expected = {}
for line in UPDATED.read_text().splitlines():
    l = line.strip()
    if not l or l.startswith('#'):
        continue
    if '==' in l:
        pkg, ver = l.split('==', 1)
        expected[pkg.lower()] = ver
    else:
        expected[l.lower()] = None

mismatches = []
for pkg, ver in expected.items():
    inst_ver = installed.get(pkg)
    if inst_ver is None:
        mismatches.append({'package': pkg, 'status': 'not installed', 'expected': ver})
    elif ver and inst_ver != ver:
        mismatches.append({'package': pkg, 'status': 'version mismatch', 'expected': ver, 'installed': inst_ver})

LOG.write_text(json.dumps(mismatches, indent=2))
print('Validation log written to', LOG)
if mismatches:
    print('Some packages mismatched. See validate.log for details')
else:
    print('All installed packages match requirements-updated.txt')