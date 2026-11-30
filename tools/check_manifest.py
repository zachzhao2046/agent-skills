#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Validate skills.json and the repositories it points at.

Checks:
  1. the manifest parses and every entry has the required shape
  2. names are unique kebab-case, repos are https github URLs
  3. each repo exists and advertises at least one branch
  4. a shallow clone puts SKILL.md at the repository root
  5. that SKILL.md's frontmatter `name` matches the manifest entry

Usage: python tools/check_manifest.py
Exit code 0 = everything valid, 1 = problems found, 2 = manifest missing.
"""

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MANIFEST = os.path.join(ROOT, "skills.json")

NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
REPO_RE = re.compile(r"^https://github\.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+(?:\.git)?$")


def fail(errors, message):
    print("FAIL: " + message)
    errors.append(message)


def run(args, timeout=120):
    return subprocess.run(args, capture_output=True, text=True, timeout=timeout)


def frontmatter_name(text):
    """Return the `name:` value from a leading YAML frontmatter block."""
    if not text.startswith("---"):
        return None
    parts = text.split("---", 2)
    if len(parts) < 3:
        return None
    for line in parts[1].splitlines():
        stripped = line.strip()
        if stripped.startswith("name:"):
            return stripped.split(":", 1)[1].strip().strip("\"'")
    return None


def validate_manifest(data, errors):
    skills = data.get("skills")
    if not isinstance(skills, list) or not skills:
        fail(errors, "skills.json must contain a non-empty 'skills' array")
        return []

    seen = set()
    valid = []
    for index, skill in enumerate(skills):
        where = "skills[%d]" % index
        if not isinstance(skill, dict):
            fail(errors, where + " is not an object")
            continue

        name = skill.get("name")
        if not isinstance(name, str) or not NAME_RE.match(name or ""):
            fail(errors, where + ".name must be unique kebab-case, got %r" % (name,))
            continue
        if name in seen:
            fail(errors, where + ".name duplicates another entry: " + name)
            continue
        seen.add(name)

        repo = skill.get("repo")
        if not isinstance(repo, str) or not REPO_RE.match(repo):
            fail(errors, where + ".repo must be an https://github.com/<owner>/<repo> URL")
            continue

        if not (skill.get("description") or "").strip():
            fail(errors, where + ".description must be non-empty")

        hosts = skill.get("hosts", [])
        if hosts and not isinstance(hosts, list):
            fail(errors, where + ".hosts must be a list when present")

        if skill.get("entry", "SKILL.md") != "SKILL.md":
            fail(errors, where + ".entry must be SKILL.md (installers expect it at the repo root)")

        valid.append((name, repo, skill.get("entry", "SKILL.md")))

    return valid


def check_repo(name, repo, entry, errors):
    heads = run(["git", "ls-remote", "--heads", repo])
    if heads.returncode != 0:
        fail(errors, "%s: repository not reachable (%s)" % (name, (heads.stderr or "").strip()[:200]))
        return
    if not (heads.stdout or "").strip():
        fail(errors, "%s: repository has no branches" % name)
        return

    tmp = tempfile.mkdtemp(prefix="skill-check-")
    dest = os.path.join(tmp, name)
    try:
        clone = run(["git", "clone", "--depth", "1", "--quiet", repo, dest])
        if clone.returncode != 0:
            fail(errors, "%s: shallow clone failed (%s)" % (name, (clone.stderr or "").strip()[:200]))
            return

        entry_path = os.path.join(dest, entry)
        if not os.path.isfile(entry_path):
            fail(errors, "%s: %s is missing at the repository root" % (name, entry))
            return

        with open(entry_path, encoding="utf-8-sig") as handle:
            text = handle.read()
        declared = frontmatter_name(text)
        if declared != name:
            fail(errors, "%s: %s declares name=%r, manifest says %r" % (name, entry, declared, name))
            return

        print("ok: %s -> %s" % (name, repo))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    if not os.path.isfile(MANIFEST):
        print("FAIL: skills.json not found at " + MANIFEST)
        return 2
    try:
        with open(MANIFEST, encoding="utf-8-sig") as handle:
            data = json.load(handle)
    except ValueError as exc:
        print("FAIL: skills.json is not valid JSON: %s" % exc)
        return 1

    errors = []
    valid = validate_manifest(data, errors)
    for name, repo, entry in valid:
        check_repo(name, repo, entry, errors)

    if errors:
        print("\n%d problem(s) found." % len(errors))
        return 1
    print("\nall %d skill(s) valid." % len(valid))
    return 0


if __name__ == "__main__":
    sys.exit(main())
