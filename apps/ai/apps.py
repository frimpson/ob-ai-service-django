from django.apps import AppConfig
from apps.ai.queues import drill_queue, polly_voice_queue, vbee_voice_queue
from apps.ai.queues import zalo_voice_queue
from apps.ai.queues import google_voice_queue
from apps.ai.queues import image_main_queue
from apps.ai.queues import elevenlabs_voice_queue
import signal

from apps.ai.utils.debug_utils import DebugUtils
from apps.ai.utils.exception_utils import ExceptionUtils
import sys


class AiConfig(AppConfig):
    
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.ai'
    
    def ready(self):
        if not polly_voice_queue._worker_pool_started:
            polly_voice_queue.start_consumer()
        if not drill_queue.worker_pool_started:
            drill_queue.start_consumer()
        if not google_voice_queue.worker_pool_started:
            google_voice_queue.start_consumer()
        if not zalo_voice_queue.worker_pool_started:
            zalo_voice_queue.start_consumer()
        if not vbee_voice_queue.worker_pool_started:
            vbee_voice_queue.start_consumer()
        if not image_main_queue.worker_pool_started:
            image_main_queue.start_consumer()
        if not elevenlabs_voice_queue.worker_pool_started:
            elevenlabs_voice_queue.start_consumer()
            
        signal.signal(signal.SIGINT, self.graceful_exit)
        signal.signal(signal.SIGTERM, self.graceful_exit)
        pass


    def graceful_exit(self, signal_received, frame):
        DebugUtils.logger.info(f"Signal {signal_received} received. Shutting down...")
        try:
            polly_voice_queue.graceful_exit()
        except Exception as e:
            ExceptionUtils.log_error_message(f"Error shutting down Polly voice queue: {e}")
            
        try:
            google_voice_queue.graceful_exit()
        except Exception as e:
            ExceptionUtils.log_error_message(f"Error shutting down Google voice queue: {e}")
            
        try:
            zalo_voice_queue.graceful_exit()
        except Exception as e:
            ExceptionUtils.log_error_message(f"Error shutting down zalo voice queue: {e}")
            
        try:
            vbee_voice_queue.graceful_exit()
        except Exception as e:
            ExceptionUtils.log_error_message(f"Error shutting down vbee voice queue: {e}")
            
        try:
            elevenlabs_voice_queue.graceful_exit()
        except Exception as e:
            ExceptionUtils.log_error_message(f"Error shutting down elevenlabs voice queue: {e}")
            
        try:
            image_main_queue.graceful_exit()
        except Exception as e:
            ExceptionUtils.log_error_message(f"Error shutting down image_main_queue  : {e}")
            
        DebugUtils.log_on_demand("AI Apps.py","Ai Shutdown complete.", toggle=True)
        sys.exit(0)