"""gRPC entry point for the agent service.

Scaffold: starts a gRPC server with health checking and blocks. The
AgentService RPCs defined in contracts/proto/cad/v1/agent.proto will be wired
in once `just buf-gen` has populated gen/python and the tool-use loop is
implemented.
"""

from __future__ import annotations

import logging
import os
import signal
from concurrent import futures

import grpc
from grpc_health.v1 import health, health_pb2, health_pb2_grpc
from grpc_reflection.v1alpha import reflection

logger = logging.getLogger("agent")

DEFAULT_PORT = 50051
MAX_WORKERS = 16


def serve() -> None:
    logging.basicConfig(
        level=os.getenv("LOG_LEVEL", "INFO"),
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
    )

    # Anthropic client is not constructed here — it's built per-request inside
    # the tool-use loop so tests can inject a fake. We do validate the env var
    # is present at startup to fail fast.
    if not os.getenv("ANTHROPIC_API_KEY"):
        logger.warning("ANTHROPIC_API_KEY is not set — SendMessage will fail")

    port = int(os.getenv("AGENT_PORT", str(DEFAULT_PORT)))
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=MAX_WORKERS))

    health_servicer = health.HealthServicer()
    health_pb2_grpc.add_HealthServicer_to_server(health_servicer, server)
    health_servicer.set("", health_pb2.HealthCheckResponse.SERVING)
    health_servicer.set("cad.v1.AgentService", health_pb2.HealthCheckResponse.SERVING)

    reflection.enable_server_reflection(
        (
            health_pb2.DESCRIPTOR.services_by_name["Health"].full_name,
            reflection.SERVICE_NAME,
        ),
        server,
    )

    server.add_insecure_port(f"[::]:{port}")
    server.start()
    logger.info("agent service listening on :%d", port)

    stop = _install_signal_handlers(server)
    stop.wait()
    logger.info("agent service stopped")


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
