# jira_agent

Files and updates Jira issues as the agent's own service account. The service account cannot sign in to
the Jira integration, and its scoped API token is only accepted by the platform gateway
(`https://api.atlassian.com/ex/jira/<cloudId>`), so this is the one write path for an agent that has to
comment, transition, attach or link.

Tag: `jira-agent-v0.1.3`. Copy it as `scripts/jira_agent.py` in the consuming repository; see the
[repository README](../README.md) for the pin.

## Configuration

Nothing site-specific is compiled in. Every value comes from the environment, and a missing one is
reported by name:

| Variable | Required | Meaning |
| :--- | :--- | :--- |
| `JIRA_BASE_URL` | yes | The site root, e.g. `https://acme.atlassian.net`. |
| `FREEBUFF_JIRA_KEY` | yes, unless `--key-variable` names another | The scoped API token. Never store it in a repository. |
| `JIRA_FEEDBACK_PROJECT` | for `create` without `--project` | Default project key. |
| `JIRA_ESTIMATE_FIELD` | for `--points` | The custom field `--points` writes, e.g. `customfield_12345`. |
| `JIRA_SYSTEM_FIELD` | for `--system` | The custom field `--system` writes, e.g. `customfield_10037`. |
| `JIRA_SYSTEM_VALUE` | no | The default System value for `create`, when one is wanted. |
| `JIRA_CLOUD_ID` | no | Skips the `/ _edge/tenant_info` lookup when the id is already known. |

Two bots are two tokens: `--key-variable KIRO_JIRA_KEY` writes as the other account (SCRUM-313). The
token is read from the environment and never printed, including in errors.

## Commands

```bash
python scripts/jira_agent.py myself
python scripts/jira_agent.py create --summary "..." --description-file - --points 2
python scripts/jira_agent.py create --summary "..." --system wind-map --points 1
python scripts/jira_agent.py comment SCRUM-123 --body "Merged."
python scripts/jira_agent.py transition SCRUM-123 --to Done --resolution Done
python scripts/jira_agent.py set SCRUM-123 --fields '{"customfield_12345": 1}'
python scripts/jira_agent.py attach SCRUM-123 --file shot.png
python scripts/jira_agent.py link --inward SCRUM-123 --outward SCRUM-124
```

`--description-file -` and `--body-file -` read standard input. Because the token normally lives in the
user's shell profile, a non-interactive agent shell runs this through `zsh -ic`.

## Behaviour worth keeping

- A rejection prints the status and the rejected field names, never Jira's response body (SCRUM-179).
- A network failure prints the exception type, never the token (SCRUM-535).
- `attach` reads the file once and reports an unreadable one against `--file`, not as a Jira error.
- `transition` sets the resolution afterwards, because a transition with no screen rejects it in the same
  request (SCRUM-142).
- `--system` reads the option list from the create metadata, not from the field endpoints, because those
  answer 401 for a scoped service-account token; an unknown value is refused with the options the screen
  does offer (SCRUM-705).

## Tests

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
.venv/bin/python -m pytest jira_agent -q
```

41 tests, no network: `httpx.MockTransport` answers every request, so the suite proves the payloads, the
gateway path, the bot identity and the error text without touching a real site.
