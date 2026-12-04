"""Fetch pages through the SwimBlocks fetch service (https://github.com/swimblocks/fetch-service).

Every page the almanac reads comes through the service, which fetches it as `SwimBlocksBot`:
signed, within robots.txt, politely spaced across all SwimBlocks tools, with conditional
requests and its own timeouts and retries. None of that is done here. This client calls the
service's HTTP/JSON API (`FetchResource`, `GetResourceFetch`, `GetResourceRevision`,
`ReadResourceContent`), and raises `FetchError` for a failed fetch or a failed call, without
retrying.

The service's URL is `FETCH_SERVICE_URL`. Calls carry a Google ID token from Application
Default Credentials: the job's service account on Cloud Run, or a developer's
`gcloud auth application-default login`. Either must be one of the service's callers.
"""

from __future__ import annotations

import os
import time
from collections.abc import Callable
from dataclasses import dataclass

import requests

SERVICE_URL_ENV = "FETCH_SERVICE_URL"

POLL_INTERVAL_SECONDS = 2.0  # between reads of a fetch that is still running
CALL_TIMEOUT_SECONDS = 60  # longer than the 10 s FetchResource waits for the site
READ_TIMEOUT_SECONDS = 300


class FetchError(Exception):
    """A fetch that failed, or a call to the fetch service that did."""


@dataclass(frozen=True)
class Page:
    """What one fetch saw: the site's answer, and the revision of the page it is."""

    uri: str
    status_code: int
    final_uri: str
    content_type: str
    content: bytes
    revision: str  # `resources/{resource}/revisions/{revision}`; changes when the page does
    changed: bool  # differs from the previous revision
    cache_status: str  # HIT (answered from the service's copy), REVALIDATED or MISS


class Client:
    """A fetch service client. `session` makes the HTTP calls; it carries the credentials."""

    def __init__(
        self,
        service_url: str,
        session: requests.Session,
        *,
        sleep: Callable[[float], None] = time.sleep,
    ):
        self._api = f"{service_url.rstrip('/')}/v1"
        self._session = session
        self._sleep = sleep

    def get(self, uri: str, *, max_age: int | None = None) -> Page:
        """Fetch `uri` and return what the site sent.

        With `max_age` (seconds), the service may answer from a copy that recent instead of
        asking the site. A page the site answered with any status, a 403 or 404 included, is
        a `Page`; a fetch that failed (unreachable, disallowed by robots.txt) raises.
        """
        body: dict[str, str] = {"uri": uri}
        if max_age is not None:
            body["max_age"] = f"{max_age}s"
        answer = self._call("POST", "resources:fetch", json=body)
        fetched, resource = answer["resource_fetch"], answer.get("resource")
        while fetched["state"] == "RUNNING":
            self._sleep(POLL_INTERVAL_SECONDS)
            fetched = self._call("GET", fetched["path"])
            # A polled fetch doesn't carry the resource, so the revision is read below.
            resource = None
        if fetched["state"] != "SUCCEEDED":
            failure = fetched.get("failure", {})
            reason = failure.get("reason", fetched["state"])
            raise FetchError(f"fetching {uri}: {reason}: {failure.get('detail', '')}")

        revision = fetched["revision"]
        # The resource is the page's current copy, which another caller's fetch may have
        # moved on since; the page is what this fetch saw.
        if resource is None or resource.get("revision_id") != revision.rsplit("/", 1)[-1]:
            resource = self._call("GET", revision)["resource"]
        return Page(
            uri=uri,
            status_code=int(resource.get("status_code", 0)),
            final_uri=resource.get("final_uri", uri),
            content_type=resource.get("content_type", ""),
            content=self._read(revision),
            revision=revision,
            changed=fetched.get("changed", False),
            cache_status=fetched.get("cache_status", ""),
        )

    def _call(self, method: str, path: str, **kwargs) -> dict:
        return self._request(method, path, timeout=CALL_TIMEOUT_SECONDS, **kwargs).json()

    def _read(self, revision: str) -> bytes:
        return self._request("GET", f"{revision}:read", timeout=READ_TIMEOUT_SECONDS).content

    def _request(self, method: str, path: str, **kwargs) -> requests.Response:
        call = self._session.post if method == "POST" else self._session.get
        try:
            response = call(f"{self._api}/{path}", **kwargs)
        except requests.RequestException as error:
            # Only the exception's type: its text carries the service's URL.
            raise FetchError(f"{method} {path}: {type(error).__name__}") from None
        if not response.ok:
            raise FetchError(f"{method} {path}: {response.status_code}{_problem(response)}")
        return response


def _problem(response: requests.Response) -> str:
    """The service's problem details, as ` TYPE: detail`; Cloud Run's own refusals have none."""
    try:
        problem = response.json()
    except requests.JSONDecodeError:
        return ""
    if not isinstance(problem, dict):
        return ""
    return f" {problem.get('type', '')}: {problem.get('detail', '')}"


class IdTokenAuth(requests.auth.AuthBase):
    """Adds a Google ID token for the service, from Application Default Credentials.

    A service account (the job's, on Cloud Run) gets a token for the service's URL. A person's
    login (`gcloud auth application-default login`) has its own ID token, as
    `gcloud auth print-identity-token` gives. Either lasts an hour and is refreshed here.
    """

    def __init__(self, service_url: str):
        import google.auth
        import google.auth.transport.requests
        import google.oauth2.credentials
        import google.oauth2.id_token

        self._request = google.auth.transport.requests.Request()
        credentials, _ = google.auth.default()
        if isinstance(credentials, google.oauth2.credentials.Credentials):
            self._credentials = credentials
            self._token = lambda: credentials.id_token
        else:
            self._credentials = google.oauth2.id_token.fetch_id_token_credentials(
                service_url, self._request
            )
            self._token = lambda: self._credentials.token

    def __call__(self, request: requests.PreparedRequest) -> requests.PreparedRequest:
        if not self._credentials.valid:
            self._credentials.refresh(self._request)
        request.headers["Authorization"] = f"Bearer {self._token()}"
        return request


def from_environment() -> Client:
    """A client for the service at `FETCH_SERVICE_URL`, calling as Application Default
    Credentials."""
    service_url = os.environ.get(SERVICE_URL_ENV)
    if not service_url:
        raise FetchError(
            f"{SERVICE_URL_ENV} is not set: every fetch goes through the fetch service "
            "(https://github.com/swimblocks/fetch-service)"
        )
    session = requests.Session()
    session.auth = IdTokenAuth(service_url)
    return Client(service_url, session)
