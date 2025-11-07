#!/usr/bin/env python3
"""
Audit dependencies, run pip-audit and safety, then suggest upgrades based on pip list --outdated.
Generates:
 - audit.log : raw output from pip-audit and safety
 - requirements-updated.txt : suggested upgrades with pinned latest versions
 - dependency_diff.md : human-readable diff
 - dependency_diff.json : machine-readable mapping
"""
import json
import subprocess
import sys
from pathlib import Path

REQ = Path('requirements.txt')
UPDATED = Path('requirements-updated.txt')
DIFFMD = Path('dependency_diff.md')
DIFFJSON = Path('dependency_diff.json')
AUDITLOG = Path('audit.log')

if not REQ.exists():
    print('No requirements.txt found, exiting')
    sys.exit(1)

# Read original requirements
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

# Run pip list --outdated
print('Checking for outdated packages with pip...')
out = subprocess.run([sys.executable, '-m', 'pip', 'list', '--outdated', '--format=json'], capture_output=True, text=True)
if out.returncode != 0:
    print('pip list failed:', out.stderr)
    sys.exit(out.returncode)

outdated = json.loads(out.stdout)
# Map package -> latest
latest_map = {}
for item in outdated:
    latest_map[item['name'].lower()] = item['latest_version']

# If pip didn't return outdated info for packages (many fail to build in some envs),
# fall back to `pip index versions` to query PyPI for availability
if not latest_map:
    for pkg in orig.keys():
        try:
            res = subprocess.run([sys.executable, '-m', 'pip', 'index', 'versions', pkg], capture_output=True, text=True)
            if res.returncode == 0 and 'Available versions:' in res.stdout:
                # parse comma-separated list after 'Available versions:'
                tail = res.stdout.split('Available versions:')[-1]
                versions = [v.strip() for v in tail.split(',') if v.strip()]
                if versions:
                    latest_map[pkg.lower()] = versions[0]
        except Exception:
            pass

# Also pick latest entries for items not in latest_map via outdated list
for item in outdated:
    latest_map[item['name'].lower()] = item['latest_version']

# Attempt pip-audit
print('Running pip-audit...')
pa = subprocess.run(['pip-audit', '--format', 'json'], capture_output=True, text=True)
# Attempt safety
print('Running safety check...')
sf = subprocess.run(['safety', 'check', '--json'], capture_output=True, text=True)

# Write audit logs
AUDITLOG.write_text('# pip-audit output\n\n' + pa.stdout + '\n\n# safety output\n\n' + sf.stdout)

# Create updated requirements (pin to latest if found)
lines = []
diff = []
for name, cur in orig.items():
    if name in latest_map:
        new = latest_map[name]
        lines.append(f'{name}=={new}')
        diff.append({'package': name, 'current': cur, 'suggested': new})
    else:
        lines.append(f'{name}=={cur}' if cur else name)

UPDATED.write_text('\n'.join(lines) + '\n')
DIFFJSON.write_text(json.dumps(diff, indent=2))

# Generate markdown report
md = ['# Dependency version diff\n', '\n', 'Package | Current | Suggested', '\n', '---|---:|---']
for d in diff:
    md.append(f"{d['package']} | {d['current'] or '-'} | {d['suggested']}")
DIFFMD.write_text('\n'.join(md) + '\n')

print('Report generated: requirements-updated.txt, dependency_diff.md, audit.log')
print('If you want to apply upgrades to requirements.txt, review dependency_diff.md and replace accordingly.')