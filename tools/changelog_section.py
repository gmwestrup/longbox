#!/usr/bin/env python3
"""Print one version's section from CHANGELOG.md.

    python tools/changelog_section.py 2.0.0

Prints the notes under "## [2.0.0] - date" (without that heading line).
Exits with status 1 if the section is missing or empty, so CI and the release
workflow fail loudly instead of publishing empty release notes.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def section(text, version):
    lines = text.splitlines()
    head = re.compile(r"^##\s+\[" + re.escape(version) + r"\](\s|$)")
    start = None
    for i, line in enumerate(lines):
        if head.match(line):
            start = i + 1
            break
    if start is None:
        return None
    body = []
    for line in lines[start:]:
        if line.startswith("## ") or re.match(r"^\[[^\]]+\]:\s", line):
            break
        body.append(line)
    out = "\n".join(body).strip()
    return out or None


def main(argv):
    if len(argv) != 2 or not re.fullmatch(r"\d+\.\d+\.\d+", argv[1]):
        print("usage: changelog_section.py X.Y.Z", file=sys.stderr)
        return 2
    path = ROOT / "CHANGELOG.md"
    result = section(path.read_text(encoding="utf-8"), argv[1])
    if result is None:
        print("CHANGELOG.md has no (non-empty) section for %s" % argv[1], file=sys.stderr)
        return 1
    print(result)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
