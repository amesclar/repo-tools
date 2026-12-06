# repo-tools

Command-line tools shared by the repositories on the [ai-rules](https://github.com/amesclar/ai-rules) rule
set. One directory per tool, one tag per release of each, so a change to one tool never forces a bump in
another.

## What belongs here

> A tool enters only when at least two repositories need it, or the same file already exists in two.

A tool is one directory with its own manifest and its own gate: `jira_agent/` is Python, checked by
`pytest`, `ruff` and a 3.9 floor; a web tool is TypeScript with `package.json`, `tsconfig.json`, its own
`eslint.config.js` and `vitest.config.ts`, checked by the `web tools` job, which runs every directory that
carries a `package.json` — at the root for a tool that is only web, one level down for the web half of a
tool that has two — and needs no list kept in step.

Project-specific scripts stay in the repository that runs them. `gcp-provision.sh` and
`build-land-mask.py` are wind-map's, however reusable they look; the Jira write path is not.

## Tools

| Tool | Tag |
| :--- | :--- |
| [`jira_agent`](jira_agent/) — file and update Jira issues as a service account | `jira-agent-v0.1.2` |
| [`copyable_version`](copyable_version/) — show `v<version>` and copy the block a bug report needs | `copyable-version-v0.1.0` |
| [`feedback`](feedback/) — a feedback dialog and the endpoint that files it as a tracker issue | `feedback-v0.1.0` |

`scripts/rules.py` is **not** here on purpose: its version must equal `ai-rules`' `manifest.json` at the tag
a repository syncs, so the rules tag pins it. `scripts/check_release_tag.py` is not a tool: it is this
repository's own release check.

## Using a tool

Copy the file at a tag rather than installing a package. It is one file plus `httpx`, and a copy reviewed
in a pull request keeps the entry point obvious.

```bash
mkdir -p scripts
curl -fsSL -o scripts/jira_agent.py \
  https://raw.githubusercontent.com/amesclar/repo-tools/jira-agent-v0.1.2/jira_agent/jira_agent.py
```

Record the pin in `tools.lock` at the repository root:

```json
{
  "jira_agent": {
    "repo": "amesclar/repo-tools",
    "tag": "jira-agent-v0.1.2",
    "path": "jira_agent/jira_agent.py",
    "sha256": "<sha256 of the copy>"
  }
}
```

A CI step in the consumer refetches the tagged file and compares the hash, so an edit without a tag bump
fails review. Upgrading is a pull request of its own: bump the tag, refresh the hash, read the diff between
the two tags. There is no auto-update workflow, because this code writes to an issue tracker.

`copyable_version/` and `feedback/` are directories rather than one file: copy the directory at its tag
into the consuming app (`frontend/src/vendor/` for a React tool), and pin the tag the same way, with one
`tools.lock` entry per copied file.

## Releasing

1. Bump the tag in this README and in the tool's own README, then run `python3 scripts/check_release_tag.py`.
2. Land the change on `main` with its tests.
3. Tag that exact commit: `git tag <tool>-vX.Y.Z && git push origin <tool>-vX.Y.Z`.

The tag has to point at a commit that is already on `main`: the release check refuses a tag on a branch that
was never merged, so "tag it now, merge it later" fails instead of shipping code nobody reviewed on `main`.

Never move a released tag; correct a mistake with a new patch tag. The README names the current tag, so
bumping it is part of the release step, not a cleanup after it — and the tag push is gated on it.

## Releasing, checked

`scripts/check_release_tag.py` reads the tag this README pins for a tool and the tag that tool's own
README declares, and fails when they disagree. It runs twice:

- On a tag push (`.github/workflows/release-tag.yml`), given the tag being released and its commit: the
  tag must be the one both READMEs name, and `git merge-base --is-ancestor <commit> origin/main` must
  succeed, so neither the drift that made `jira-agent-v0.1.1` ship under a `v0.1.0` README nor a tag on an
  unmerged branch can get through.
- On `main` and on pull requests (the `README tag` job in `test.yml`), with no argument: every tool in the
  Tools table must have a `Tag:` line and the two READMEs must name the same tag, so a bump that edits one
  and forgets the other fails before a tag exists.

## Checks

`.github/workflows/test.yml` runs six jobs: `pytest` for `jira_agent` on Python 3.9 and 3.12 with no
network and no credentials, `pytest feedback` for the API half on 3.12, `ruff` for lint and formatting,
`README tag` for the tag the READMEs name, and `web tools` for every TypeScript directory: an exact-pin
install, lint, type-check and the tests with coverage.

The two Python tools have different floors on purpose. `jira_agent` is a script a consumer runs on their
own interpreter, so it is checked at 3.9; the feedback API is a service, and `fastapi` 0.165 needs 3.11, so
its floor is its dependencies' and its job runs on 3.12. That is a floor, not a skip: the suite runs, and
the 3.9 `ruff format` check still covers the file because the tree is formatted at the oldest version
anyone runs.

```bash
python3 -m venv .venv && .venv/bin/pip install -r jira_agent/requirements-dev.txt
.venv/bin/python -m pytest jira_agent -q
.venv/bin/ruff check .
.venv/bin/ruff format --check .
.venv/bin/ruff format --check --target-version py314 .
.venv/bin/pip install -r feedback/api/requirements-dev.txt
.venv/bin/python -m pytest feedback -q

for tool in copyable_version feedback/web; do
  npm --prefix "$tool" install --no-audit --no-fund && npm --prefix "$tool" run lint \
    && npm --prefix "$tool" run typecheck && npm --prefix "$tool" run test:coverage
done
```

The `--target-version py314` check is the one that mattered: from Python 3.14 (PEP 758) the parentheses in
`except (ValueError, AttributeError):` are optional, so a 3.14 formatter rewrites the line into syntax a
3.9 consumer cannot run. `jira-agent-v0.1.1` exists because wind-map's formatter did exactly that.
