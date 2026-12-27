#!/usr/bin/env python3
"""Bump the project version everywhere in one step.

    python tools/bump_version.py 2.1.0

Updates:
  * VERSION
  * __version__ in docker/longbox.py and windows/Longbox.pyw
  * the version badge in README.md
  * CHANGELOG.md: moves the notes under "## [Unreleased]" into a new dated
    "## [X.Y.Z] - YYYY-MM-DD" section, leaves a fresh empty Unreleased on top,
    and fixes the compare/release links at the bottom.

Refuses to run if the new version is not X.Y.Z, is not higher than the current
one, or if there is nothing under Unreleased (a release needs notes).
Nothing is written unless every step can succeed.

Set BUMP_ROOT to run against a scratch copy (used by the tests).
"""
import datetime
import os
import re
import sys
from pathlib import Path

ROOT = Path(os.environ.get("BUMP_ROOT") or Path(__file__).resolve().parent.parent)
SEMVER = re.compile(r"^\d+\.\d+\.\d+$")
SOURCES = ["docker/longbox.py", "windows/Longbox.pyw"]
VER_LINE = re.compile(r'^(__version__\s*=\s*")(\d+\.\d+\.\d+)(")', re.M)
BADGE = re.compile(r"(img\.shields\.io/badge/version-)(\d+\.\d+\.\d+)(-)")


def parse(v):
    return tuple(int(x) for x in v.split("."))


def fail(msg):
    print("bump_version: " + msg, file=sys.stderr)
    sys.exit(1)


def main(argv):
    if len(argv) != 2 or not SEMVER.match(argv[1]):
        print("usage: bump_version.py X.Y.Z", file=sys.stderr)
        return 2
    new = argv[1]
    current = (ROOT / "VERSION").read_text().strip()
    if not SEMVER.match(current):
        fail("VERSION file does not hold X.Y.Z")
    if parse(new) <= parse(current):
        fail("new version %s must be higher than current %s" % (new, current))

    pending = {}

    # source files
    for rel in SOURCES:
        p = ROOT / rel
        text = p.read_bytes().decode("utf-8")
        if len(VER_LINE.findall(text)) != 1:
            fail("expected exactly one __version__ line in " + rel)
        pending[p] = VER_LINE.sub(lambda m: m.group(1) + new + m.group(3), text)

    # README badge
    p = ROOT / "README.md"
    text = p.read_text(encoding="utf-8")
    if len(BADGE.findall(text)) != 1:
        fail("expected exactly one version badge in README.md")
    pending[p] = BADGE.sub(lambda m: m.group(1) + new + m.group(3), text)

    # changelog
    p = ROOT / "CHANGELOG.md"
    text = p.read_text(encoding="utf-8")
    lines = text.split("\n")
    try:
        u = next(i for i, l in enumerate(lines) if re.match(r"^##\s+\[Unreleased\]", l))
    except StopIteration:
        fail("CHANGELOG.md has no '## [Unreleased]' heading")
    end = next((i for i in range(u + 1, len(lines))
                if lines[i].startswith("## ") or re.match(r"^\[[^\]]+\]:\s", lines[i])),
               len(lines))
    notes = "\n".join(lines[u + 1:end]).strip()
    if not notes:
        fail("nothing under '## [Unreleased]' in CHANGELOG.md - add release notes first")
    today = datetime.date.today().isoformat()
    block = ["## [Unreleased]", "", "## [%s] - %s" % (new, today), "", notes, ""]
    lines[u:end] = block
    text = "\n".join(lines)

    # links at the bottom
    m = re.search(r"^\[Unreleased\]:\s*(\S+)/compare/v?[^\s.]+\.[^\s.]+\.[^\s.]+\.\.\.HEAD\s*$",
                  text, re.M)
    if not m:
        fail("could not find the [Unreleased] compare link at the bottom of CHANGELOG.md")
    base = m.group(1)
    old_link = re.search(r"^\[" + re.escape(current) + r"\]:", text, re.M)
    new_unrel = "[Unreleased]: %s/compare/v%s...HEAD" % (base, new)
    new_link = "[%s]: %s/compare/v%s...v%s" % (new, base, current, new)
    text = text[:m.start()] + new_unrel + "\n" + new_link + text[m.end():]
    if not old_link:
        fail("could not find the [%s] link at the bottom of CHANGELOG.md" % current)
    pending[p] = text if text.endswith("\n") else text + "\n"

    pending[ROOT / "VERSION"] = new + "\n"

    for path, content in pending.items():
        with open(path, "wb") as f:
            f.write(content.encode("utf-8"))
    print("Bumped %s -> %s in %d files:" % (current, new, len(pending)))
    for path in sorted(pending):
        print("  " + str(path.relative_to(ROOT)))
    print("Next: review the diff in GitHub Desktop, commit to main, push.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
