#!/usr/bin/env python3
"""
Generate a simple before/after version diff from two requirements files.
"""
import argparse
import re

RE_LINE = re.compile(r"^\s*([-_.a-zA-Z0-9]+)\s*==\s*([0-9a-zA-Z.]+)\s*")


def parse(reqfile):
    d = {}
    with open(reqfile, 'r', encoding='utf-8') as f:
        for ln in f:
            m = RE_LINE.match(ln.strip())
            if not m:
                continue
            d[m.group(1).lower()] = m.group(2)
    return d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--before', default='requirements.txt')
    ap.add_argument('--after', default='requirements-updated.txt')
    ap.add_argument('--out', default='version-diff.txt')
    args = ap.parse_args()

    b = parse(args.before)
    a = parse(args.after)

    lines = []
    lines.append('Package	Before	After')
    for pkg in sorted(set(b.keys()).union(set(a.keys()))):
        lines.append(f'{pkg}\t{b.get(pkg, "-")}\t{a.get(pkg, "-")}')

    with open(args.out, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))
    print('Wrote version diff to', args.out)

if __name__ == '__main__':
    main()
