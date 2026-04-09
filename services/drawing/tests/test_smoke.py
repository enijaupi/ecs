"""Smoke test: the package imports and the gRPC server can be constructed."""

from concurrent import futures

import grpc


def test_package_imports() -> None:
    import drawing  # noqa: F401

    assert drawing.__version__ == "0.0.1"


def test_grpc_server_starts_and_stops() -> None:
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=1))
    port = server.add_insecure_port("[::]:0")
    assert port > 0
    server.start()
    server.stop(grace=0).wait(timeout=2)
