# repo-tools

Command-line tools shared by the repositories that follow the [ai-rules](https://github.com/amesclar/ai-rules)
rule set. One directory per tool, and each tool is released under its own tag, so a change to one never
forces a bump in another.

## What belongs here

> A tool enters only when at least two repositories need it, or the same file already exists in two.

Project-specific scripts stay in the repository that runs them. `gcp-provision.sh`, `docker-entrypoint.sh`
and `build-land-mask.py` are wind-map's, however reusable they look; the Jira write path is not, because
every repository files tickets.

## Tools

| Tool | Tag | Directory |
| :--- | :--- | :--- |
| `jira_agent` — file and update Jira issues as a service account | `jira-agent-v0.1.0` | [`jira_agent/`](jira_agent/) |

`scripts/rules.py` is **not** here on purpose. Its version has to equal `ai-rules`' `manifest.json` at the
tag a repository syncs, so it is pinned by that tag and gets its own decision.

## Using a tool

Copy the file at a tag into the repository, rather than installing a package: these are small, standard
library plus one dependency, and a copy that is reviewed in a pull request is what makes the console
entry point obvious.

```bash
mkdir -p scripts
curl -fsSL -o scripts/jira_agent.py \
  https://raw.githubusercontent.com/amesclar/repo-tools/jira-agent-v0.1.0/jira_agent/jira_agent.py
```

Record the pin in `tools.lock` at the repository root, so drift is visible in review:

```json
{
  "jira_agent": {
    "repo": "amesclar/repo-tools",
    "tag": "jira-agent-v0.1.0",
    "path": "jira_agent/jira_agent.py",
    "sha256": "<sha256 of the file you copied>"
  }
}
```

A one-line CI check keeps the copy honest:

```bash
tag=$(python -c 'import json; print(json.load(open("tools.lock"))["jira_agent"]["tag"])' 2>/dev/null)
curl -fsSL -o /tmp/jira_agent.py \
  "https://raw.githubusercontent.com/amesclar/repo-tools/$tag/jira_agent/jira_agent.py"
sha256sum -c <(printf '%s  /tmp/jira_agent.py\n' "$(sed -n 's/.*\"sha256\": \"\\(.*\\)\".*/\\1/p' tools.lock)")
```

Upgrading is a pull request of its own: bump the tag, refresh the hash, read the diff between the two
tags. There is no auto-update workflow, because this is code that writes to an issue tracker.

## Releasing

1. Land the change on `main` with its tests.
2. Tag that exact commit: `git tag jira-agent-vX.Y.Z && git push origin jira-agent-vX.Y.Z`.
3. Never move a released tag. Correct a mistake with a new patch tag.

Tag names are prefixed with the tool, so `jira-agent-v0.2.0` and a future `sync-checks-v0.1.0` do not
pretend to be the same version.

## Checks

`.github/workflows/test.yml` runs `pytest` for every tool on Python 3.9 and 3.12, with no network and no
credentials: the suite answers Jira through `httpx.MockTransport`.

```bash
python3 -m venv .venv && .venv/bin/pip install -r jira_agent/requirements-dev.txt
.venv/bin/python -m pytest jira_agent -q
```
