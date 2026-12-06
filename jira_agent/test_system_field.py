"""The System field is written from the create screen's own options, never from a stored id (SCRUM-705).

The service-account token cannot read the field metadata endpoints, so the option list comes from the
create metadata. These tests pin the behaviour the ticket asks for and one guard, that no request is made
to a field endpoint: a mocked metadata call that answers is not evidence that the real site answers.
"""

from __future__ import annotations

import json

import httpx
import pytest

import jira_agent

PROJECT = "SCRUM"
TASK_ID = "10003"
SYSTEM_FIELD = "customfield_10037"
# Deliberately not the id this site uses: a hardcoded 10059 would fail the first test.
WIND_MAP_ID = "555001"
AI_RULES_ID = "555002"


def _agent(calls: list, options: list, system_field: str | None = SYSTEM_FIELD):
    def handle(request: httpx.Request) -> httpx.Response:
        path = request.url.path.split("/ex/jira/test-cloud", 1)[-1]
        calls.append((request.method, path, json.loads(request.content) if request.content else {}))
        if request.method == "GET" and path == f"/rest/api/2/issue/createmeta/{PROJECT}/issuetypes":
            return httpx.Response(200, json={"values": [{"id": TASK_ID, "name": "Task"}]})
        if request.method == "GET" and path == f"/rest/api/2/issue/createmeta/{PROJECT}/issuetypes/{TASK_ID}":
            return httpx.Response(200, json={"fields": [{"fieldId": SYSTEM_FIELD, "allowedValues": options}]})
        if request.method == "POST" and path == "/rest/api/2/issue":
            return httpx.Response(201, json={"key": "SCRUM-999"})
        return httpx.Response(404, json={"errorMessages": ["not part of this test"]})

    return jira_agent.JiraAgent(
        token="test-token",
        base_url="https://example.atlassian.net",
        cloud="test-cloud",
        transport=httpx.MockTransport(handle),
        system_field=system_field,
    )


def _created(calls: list) -> dict:
    posts = [body for method, path, body in calls if (method, path) == ("POST", "/rest/api/2/issue")]
    assert len(posts) == 1, "exactly one ticket is filed"
    return posts[0]["fields"]


def test_create_writes_the_option_id_the_screen_offers():
    calls: list = []
    agent = _agent(calls, [{"id": WIND_MAP_ID, "value": "wind-map"}, {"id": AI_RULES_ID, "value": "ai-rules"}])

    created = agent.create(project=PROJECT, summary="A ticket", system="wind-map")

    assert created["key"] == "SCRUM-999"
    assert _created(calls)[SYSTEM_FIELD] == {"id": WIND_MAP_ID}


def test_the_name_matches_regardless_of_case_and_spacing():
    calls: list = []
    agent = _agent(calls, [{"id": WIND_MAP_ID, "value": "wind-map"}])

    agent.create(project=PROJECT, summary="A ticket", system=" Wind-Map ")

    assert _created(calls)[SYSTEM_FIELD] == {"id": WIND_MAP_ID}


def test_an_unknown_value_is_refused_with_the_options_listed():
    calls: list = []
    agent = _agent(calls, [{"id": WIND_MAP_ID, "value": "wind-map"}])

    with pytest.raises(jira_agent.AgentError, match=r"no System value 'no-such-repo'; available: wind-map"):
        agent.create(project=PROJECT, summary="A ticket", system="no-such-repo")

    assert [call for call in calls if call[0] == "POST"] == [], "no ticket is filed for an unknown value"


def test_a_system_value_without_the_field_variable_is_refused():
    calls: list = []
    agent = _agent(calls, [], system_field="")

    with pytest.raises(jira_agent.AgentError, match="JIRA_SYSTEM_FIELD is not set"):
        agent.create(project=PROJECT, summary="A ticket", system="wind-map")

    assert [call for call in calls if call[0] == "POST"] == []


def test_no_system_value_writes_no_field():
    calls: list = []
    agent = _agent(calls, [{"id": WIND_MAP_ID, "value": "wind-map"}])

    agent.create(project=PROJECT, summary="A ticket")

    assert SYSTEM_FIELD not in _created(calls)


def test_the_metadata_is_read_from_create_meta_and_never_from_a_field_endpoint():
    calls: list = []
    agent = _agent(calls, [{"id": WIND_MAP_ID, "value": "wind-map"}])

    agent.create(project=PROJECT, summary="A ticket", system="wind-map")

    assert [path for _method, path, _body in calls if path.startswith("/rest/api/2/field")] == []
