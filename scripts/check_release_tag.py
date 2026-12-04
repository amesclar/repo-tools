"""Fail when the tag being released is not the tag the READMEs name.

The READMEs say which tag a consumer should pin, and the release step bumps them before the tag exists.
That step was skipped twice (`jira-agent-v0.1.1` shipped while the READMEs still named `v0.1.0`), so the
release now checks it instead of relying on the checklist:

    python3 scripts/check_release_tag.py jira-agent-v0.1.3   # a tag push: that tag must be the one named
    python3 scripts/check_release_tag.py                     # a branch: the READMEs must agree with each other
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TAG = r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*-v\d+\.\d+\.\d+"
ROW = re.compile(r"^\| *\[`(?P<tool>[a-z0-9_]+)`\]\((?P<directory>[a-z0-9_]+)/\)[^|]*\| *`(?P<tag>" + TAG + r")` *\|")
TAG_LINE = re.compile(r"^Tag: *`(?P<tag>" + TAG + r")`")


def lines(path: Path) -> list[str]:
    return path.read_text(encoding="utf-8").splitlines()


def in_root(tool: str) -> str:
    """The tag on the root README's Tools row for `tool`, or "" when there is no such row."""
    for line in lines(ROOT / "README.md"):
        found = ROW.match(line)
        if found and found.group("tool") == tool:
            return found.group("tag")
    return ""


def in_tool(directory: str) -> str:
    """The tag on the `Tag:` line of `<directory>/README.md`, or "" when it has none."""
    readme = ROOT / directory / "README.md"
    if not readme.is_file():
        return ""
    for line in lines(readme):
        found = TAG_LINE.match(line)
        if found:
            return found.group("tag")
    return ""


def tools() -> list[str]:
    """Every tool directory that declares a tag, in a stable order."""
    found = []
    for directory in sorted(ROOT.iterdir()):
        readme = directory / "README.md"
        if not (directory.is_dir() and readme.is_file()):
            continue
        if any(TAG_LINE.match(line) for line in lines(readme)):
            found.append(directory.name)
    return found


def check(tool: str, released: str) -> list[str]:
    declared = in_root(tool)
    own = in_tool(tool)
    where = f"{tool}/README.md"
    if released:
        problems = []
        if declared != released:
            problems.append(f"README.md pins {declared or 'no tag'} for {tool}, but {released} is being released")
        if own != released:
            problems.append(f"{where} names {own or 'no tag'}, but {released} is being released")
        return problems
    if not declared:
        return [f"README.md has no Tools row pinning a tag for {tool}"]
    if not own:
        return [f"{where} has no 'Tag: `{TAG}`' line"]
    if declared != own:
        return [f"README.md pins {declared} for {tool}, but {where} names {own}"]
    return []


def main(argv: list[str]) -> int:
    released = argv[1] if len(argv) > 1 else ""
    if released and not re.fullmatch(TAG, released):
        print(f"release-tag: {released!r} is not a tag name like jira-agent-v0.1.3", file=sys.stderr)
        return 1
    names = [released.rsplit("-v", 1)[0].replace("-", "_")] if released else tools()
    problems = [problem for name in names for problem in check(name, released)]
    if not problems:
        print(f"release-tag: OK ({released})" if released else "release-tag: OK")
        return 0
    for problem in problems:
        print(f"release-tag: {problem}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
