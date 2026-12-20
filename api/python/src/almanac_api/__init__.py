"""The almanac API's Python client.

The messages and the gRPC stub are generated from the API's protos, in the packages
``swimblocks.almanac.v1`` (the API) and ``aep.api`` (AEP's ``Operation``). This module adds
:func:`connect`, which opens a channel that sends an OpenID Connect ID token, and optionally
an end user, with every call. The token goes in both ``authorization`` and
``x-serverless-authorization``, for a service behind Cloud Run's IAM check.
"""

from collections.abc import Callable

import grpc
from swimblocks.almanac.v1.almanac_service_pb2_grpc import AlmanacServiceStub

__all__ = ["END_USER_METADATA_KEY", "AlmanacServiceStub", "connect"]

# The metadata key naming the end user a caller acts for.
END_USER_METADATA_KEY = "almanac-end-user"

# Where Cloud Run's own IAM check looks first. Given the token there, Cloud Run checks it and
# passes `authorization` on intact, so the service can verify the token's signature itself;
# with `authorization` alone, Cloud Run strips the signature.
SERVERLESS_AUTHORIZATION_METADATA_KEY = "x-serverless-authorization"


class _TokenAuth(grpc.AuthMetadataPlugin):
    def __init__(self, id_token: Callable[[], str], end_user: str | None) -> None:
        self._id_token = id_token
        self._end_user = end_user

    def __call__(
        self,
        context: grpc.AuthMetadataContext,
        callback: grpc.AuthMetadataPluginCallback,
    ) -> None:
        try:
            bearer = f"Bearer {self._id_token()}"
            metadata = [
                ("authorization", bearer),
                (SERVERLESS_AUTHORIZATION_METADATA_KEY, bearer),
            ]
            if self._end_user is not None:
                metadata.append((END_USER_METADATA_KEY, self._end_user))
        except Exception as error:  # passed to gRPC, which fails the call with it
            callback((), error)
            return
        callback(tuple(metadata), None)


def connect(
    target: str,
    id_token: Callable[[], str],
    *,
    end_user: str | None = None,
    channel_credentials: grpc.ChannelCredentials | None = None,
) -> tuple[grpc.Channel, AlmanacServiceStub]:
    """Opens a channel to the almanac service.

    Args:
        target: The service's address, ``host:port``.
        id_token: Called before each call; returns a current ID token from one of the
            service's trusted issuers. It should cache the token until it nears expiry.
        end_user: The end user the caller acts for, sent with each call when given.
        channel_credentials: The channel's credentials; TLS when not given.

    Returns:
        A ``(channel, stub)`` pair: the channel, to close when done, and an
        ``AlmanacServiceStub`` on it.
    """
    call_credentials = grpc.metadata_call_credentials(_TokenAuth(id_token, end_user))
    credentials = grpc.composite_channel_credentials(
        channel_credentials or grpc.ssl_channel_credentials(), call_credentials
    )
    channel = grpc.secure_channel(target, credentials)
    return channel, AlmanacServiceStub(channel)
