"""Connecting to the almanac API from the environment.

- `ALMANAC_API_URL`: where the API is served, such as `https://almanac.example.org`. The
  collector calls it over gRPC: `https://host[:port]` with TLS, port 443 by default;
  `http://host:port` without, for a service on the developer's own machine.
- `ALMANAC_API_AUDIENCE`: the audience of the OpenID Connect ID token the service expects;
  the API's URL when not set.
- `ALMANAC_ID_TOKEN`: an ID token to send as it is, from any issuer the service trusts. When
  it is not set, the token comes from Google Application Default Credentials: the job's
  service account on Cloud Run, or a developer's `gcloud auth application-default login`.
"""

from __future__ import annotations

import os
import threading
from collections.abc import Callable
from datetime import timedelta
from urllib.parse import urlsplit

import grpc
from swimblocks.almanac.v1.almanac_service_pb2_grpc import AlmanacServiceStub

import almanac_api

API_URL_ENV = "ALMANAC_API_URL"
AUDIENCE_ENV = "ALMANAC_API_AUDIENCE"
ID_TOKEN_ENV = "ALMANAC_ID_TOKEN"

# The deadline of each call the collector makes to the API, so a stalled service can't hold
# up a run.
RPC_TIMEOUT = timedelta(minutes=1)


class ConfigError(Exception):
    """The environment doesn't say how to reach the API."""


def grpc_target(url: str) -> tuple[str, bool]:
    """The gRPC target, `host:port`, for an API URL, and whether to use TLS."""
    parts = urlsplit(url)
    if parts.scheme not in ("https", "http") or not parts.hostname:
        raise ConfigError(f"{API_URL_ENV} must be an http or https URL")
    secure = parts.scheme == "https"
    port = parts.port or (443 if secure else 80)
    return f"{parts.hostname}:{port}", secure


def google_id_token(audience: str) -> Callable[[], str]:
    """ID tokens for `audience` from Google Application Default Credentials, refreshed
    before they expire."""
    import google.auth
    import google.auth.transport.requests
    import google.oauth2.credentials
    import google.oauth2.id_token

    request = google.auth.transport.requests.Request()
    credentials, _ = google.auth.default()
    lock = threading.Lock()
    if isinstance(credentials, google.oauth2.credentials.Credentials):
        # A person's login: its own ID token, whose audience is gcloud's client.
        def token() -> str:
            with lock:
                if not credentials.valid:
                    credentials.refresh(request)
                return credentials.id_token

        return token

    id_credentials = google.oauth2.id_token.fetch_id_token_credentials(audience, request)

    def service_account_token() -> str:
        with lock:
            if not id_credentials.valid:
                id_credentials.refresh(request)
            return id_credentials.token

    return service_account_token


def id_token_from_environment(audience: str) -> Callable[[], str]:
    """`ALMANAC_ID_TOKEN` when set, otherwise Google Application Default Credentials."""
    if token := os.environ.get(ID_TOKEN_ENV):
        return lambda: token
    return google_id_token(audience)


def connect_from_environment() -> tuple[grpc.Channel, AlmanacServiceStub]:
    """A channel and stub for the API that the environment names."""
    url = os.environ.get(API_URL_ENV)
    if not url:
        raise ConfigError(f"{API_URL_ENV} is not set")
    target, secure = grpc_target(url)
    audience = os.environ.get(AUDIENCE_ENV) or url
    credentials = None if secure else grpc.local_channel_credentials()
    return almanac_api.connect(
        target, id_token_from_environment(audience), channel_credentials=credentials
    )
