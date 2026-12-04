"""Fail a release whose tag the READMEs do not name, or whose commit is not on main.

The READMEs say which tag a consumer should pin, and the release step bumps them before the tag exists.
That step was skipped twice (`jira-agent-v0.1.1` shipped while the READMEs still named `v0.1.0`), so the
release now checks it instead of relying on the checklist:

    python3 scripts/check_release_tag.py jira-agent-v0.1.3 [<commit>]   # a tag push
    python3 scripts/check_release_tag.py                                # a branch or pull request

With a tag, that tag must be the one both READMEs name, and its commit must already be on main, so a tag
on a stray branch cannot ship. Without one, every tool in the Tools table must carry a `Tag:` line and the
two READMEs must agree with each other.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAIN = "origin/main"
TAG = r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*-v\d+\.\d+\.\d+"
ROW = re.compile(r"^\| *\[`(?P<tool>[a-z0-9_]+)`\]\((?P<directory>[a-z0-9_]+)/\)[^|]*\| *`(?P<tag>" + TAG + r")` *\|")
TAG_LINE = re.compile(r"^Tag: *`(?P<tag>" + TAG + r")`")


def lines(path: Path) -> list[str]:
    return path.read_text(encoding="utf-8").splitlines()


def registry() -> list[tuple[str, str]]:
    """`(tool, directory)` for every row of the root README's Tools table, in file order."""
    found = []
    for line in lines(ROOT / "README.md"):
        row = ROW.match(line)
        if row:
            found.append((row.group("tool"), row.group("directory")))
    return found


def in_root(tool: str) -> str:
    """The tag the root README pins for `tool`, or "" when no Tools row names it."""
    for line in lines(ROOT / "README.md"):
        row = ROW.match(line)
        if row and row.group("tool") == tool:
            return row.group("tag")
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


def git(*args: str) -> subprocess.CompletedProcess:
    """Run git here; every argument is a literal of this script's own."""
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=False)


def head() -> str:
    """The commit being released: the one this checkout is on."""
    done = git("rev-parse", "HEAD")
    return done.stdout.strip() if done.returncode == 0 else ""


def on_main(commit: str) -> str:
    """Return "" when `commit` is on main, or why that could not be confirmed."""
    if not commit:
        return f"no commit to check against {MAIN}"
    done = git("merge-base", "--is-ancestor", commit, MAIN)
    if done.returncode == 0:
        return ""
    if done.returncode == 1:
        return f"{commit} is not on {MAIN}: land the change on main, then tag that commit"
    detail = done.stderr.strip().splitlines()
    return f"cannot check {commit} against {MAIN}: {detail[-1] if detail else done.returncode}"


def check(tool: str, directory: str, released: str) -> list[str]:
    where = f"{directory}/README.md"
    if not (ROOT / directory / "README.md").is_file():
        return [f"{where} does not exist, so {tool} declares no tag"]
    declared = in_root(tool)
    own = in_tool(directory)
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
        return [f"{where} has no 'Tag: `{TAG}`' line, so it declares no tag"]
    if declared != own:
        return [f"README.md pins {declared} for {tool}, but {where} names {own}"]
    return []


def main(argv: list[str]) -> int:
    released = argv[1] if len(argv) > 1 else ""
    problems: list[str] = []
    if released:
        if not re.fullmatch(TAG, released):
            print(f"release-tag: {released!r} is not a tag name like jira-agent-v0.1.3", file=sys.stderr)
            return 1
        tool = released.rsplit("-v", 1)[0].replace("-", "_")
        problems += check(tool, tool, released)
        reason = on_main(argv[2] if len(argv) > 2 else head())
        if reason:
            problems.append(reason)
    else:
        tools = registry()
        if not tools:
            problems.append("README.md has no Tools table row, so there is no tool to check")
        for tool, directory in tools:
            problems += check(tool, directory, "")
    if not problems:
        print(f"release-tag: OK ({released})" if released else "release-tag: OK")
        return 0
    for problem in problems:
        print(f"release-tag: {problem}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
