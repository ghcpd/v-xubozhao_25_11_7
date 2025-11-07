#!/usr/bin/env python3
"""Audit and suggest safe upgrades for requirements.txt

Usage: python scripts/audit_and_upgrade.py --requirements requirements.txt --output suggested.txt [--apply]

This script reads a requirements file, queries PyPI for releases, suggests safe upgrades (keeps same major version if possible), and writes a suggested requirements file and a JSON diff report.
"""

import argparse
import json
import logging
import os
import re
import sys
from packaging.version import Version, InvalidVersion, parse as parse_version
import requests


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


REQ_LINE_RE = re.compile(r"^\s*([A-Za-z0-9_.-]+)\s*==\s*([A-Za-z0-9_.+-]+)\s*$")
PYPI_URL = "https://pypi.org/pypi/{pkg}/json"


def parse_requirements(path):
    pkgs = []
    with open(path, "r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            m = REQ_LINE_RE.match(line)
            if m:
                pkgs.append((m.group(1), m.group(2)))
            else:
                # keep lines we can't parse as-is
                pkgs.append((line, None))
    return pkgs


def get_pypi_versions(pkg):
    url = PYPI_URL.format(pkg=pkg)
    try:
        r = requests.get(url, timeout=10)
        if r.status_code != 200:
            logger.warning("Failed to query pypi for %s: status=%s", pkg, r.status_code)
            return []
        data = r.json()
        releases = data.get('releases', {})
        versions = []
        for ver_str, release_info in releases.items():
            try:
                ver = parse_version(ver_str)
                versions.append(ver)
            except InvalidVersion:
                continue
        versions.sort()
        return versions
    except Exception as ex:
        logger.exception("Error querying pypi for %s: %s", pkg, ex)
        return []


def get_release_files(pkg, version_str):
    """Return the release files metadata from PyPI for a specific package version.

    Returns a list of file dicts (may be empty).
    """
    try:
        url = PYPI_URL.format(pkg=pkg) + f"/{version_str}/json"
        r = requests.get(url, timeout=10)
        if r.status_code != 200:
            logger.debug("No release JSON for %s==%s: status=%s", pkg, version_str, r.status_code)
            return []
        data = r.json()
        files = data.get('urls', [])
        return files
    except Exception as ex:
        logger.exception("Error fetching release files for %s==%s: %s", pkg, version_str, ex)
        return []


def has_wheel_for_release(pkg, version_str):
    """Return True if the specified release has at least one wheel available on PyPI."""
    files = get_release_files(pkg, version_str)
    if not files:
        return False
    for f in files:
        if f.get('packagetype') == 'bdist_wheel':
            return True
    return False


def select_safe_upgrade(current_ver_str, versions):
    try:
        current = parse_version(current_ver_str)
    except InvalidVersion:
        return None, 'invalid'

    # if there are no versions on PyPI, return None
    if not versions:
        return None, 'not-found'

    # If the latest has the same major version, choose the latest overall (within same major)
    latest = versions[-1]
    if getattr(current, 'major', None) is not None and getattr(latest, 'major', None) is not None:
        if current.major == latest.major:
            if latest > current:
                cand = str(latest)
                change_type = 'minor/patch'
                return cand, change_type
            return None, 'up-to-date'
        # prefer the latest with the same major as current
        same_major = [v for v in versions if getattr(v, 'major', None) == current.major]
        if same_major:
            candidate = same_major[-1]
            if candidate > current:
                return str(candidate), 'minor/patch'
            else:
                return None, 'up-to-date'
        else:
            # If no same-major versions, fallback to latest but mark as major
            if latest > current:
                return str(latest), 'major'
            return None, 'up-to-date'
    else:
        # can't determine major; pick latest
        if latest > current:
            return str(latest), 'unknown'
        return None, 'up-to-date'


def write_requirements(list_of_entries, path):
    with open(path, 'w', encoding='utf-8') as fh:
        for name, ver in list_of_entries:
            if ver is None:
                fh.write(name + '\n')
            else:
                fh.write(f"{name}=={ver}\n")


def main():
    parser = argparse.ArgumentParser(description="Audit and suggest safe requirement upgrades")
    parser.add_argument('--requirements', required=True, help='Path to requirements.txt')
    parser.add_argument('--output', default='suggested_requirements.txt', help='Output path for suggested requirements')
    parser.add_argument('--apply', action='store_true', help='Overwrite the original requirements file with suggested upgrades')
    parser.add_argument('--report', default='reports/diff.json', help='Path for diff JSON report')
    parser.add_argument('--log', default='logs/audit.log', help='Path to save logs')
    parser.add_argument('--force', action='store_true', help='Apply upgrades even if no wheel is available for the target version')

    args = parser.parse_args()

    os.makedirs(os.path.dirname(args.report) or '.', exist_ok=True)
    os.makedirs(os.path.dirname(args.log) or '.', exist_ok=True)

    fh = logging.FileHandler(args.log)
    fh.setLevel(logging.DEBUG)
    logger.addHandler(fh)

    pkgs = parse_requirements(args.requirements)
    suggested = []
    diffs = []

    for name, version in pkgs:
        if version is None:
            # passthrough
            suggested.append((name, None))
            continue
        logger.info('Checking %s==%s', name, version)
        versions = get_pypi_versions(name)
        candidate, change_type = select_safe_upgrade(version, versions)
        if candidate:
            # Check wheel availability for candidate
            has_wheel = has_wheel_for_release(name, candidate)
            if not has_wheel:
                # annotate as no-wheel and don't apply by default
                new_type = 'no-wheel'
                logger.warning('Candidate %s==%s has no wheel on PyPI (skipping apply unless --force)', name, candidate)
            else:
                new_type = change_type
            suggested.append((name, candidate))
            diffs.append({'package': name, 'old': version, 'new': candidate, 'type': new_type})
            logger.info('Suggest upgrade %s: %s -> %s (%s)', name, version, candidate, new_type)
        else:
            suggested.append((name, version))
            logger.info('No upgrade for %s (%s)', name, change_type)

    # Write suggested
    write_requirements(suggested, args.output)

    # Write report
    with open(args.report, 'w', encoding='utf-8') as rpt:
        json.dump({'diffs': diffs}, rpt, indent=2)

    # If apply, overwrite original - but skip candidates without wheels unless forced
    if args.apply and (args.output != args.requirements):
        import shutil
        # If any diffs are no-wheel and not --force, keep original version instead
        final_list = []
        for name, ver in suggested:
            # find diff entry
            diff_entry = next((d for d in diffs if d['package'] == name), None)
            if diff_entry and diff_entry.get('type') == 'no-wheel' and not args.force:
                logger.info('Skipping apply of %s==%s due to missing wheel (use --force to override)', name, diff_entry['new'])
                # revert to original
                orig = next((p for p in pkgs if p[0] == name), (name, ver))[1]
                final_list.append((name, orig))
            else:
                final_list.append((name, ver))
        write_requirements(final_list, args.requirements)
        logger.info('Applied suggested requirements to %s (skipping no-wheel candidates unless forced)', args.requirements)

    if diffs:
        print('\nDependency upgrades suggested:')
        for d in diffs:
            print(f" - {d['package']}: {d['old']} -> {d['new']} ({d['type']})")
    else:
        print('\nAll dependencies up-to-date or no safe upgrades found.')


if __name__ == '__main__':
    main()
