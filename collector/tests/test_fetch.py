"""Tests for almanac_collector.fetch, against a fake fetch service instead of the network."""

import datetime

import google.auth
import google.oauth2.credentials
import google.oauth2.id_token
import pytest
import requests

from almanac_collector import fetch
from almanac_collector.fetch import Client, FetchError

SERVICE = "https://fetch-service.example"
URI = "https://www.swimming.ca/swim-meet/63273/"
RESOURCE = "resources/aaaaaaaaaaaaaaaaaaaaaaaaaa"
REVISION = f"{RESOURCE}/revisions/01rev"
FETCH = f"{RESOURCE}/fetches/01fetch"


def resource(revision_id="01rev", status_code=200):
    return {
        "path": RESOURCE,
        "uri": URI,
        "revision_id": revision_id,
        "status_code": status_code,
        "final_uri": URI,
        "content_type": "text/html; charset=utf-8",
    }


def resource_fetch(state="SUCCEEDED", **fields):
    out = {"path": FETCH, "uri": URI, "state": state}
    if state != "RUNNING":
        out |= {"revision": REVISION, "cache_status": "MISS", "changed": True}
    return out | fields


class FakeResponse:
    def __init__(self, status_code=200, body=None, content=b""):
        self.status_code = status_code
        self._body = body
        self.content = content

    @property
    def ok(self):
        return self.status_code < 400

    def json(self):
        if self._body is None:
            raise requests.JSONDecodeError("no JSON", "", 0)
        return self._body


class FakeSession:
    """Answers each (method, path) with the next of its queued responses, and records calls."""

    def __init__(self, routes):
        self.routes = {key: list(answers) for key, answers in routes.items()}
        self.calls = []

    def _answer(self, method, url, **kwargs):
        assert url.startswith(f"{SERVICE}/v1/"), url
        path = url.removeprefix(f"{SERVICE}/v1/")
        self.calls.append((method, path, kwargs.get("json")))
        assert "timeout" in kwargs, "every call to the service has a timeout"
        answer = self.routes[(method, path)].pop(0)
        if isinstance(answer, Exception):
            raise answer
        return answer

    def post(self, url, **kwargs):
        return self._answer("POST", url, **kwargs)

    def get(self, url, **kwargs):
        return self._answer("GET", url, **kwargs)


def fake_service(routes):
    session = FakeSession(routes)
    sleeps = []
    return Client(SERVICE, session, sleep=sleeps.append), session, sleeps


def test_get_fetches_and_reads_the_revision():
    client, session, _ = fake_service(
        {
            ("POST", "resources:fetch"): [
                FakeResponse(body={"resource_fetch": resource_fetch(), "resource": resource()})
            ],
            ("GET", f"{REVISION}:read"): [FakeResponse(content=b"<html>meet</html>")],
        }
    )
    page = client.get(URI)
    assert page.uri == URI
    assert page.status_code == 200
    assert page.content == b"<html>meet</html>"
    assert page.content_type == "text/html; charset=utf-8"
    assert page.revision == REVISION
    assert page.changed is True
    assert page.cache_status == "MISS"
    assert session.calls[0] == ("POST", "resources:fetch", {"uri": URI})


def test_get_passes_max_age_as_a_duration():
    client, session, _ = fake_service(
        {
            ("POST", "resources:fetch"): [
                FakeResponse(body={"resource_fetch": resource_fetch(), "resource": resource()})
            ],
            ("GET", f"{REVISION}:read"): [FakeResponse(content=b"x")],
        }
    )
    client.get(URI, max_age=3600)
    assert session.calls[0][2] == {"uri": URI, "max_age": "3600s"}


def test_unchanged_page_reads_as_not_changed():
    # The service leaves zero-valued fields out: `changed` is missing when it is false.
    unchanged = resource_fetch(cache_status="HIT")
    del unchanged["changed"]
    client, _, _ = fake_service(
        {
            ("POST", "resources:fetch"): [
                FakeResponse(body={"resource_fetch": unchanged, "resource": resource()})
            ],
            ("GET", f"{REVISION}:read"): [FakeResponse(content=b"x")],
        }
    )
    page = client.get(URI)
    assert page.changed is False
    assert page.cache_status == "HIT"


def test_site_error_status_is_a_page_not_an_error():
    client, _, _ = fake_service(
        {
            ("POST", "resources:fetch"): [
                FakeResponse(
                    body={"resource_fetch": resource_fetch(), "resource": resource(status_code=403)}
                )
            ],
            ("GET", f"{REVISION}:read"): [FakeResponse(content=b"Just a moment...")],
        }
    )
    page = client.get(URI)
    assert page.status_code == 403
    assert page.content == b"Just a moment..."


def test_running_fetch_is_followed_until_done():
    client, session, sleeps = fake_service(
        {
            ("POST", "resources:fetch"): [
                FakeResponse(body={"resource_fetch": resource_fetch("RUNNING")})
            ],
            ("GET", FETCH): [
                FakeResponse(body=resource_fetch("RUNNING")),
                FakeResponse(body=resource_fetch()),
            ],
            ("GET", REVISION): [FakeResponse(body={"path": REVISION, "resource": resource()})],
            ("GET", f"{REVISION}:read"): [FakeResponse(content=b"<html>meet</html>")],
        }
    )
    page = client.get(URI)
    assert page.status_code == 200
    assert page.content == b"<html>meet</html>"
    assert [call[:2] for call in session.calls] == [
        ("POST", "resources:fetch"),
        ("GET", FETCH),
        ("GET", FETCH),
        ("GET", REVISION),
        ("GET", f"{REVISION}:read"),
    ]
    assert sleeps == [2.0, 2.0]


def test_resource_newer_than_the_fetch_reads_the_fetchs_revision():
    # Another caller's fetch can move the resource on; the page is what this fetch saw.
    client, session, _ = fake_service(
        {
            ("POST", "resources:fetch"): [
                FakeResponse(
                    body={"resource_fetch": resource_fetch(), "resource": resource("01newer")}
                )
            ],
            ("GET", REVISION): [
                FakeResponse(body={"path": REVISION, "resource": resource(status_code=404)})
            ],
            ("GET", f"{REVISION}:read"): [FakeResponse(content=b"gone")],
        }
    )
    page = client.get(URI)
    assert page.status_code == 404
    assert ("GET", REVISION, None) in session.calls


def test_failed_fetch_raises_with_reason():
    failed = resource_fetch(
        "FAILED",
        failure={"reason": "ROBOTS_DISALLOWED", "detail": "robots.txt disallows it"},
    )
    del failed["revision"]
    client, _, _ = fake_service({("POST", "resources:fetch"): [FakeResponse(body={"resource_fetch": failed})]})
    with pytest.raises(FetchError, match=r"ROBOTS_DISALLOWED: robots.txt disallows it"):
        client.get(URI)


def test_service_error_raises_with_problem_details():
    problem = {"type": "RESOURCE_EXHAUSTED", "status": 429, "detail": "too many waiting"}
    client, _, _ = fake_service({("POST", "resources:fetch"): [FakeResponse(429, body=problem)]})
    with pytest.raises(FetchError, match=r"429 RESOURCE_EXHAUSTED: too many waiting"):
        client.get(URI)


def test_cloud_run_refusal_raises_without_problem_details():
    client, _, _ = fake_service({("POST", "resources:fetch"): [FakeResponse(403)]})
    with pytest.raises(FetchError, match=r"403"):
        client.get(URI)


def test_unreachable_service_raises_without_its_url():
    timeout = requests.ConnectTimeout(f"{SERVICE}/v1/resources:fetch timed out")
    client, _, _ = fake_service({("POST", "resources:fetch"): [timeout]})
    with pytest.raises(FetchError, match=r"ConnectTimeout") as error:
        client.get(URI)
    assert SERVICE not in str(error.value)


def test_from_environment_needs_the_service_url(monkeypatch):
    monkeypatch.delenv(fetch.SERVICE_URL_ENV, raising=False)
    with pytest.raises(FetchError, match=fetch.SERVICE_URL_ENV):
        fetch.from_environment()


def prepared():
    return requests.Request("GET", f"{SERVICE}/v1/x").prepare()


def test_id_token_of_a_persons_login(monkeypatch):
    later = datetime.datetime.now(datetime.UTC).replace(tzinfo=None) + datetime.timedelta(hours=1)
    login = google.oauth2.credentials.Credentials(token="access", id_token="person", expiry=later)
    monkeypatch.setattr(google.auth, "default", lambda: (login, None))
    request = fetch.IdTokenAuth(SERVICE)(prepared())
    assert request.headers["Authorization"] == "Bearer person"


def test_id_token_of_a_service_account_is_for_the_service(monkeypatch):
    class FakeCredentials:
        token = None
        valid = False

        def refresh(self, request):
            self.token, self.valid = "service-account", True

    audiences = []

    def fetch_id_token_credentials(audience, request):
        audiences.append(audience)
        return FakeCredentials()

    monkeypatch.setattr(google.auth, "default", lambda: (object(), None))
    monkeypatch.setattr(
        google.oauth2.id_token, "fetch_id_token_credentials", fetch_id_token_credentials
    )
    request = fetch.IdTokenAuth(SERVICE)(prepared())
    assert request.headers["Authorization"] == "Bearer service-account"
    assert audiences == [SERVICE]
