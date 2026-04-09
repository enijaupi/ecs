"""gRPC entry point for the drawing service.

This is a scaffold: it starts a gRPC server with health checking and blocks.
The DrawingService RPCs defined in contracts/proto/cad/v1/drawing.proto will
be wired in once `just buf-gen` has populated gen/python and the generated
stubs are imported here.
"""

from __future__ import annotations

import logging
import os
import signal
from concurrent import futures

import grpc
from grpc_health.v1 import health, health_pb2, health_pb2_grpc
from grpc_reflection.v1alpha import reflection

logger = logging.getLogger("drawing")

DEFAULT_PORT = 50052
MAX_WORKERS = 16


def serve() -> None:
    logging.basicConfig(
        level=os.getenv("LOG_LEVEL", "INFO"),
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
    )

    port = int(os.getenv("DRAWING_PORT", str(DEFAULT_PORT)))
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=MAX_WORKERS))

    # Health checking — the backend will probe this before routing traffic.
    health_servicer = health.HealthServicer()
    health_pb2_grpc.add_HealthServicer_to_server(health_servicer, server)
    health_servicer.set("", health_pb2.HealthCheckResponse.SERVING)
    health_servicer.set("cad.v1.DrawingService", health_pb2.HealthCheckResponse.SERVING)

    # Reflection for grpcurl-style debugging.
    reflection.enable_server_reflection(
        (
            health_pb2.DESCRIPTOR.services_by_name["Health"].full_name,
            reflection.SERVICE_NAME,
        ),
        server,
    )

    server.add_insecure_port(f"[::]:{port}")
    server.start()
    logger.info("drawing service listening on :%d", port)

    # Graceful shutdown on SIGTERM/SIGINT.
    stop = _install_signal_handlers(server)
    stop.wait()
    logger.info("drawing service stopped")


def _install_signal_handlers(server: grpc.Server) -> "object":
    import threading

    event = threading.Event()

    def _handle(signum: int, _frame: object) -> None:
        logger.info("received signal %d — shutting down", signum)
        server.stop(grace=5)
        event.set()

    signal.signal(signal.SIGTERM, _handle)
    signal.signal(signal.SIGINT, _handle)
    return event


if __name__ == "__main__":
    serve()
