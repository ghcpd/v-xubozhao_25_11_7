#!/usr/bin/env python3
"""Generate a markdown report from JSON diff produced by audit_and_upgrade.py
"""
import json
import sys

if len(sys.argv) < 2:
    print('Usage: generate_diff_report.py reports/diff_before_after.json')
    sys.exit(2)

inpath = sys.argv[1]
outpath = sys.argv[1].replace('.json', '.md')

with open(inpath, 'r', encoding='utf-8') as fh:
    data = json.load(fh)

diffs = data.get('diffs', [])

with open(outpath, 'w', encoding='utf-8') as out:
    out.write('# Dependency Upgrade Diff Report\n\n')
    if not diffs:
        out.write('No suggested upgrades or all dependencies up-to-date.\n')
    else:
        out.write('| Package | Old version | Suggested version | Change type |\n')
        out.write('|---|---|---|---|\n')
        for d in diffs:
            out.write(f"| {d['package']} | {d['old']} | {d['new']} | {d['type']} |\n")

print('Wrote', outpath)
