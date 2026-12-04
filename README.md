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
| `jira_agent` â€” file and update Jira issues as a service account | `jira-agent-v0.1.0` | [`jira_agent/`](jira_agent/) |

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
tags. There is no auto-update workflow, because this is code thatÜš]\ÈÈ[ˆ\ÜÝYH˜XÚÙ\‹‚‚ˆÈÈ™[X\Ú[™Â‚ŒKˆ[™HÚ[™ÙHÛˆXZ[˜Ú]]È\ÝË‚Œ‹ˆYÈ]^XÝÛÛ[Z]ˆÚ]YÈš\˜KXYÙ[]––K–ˆ	‰ˆÚ]\ÚÜšYÚ[ˆš\˜KXYÙ[]––K–˜‚ŒËˆ™]™\ˆ[Ý™HH™[X\ÙYYËˆÛÜœ™XÝHZ\ÝZÙHÚ]H™]È]ÚYË‚‚•YÈ˜[Y\È\™H™Yš^YÚ]HÛÛÛÈš\˜KXYÙ[]ŒŒ‹Œ[™H]\™HÞ[˜ËXÚXÚÜË]ŒŒKŒÈ›Ýœ™][™È™HHØ[YH™\œÚ[Û‹‚‚ˆÈÈÚXÚÜÂ‚˜™Ú]X‹ÝÛÜšÙ›ÝÜËÝ\Ýž[[[œÈ]\Ý›Üˆ]™\žHÛÛÛˆ]ÛˆËŽH[™ËŒL‹Ú]›È™]ÛÜšÈ[™›Â˜Ü™Y[X[ÎˆHÝZ]H[œÝÙ\œÈš\˜H›ÝYÚ“[ØÚÕ˜[œÜÜ‚‚˜˜\Úœ]ÛŒÈ[H™[ˆ™[ˆ	‰ˆ™[‹Øš[‹Ü\[œÝ[\ˆš\˜WØYÙ[Ü™\]Z\™[Y[ËY]‹‹™[‹Øš[‹Ü]Ûˆ[H]\Ýš\˜WØYÙ[\B˜