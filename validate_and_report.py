#!/usr/bin/env python3
import json
from pathlib import Path
OUT=Path('dependency_audit')
print('Dependency version diff report summary:')
if (OUT/'pip_audit.json').exists():
    data=json.load(open(OUT/'pip_audit.json'))
    # pip-audit output may be a list or a dict with 'dependencies'
    deps = []
    if isinstance(data, dict) and 'dependencies' in data:
        deps = data['dependencies']
    elif isinstance(data, list):
        deps = data
    if deps:
        print('pip-audit found issues (summary):')
        for item in deps:
            # item may be dict with name/version and vulnerabilities
            if isinstance(item, dict):
                name=item.get('name') or item.get('package')
                ver=item.get('version') or item.get('installed_version')
                vulns=item.get('vulns') or item.get('vulnerabilities') or []
                if vulns:
                    print('-', name, ver, '->', len(vulns), 'vuln(s)')
            else:
                print('-', item)
    else:
        print('pip-audit: no vulnerabilities found')
else:
    print('pip_audit.json not found')

# Print safety summary if available
safety=(OUT/'safety_report.txt')
if safety.exists():
    txt=safety.read_text()
    if 'No known' in txt or 'No known security vulnerabilities found' in txt:
        print('safety: no vulnerabilities found')
    else:
        print('safety report:')
        print(txt[:1000])

# Show simple version diff
if (OUT/'before_freeze.txt').exists() and (OUT/'after_freeze.txt').exists():
    b=open(OUT/'before_freeze.txt').read().splitlines()
    a=open(OUT/'after_freeze.txt').read().splitlines()
    old=dict(x.split('==') for x in b if '==' in x)
    new=dict(x.split('==') for x in a if '==' in x)
    print('\nVersion changes:')
    for pkg in sorted(set(old)|set(new)):
        ov=old.get(pkg)
        nv=new.get(pkg)
        if ov!=nv:
            print(f'{pkg}: {ov} -> {nv}')

print('\nDone')
