"""Audit and suggest safe upgrades for a requirements.txt file.

This script reads `requirements.txt`, queries PyPI for the latest versions,
and suggests upgrades that keep the same major version where possible to
preserve backward compatibility. It writes `updated_requirements.txt` and
generates a JSON and text diff in `reports/`.
"""
import json
import re
import sys
from packaging.version import parse as parse_version
from urllib.request import urlopen

REQ_IN = 'requirements.txt'
REQ_OUT = 'updated_requirements.txt'
REQ_COMPAT = 'requirements_compat.txt'
REPORT_JSON = 'reports/dependency_diff.json'
REPORT_TXT = 'reports/dependency_diff.txt'

def parse_line(line):
    line = line.strip()
    if not line or line.startswith('#'):
        return None
    m = re.match(r"^([A-Za-z0-9_.-]+)(?:==([0-9a-zA-Z.+-]+))?", line)
    if not m:
        return None
    name = m.group(1)
    version = m.group(2)
    return name, version

def fetch_latest(name):
    # Query PyPI simple JSON API
    url = f'https://pypi.org/pypi/{name}/json'
    try:
        with urlopen(url, timeout=10) as resp:
            data = json.load(resp)
            return data['info']['version']
    except Exception:
        return None

def same_major_upgrade(current, latest):
    try:
        pc = parse_version(current)
        pl = parse_version(latest)
    except Exception:
        return None
    if pc.major == pl.major:
        # safe to upgrade to latest in same major
        return str(pl)
    # different major -> don't automatically jump; return latest minor/patch in same major if available
    target = None
    # naive: if latest major > current major, find the newest release with same major via PyPI would be needed.
    return None

def main():
    deps = []
    with open(REQ_IN, 'r', encoding='utf-8') as f:
        for line in f:
            p = parse_line(line)
            if p:
                deps.append({'name': p[0], 'version': p[1]})

    results = []
    # Use a map to dedupe package names (case-insensitive) and keep last occurrence from file
    dep_map = {}
    for d in deps:
        dep_map[d['name'].lower()] = {'name': d['name'], 'current': d['version']}

    # Query PyPI and decide suggestions
    for key, info in dep_map.items():
        name = info['name']
        cur = info['current']
        latest = fetch_latest(name)
        suggestion = None
        note = ''
        if cur is None:
            suggestion = latest
            note = 'no pinned version originally'
        elif latest is None:
            suggestion = None
            note = 'could not query PyPI'
        else:
            try:
                if parse_version(latest) > parse_version(cur):
                    same = same_major_upgrade(cur, latest)
                    if same:
                        suggestion = same
                        note = 'same-major upgrade'
                    else:
                        suggestion = None
                        note = f'newer major available (latest {latest})'
                else:
                    suggestion = None
                    note = 'up-to-date'
            except Exception:
                suggestion = None
                note = 'version-compare-failed'

        results.append({'name': name, 'current': cur, 'latest': latest, 'suggestion': suggestion, 'note': note})

    # Prepare deterministic, deduped updated requirements (use suggestion when present else current)
    updated_lines = []
    compat_lines = []
    for r in sorted(results, key=lambda x: x['name'].lower()):
        use_for_updated = r['suggestion'] if r['suggestion'] else r['current']
        if use_for_updated:
            updated_lines.append(f"{r['name']}=={use_for_updated}\n")
        else:
            updated_lines.append(f"{r['name']}\n")

        # compat picks the latest available where possible to produce an analyzable modern set
        use_for_compat = r['latest'] if r['latest'] else (r['suggestion'] if r['suggestion'] else r['current'])
        if use_for_compat:
            compat_lines.append(f"{r['name']}=={use_for_compat}\n")
        else:
            compat_lines.append(f"{r['name']}\n")

    # write updated requirements
    with open(REQ_OUT, 'w', encoding='utf-8') as f:
        f.writelines(updated_lines)
    with open(REQ_COMPAT, 'w', encoding='utf-8') as f:
        f.writelines(compat_lines)

    # prepare reports
    summary = {r['name']:{'old':r['current'],'new':r['suggestion'],'latest':r['latest'],'note':r['note']} for r in results}
    import os
    os.makedirs('reports', exist_ok=True)
    with open(REPORT_JSON, 'w', encoding='utf-8') as f:
        json.dump(summary, f, indent=2)
    with open(REPORT_TXT, 'w', encoding='utf-8') as f:
        for r in results:
            f.write(f"{r['name']}: {r['current']} -> {r['suggestion'] or r['current']}  latest={r['latest']}  note={r['note']}\n")

    print('Wrote', REQ_OUT, REPORT_JSON, REPORT_TXT)

if __name__ == '__main__':
    main()
