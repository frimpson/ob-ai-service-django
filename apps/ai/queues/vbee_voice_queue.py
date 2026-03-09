import queue
import threading
import time
import logging
import copy
from apps.ai.api.dtos.google_generate_voice_dto import GoogleGenerateVoiceDto
from apps.ai.queues import google_voice_queue
from apps.ai.api.dtos.request_data_dto import RequestDataDto
from apps.ai.services.vbee_voice_services import VbeeVoiceServices
from apps.ai.utils.debug_utils import DebugUtils
from apps.ai.utils.exception_utils import ExceptionUtils
from apps.ai.services.voice_provider_services import VoiceProviderServices

task_queue = queue.Queue()

shutdown_event = threading.Event()
global _worker_pool_started 
worker_pool_started = False
sleep_time = 1

def add_task(request_dto: RequestDataDto):

    task_queue.put(copy.deepcopy(request_dto))
    

    DebugUtils.log_on_demand("Vbee Q",f"Task added to queue: {request_dto.metadata.get('taskId')}", toggle=False)
    
def process_task_in_thread(task:RequestDataDto, vbee_voice_services: VbeeVoiceServices):

    try:
        DebugUtils.log_on_demand("Vbee Q", f"Thread started for task: {task.metadata.get('taskId')}", toggle=False)
        vbee_voice_services.initiate_voice_generation(task)
    except Exception as e:
        ExceptionUtils.log_error_message(f"Error processing task in thread: {e}")

        google_voice_queue.add_task(copy.deepcopy(task))
    finally:
        DebugUtils.log_on_demand("Vbee Q", f"Thread finished for task: {task.metadata.get('taskId')}", toggle=True)

def fall_back_google_voice(task:RequestDataDto):
    try:
        voice_provider_services = VoiceProviderServices()
        voice = voice_provider_services.get_voice_from_provider('vi-VN', 'MALE_1')
        google_config = GoogleGenerateVoiceDto(voice["voice_id"])

        task.ai_task_inputs["voice"] = voice
        task.ai_task_inputs["google_config"] = google_config.__to_dict__()
        google_voice_queue.add_task(copy.deepcopy(task))
        DebugUtils.log_on_demand("Vbee Q", f"Fall back google voice for task: {task.metadata.get('taskId')}", toggle=False)
    
    except Exception as e:
        ExceptionUtils.log_error_message(f"Error in fall_back_google_voice: {e}")

def task_consumer():
    vbee_voice_services = VbeeVoiceServices()

    while not shutdown_event.is_set():
        try:
            task:RequestDataDto = task_queue.get(timeout=1)  
            if task is None:  
                DebugUtils.log_on_demand("Vbee Q", "Received shutdown signal for task consumer.", toggle=False)
                break

            DebugUtils.log_on_demand("Vbee Q", f"Processing task:{task.metadata.get('taskId')}", toggle=False)
            task_thread = threading.Thread(
                target=process_task_in_thread, 
                args=(task, vbee_voice_services),
                daemon=True  # Daemon thread to ensure it doesn't block shutdown
            )
            task_thread.start()
            time.sleep(sleep_time)
            
        except queue.Empty:
            continue
        except Exception as e:
            ExceptionUtils.log_error_message(f"Error processing task: {e}")
        else:
            task_queue.task_done()

consumer_thread = None  
def start_consumer():
    try:
        
        global consumer_thread, _worker_pool_started
        _worker_pool_started = True
        if consumer_thread and consumer_thread.is_alive():
            DebugUtils.log_on_demand("Vbee Q", "Consumer thread is already running.", toggle=False)
            return
        consumer_thread = threading.Thread(target=task_consumer, daemon=True, name="ConsumerThread")
        consumer_thread.start()
        DebugUtils.log_on_demand("Vbee Q", "Task consumer started.", toggle=False)
    except Exception as e:
        ExceptionUtils.log_error_message(f"Error in start_consumer: {e}")


def graceful_exit():

    DebugUtils.log_on_demand("Vbee Q", "Stopping task consumer...", toggle=False)
    shutdown_event.set() 
    task_queue.put(None)  
    if consumer_thread:
        consumer_thread.join()  
    DebugUtils.log_on_demand("Vbee Q", "Task consumer stopped.", toggle=False)