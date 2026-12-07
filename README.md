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
| [`jira_agent`](jira_agent/) — file and update Jira issues as a service account | `jira-agent-v0.1.3` |
| [`copyable_version`](copyable_version/) — show `v<version>` and copy the block a bug report needs | `copyable-version-v0.1.0` |
| [`feedback`](feedback/) — a feedback dialog and the endpoint that files it as a tracker issue | `feedback-v0.2.0` |

`scripts/rules.py` is **not** here on purpose: its version must equal `ai-rules`' `manifest.json` at the tag
a repository syncs, so the rules tag pins it. `scripts/check_release_tag.py` is not a tool: it is this
repository's own release check.
