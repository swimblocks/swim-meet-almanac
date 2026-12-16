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
    """Finds the gRPC target for an API URL.

    Args:
        url: The API's URL, `https://host[:port]` or `http://host:port`.

    Returns:
        A `(target, secure)` pair: the target, `host:port`, with port 443 or 80 when the URL
        names none, and whether to use TLS.

    Raises:
        ConfigError: The URL is not an http or https URL with a host.
    """
    parts = urlsplit(url)
    if parts.scheme not in ("https", "http") or not parts.hostname:
        raise ConfigError(f"{API_URL_ENV} must be an http or https URL")
    secure = parts.scheme == "https"
    port = parts.port or (443 if secure else 80)
    return f"{parts.hostname}:{port}", secure


def google_id_token(audience: str) -> Callable[[], str]:
    """Makes ID tokens from Google Application Default Credentials.

    Args:
        audience: The audience the tokens are for. A person's own login (`gcloud auth
            application-default login`) can't choose one, so its tokens carry gcloud's.

    Returns:
        A function returning a current ID token, refreshed before it expires. It is safe to
        call from several threads.
    """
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
    """Chooses where the collector's ID tokens come from.

    Args:
        audience: The audience Application Default Credentials' tokens are for.

    Returns:
        A function returning a current ID token: `ALMANAC_ID_TOKEN` as it is when set,
        otherwise one from Google Application Default Credentials.
    """
    if token := os.environ.get(ID_TOKEN_ENV):
        return lambda: token
    return google_id_token(audience)


def connect_from_environment() -> tuple[grpc.Channel, AlmanacServiceStub]:
    """Connects to the API that the environment names (see the module docstring).

    Returns:
        A `(channel, stub)` pair: the channel, to close when done, and an
        `AlmanacServiceStub` on it.

    Raises:
        ConfigError: `ALMANAC_API_URL` is not set, or is not an http or https URL.
    """
    url = os.environ.get(API_URL_ENV)
    if not url:
        raise ConfigError(f"{API_URL_ENV} is not set")
    target, secure = grpc_target(url)
    audience = os.environ.get(AUDIENCE_ENV) or url
    credentials = None if secure else grpc.local_channel_credentials()
    return almanac_api.connect(
        target, id_token_from_environment(audience), channel_credentials=credentials
    )
