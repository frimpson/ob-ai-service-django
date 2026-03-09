from django.apps import AppConfig
from threading import Thread
from apps.ai.utils.debug_utils import DebugUtils
from apps.grpc_service.proto import ai_service_pb2_grpc, ai_service_pb2
from .immy_talk_servicer import serve  # Import the gRPC serve function

class GrpcServiceConfig(AppConfig):
    name = 'apps.grpc_service'

    def ready(self):
        # Start gRPC server in a separate thread
        grpc_thread = Thread(target=serve, daemon=True)
        grpc_thread.start()
        DebugUtils.logger.info("gRPC server thread started")
