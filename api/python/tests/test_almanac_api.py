from concurrent import futures

import grpc
import pytest
from google.protobuf import json_format
from google.type import date_pb2
from swimblocks.almanac.v1 import (
    activity_pb2,
    almanac_service_pb2,
    almanac_service_pb2_grpc,
    refresh_pb2,
    source_pb2,
)

import almanac_api


class _Servicer(almanac_service_pb2_grpc.AlmanacServiceServicer):
    # Echoes the call's metadata in display_name, as
    # "<authorization> / <x-serverless-authorization> for <end user>".
    def GetSource(self, request, context):
        metadata = dict(context.invocation_metadata())
        serverless = metadata.get(almanac_api.SERVERLESS_AUTHORIZATION_METADATA_KEY)
        end_user = metadata.get(almanac_api.END_USER_METADATA_KEY)
        return source_pb2.Source(
            path=request.path,
            display_name=f"{metadata['authorization']} / {serverless} for {end_user}",
        )


@pytest.fixture
def server_address():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=1))
    almanac_service_pb2_grpc.add_AlmanacServiceServicer_to_server(_Servicer(), server)
    port = server.add_secure_port("localhost:0", grpc.local_server_credentials())
    server.start()
    yield f"localhost:{port}"
    server.stop(None)


def test_connect_sends_token_and_end_user(server_address):
    channel, stub = almanac_api.connect(
        server_address,
        lambda: "token-1",
        end_user="anonymous",
        channel_credentials=grpc.local_channel_credentials(),
    )
    with channel:
        source = stub.GetSource(almanac_service_pb2.GetSourceRequest(path="sources/row"))
    assert source.path == "sources/row"
    assert source.display_name == "Bearer token-1 / Bearer token-1 for anonymous"


def test_connect_without_end_user_sends_token_only(server_address):
    channel, stub = almanac_api.connect(
        server_address,
        lambda: "token-2",
        channel_credentials=grpc.local_channel_credentials(),
    )
    with channel:
        source = stub.GetSource(almanac_service_pb2.GetSourceRequest(path="sources/row"))
    assert source.display_name == "Bearer token-2 / Bearer token-2 for None"


def test_snapshot_json_uses_proto_field_names():
    snapshot = refresh_pb2.Snapshot(
        activities=[
            activity_pb2.ActivityData(
                key="12345",
                name="Winter Invitational",
                kind=activity_pb2.ActivityData.MEET,
                start_date=date_pb2.Date(year=2027, month=2, day=12),
                course=activity_pb2.LCM,
                page_uri="https://example.org/meets",
            )
        ]
    )
    data = json_format.MessageToDict(snapshot, preserving_proto_field_name=True)
    assert data["activities"][0]["start_date"] == {"year": 2027, "month": 2, "day": 12}
    assert data["activities"][0]["kind"] == "MEET"
    assert json_format.ParseDict(data, refresh_pb2.Snapshot()) == snapshot
