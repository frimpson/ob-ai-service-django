import queue
import threading
import time
import logging
import copy
from apps.ai.api.dtos.request_data_dto import RequestDataDto
from apps.ai.services.polly_voice_services import PollyVoiceServices
from apps.ai.utils.debug_utils import DebugUtils
from apps.ai.utils.exception_utils import ExceptionUtils


task_queue = queue.Queue()

shutdown_event = threading.Event()
global _worker_pool_started 
_worker_pool_started = False
sleep_time = 800 / 1000

def add_task(request_dto: RequestDataDto):

    task_queue.put(copy.deepcopy(request_dto))
    DebugUtils.log_on_demand("Polly Q",f"Task added to queue: {request_dto.metadata.get('taskId')}", toggle=True)
    
def process_task_in_thread(task:RequestDataDto, polly_voice_services: PollyVoiceServices):

    try:
        DebugUtils.log_on_demand("Polly Q", f"Thread started for task: {task.metadata.get('taskId')}", toggle=False)
        DebugUtils.log_on_demand("Polly Q", f"Task: {task.ai_task_inputs}", toggle=False)
        polly_voice_services.initiate_voice_generation(task)
    except Exception as e:
        ExceptionUtils.log_error_message(f"Error processing task in thread: {e}")
    finally:
        DebugUtils.log_on_demand("Polly Q", f"Thread finished for task: {task.metadata.get('taskId')}", toggle=True)

def task_consumer():
    polly_voice_services = PollyVoiceServices()

    while not shutdown_event.is_set():
        try:
            task:RequestDataDto = task_queue.get(timeout=1)  
            if task is None:  
                DebugUtils.log_on_demand("Polly Q", "Received shutdown signal for task consumer.", toggle=False)
                break

            DebugUtils.log_on_demand("Polly Q", f"Processing task:{task.metadata.get('taskId')}", toggle=False)
            task_thread = threading.Thread(
                target=process_task_in_thread, 
                args=(task, polly_voice_services),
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
            DebugUtils.log_on_demand("Polly Q", "Consumer thread is already running.", toggle=False)
            return
        consumer_thread = threading.Thread(target=task_consumer, daemon=True, name="ConsumerThread")
        consumer_thread.start()
        DebugUtils.log_on_demand("Polly Q", "Task consumer started.", toggle=False)
    except Exception as e:
        ExceptionUtils.log_error_message(f"Error in start_consumer: {e}")


def graceful_exit():

    DebugUtils.log_on_demand("Polly Q", "Stopping task consumer...", toggle=False)
    shutdown_event.set() 
    task_queue.put(None)  
    if consumer_thread:
        consumer_thread.join()  
    DebugUtils.log_on_demand("Polly Q", "Task consumer stopped.", toggle=False)