
import queue
import threading
import time
import copy
from apps.ai.api.dtos.request_data_dto import RequestDataDto
from apps.ai.services.google_voice_services import GoogleVoiceServices
from apps.ai.utils.debug_utils import DebugUtils
from apps.ai.utils.exception_utils import ExceptionUtils

task_queue = queue.Queue()

shutdown_event = threading.Event()
global worker_pool_started 
worker_pool_started = False
sleep_time = 200 / 1000

def add_task(request_dto: RequestDataDto):

    task_queue.put(copy.deepcopy(request_dto))
    DebugUtils.log_on_demand("GTS",f"Task added to queue: {request_dto.metadata.get('taskId')}", toggle=False)
    
def process_task_in_thread(task:RequestDataDto, google_voice_services: GoogleVoiceServices):

    try:
        DebugUtils.log_on_demand("GTS", f"Thread started for task: {task.metadata.get('taskId')}", toggle=False)
        google_voice_services.initiate_voice_generation(task)
    except Exception as e:
        ExceptionUtils.log_error_message(f"Error processing task in thread: {e}")
    finally:
        DebugUtils.log_on_demand("GTS", f"Thread finished for task: {task.metadata.get('taskId')}", toggle=False)

def task_consumer():
    google_voice_services = GoogleVoiceServices()

    while not shutdown_event.is_set():
        try:
            task:RequestDataDto = task_queue.get(timeout=1)  
            if task is None:  
                DebugUtils.log_on_demand("GTS", "Received shutdown signal for task consumer.", toggle=False)
                break

            DebugUtils.log_on_demand("GTS", f"Processing task:{task.metadata.get('taskId')}", toggle=False)
            task_thread = threading.Thread(
                target=process_task_in_thread, 
                args=(task, google_voice_services),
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
        
        global consumer_thread, worker_pool_started
        worker_pool_started = True
        if consumer_thread and consumer_thread.is_alive():
            DebugUtils.log_on_demand("GTS", "Consumer thread is already running.", toggle=False)
            return
        consumer_thread = threading.Thread(target=task_consumer, daemon=True, name="ConsumerThread")
        consumer_thread.start()
        DebugUtils.log_on_demand("GTS", "Task consumer started.", toggle=False)
    except Exception as e:
        ExceptionUtils.log_error_message(f"Error in start_consumer: {e}")


def graceful_exit():

    DebugUtils.log_on_demand("GTS", "Stopping task consumer...", toggle=False)
    shutdown_event.set() 
    task_queue.put(None)  
    if consumer_thread:
        consumer_thread.join()  
    DebugUtils.log_on_demand("GTS", "Task consumer stopped.", toggle=False)
    task_queue.task_done()