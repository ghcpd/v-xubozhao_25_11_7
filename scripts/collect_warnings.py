#!/usr/bin/env python3
"""
Extract vulnerable package warnings from audit.log to compact warnings.log
"""
from pathlib import Path
import json

AUDIT = Path('audit.log')
WARN = Path('obsolete_warnings.log')

if not AUDIT.exists():
    print('audit.log not found. Run scripts/audit_and_upgrade.py first.')
    exit(1)

text = AUDIT.read_text()
# Try to find pip-audit JSON first
lines = []
pa_idx = text.find('# pip-audit output')
if pa_idx != -1:
    start = text.find('{', pa_idx)
    if start != -1:
        try:
            data = json.loads(text[start:])
            if data and 'dependencies' in data:
                for d in data['dependencies']:
                    if d.get('vulns'):
                        lines.append(f"{d['name']}=={d['version']}: {len(d['vulns'])} vulns")
        except Exception:
            pass

# Parse the safety JSON block from audit.log
s_idx = text.find('# safety output')
vulns = []
if s_idx != -1:
    # Parse the vulnerabilities array by searching string index and balancing brackets
    start_v = text.find('"vulnerabilities": [', s_idx)
    vulns = []
    if start_v != -1:
        arr_start = text.find('[', start_v)
        if arr_start != -1:
            # balanced find closing bracket
            depth = 0
            end_i = None
            i = arr_start
            while i < len(text):
                c = text[i]
                if c == '[':
                    depth += 1
                elif c == ']':
                    depth -= 1
                    if depth == 0:
                        end_i = i
                        break
                i += 1
            if end_i:
                arr_text = text[arr_start:end_i+1]
                try:
                    vulns = json.loads(arr_text)
                except Exception:
                    vulns = []
if vulns:
    lines.append('\n-- safety reported issues --')
    for v in vulns:
        pkg = v.get('package_name')
        ver = v.get('analyzed_version') or v.get('package_version')
        desc = v.get('advisory', v.get('description', ''))
        lines.append(f"{pkg}=={ver}: {desc}")

# Parse safety.json if available, otherwise run safety and save to file
try:
    sfile = Path('safety.json')
    if not sfile.exists():
        import subprocess
        subprocess.run('safety check --json > safety.json || true', shell=True)
    if sfile.exists():
        stext = sfile.read_text()
        idx2 = stext.find('{')
        if idx2 != -1:
            try:
                sfjson = json.loads(stext[idx2:])
                vulns = sfjson.get('vulnerabilities', [])
            except Exception:
                vulns = []
        else:
            vulns = []
    else:
        vulns = []
    if vulns:
        lines.append('\n-- safety reported issues --')
        for v in vulns:
            pkg = v.get('package_name')
            ver = v.get('package_version')
            desc = v.get('advisory', v.get('description', ''))
            lines.append(f"{pkg}=={ver}: {desc}")
except Exception:
    pass

WARN.write_text('\n'.join(lines))
print('Warnings written to', WARN)
