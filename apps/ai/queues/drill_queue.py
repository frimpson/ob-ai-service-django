import queue
import threading
import time
import copy
from apps.ai.api.dtos.drill_request_dto import DrillRequestDto
from apps.ai.services.drill_services import DrillServices
from apps.ai.utils.debug_utils import DebugUtils
from apps.ai.utils.exception_utils import ExceptionUtils





task_queue = queue.Queue()
consumer_thread = None  
shutdown_event = threading.Event()
global _worker_pool_started 
worker_pool_started = False
sleep_time = 500 / 1000.0

def add_task(drill_request_dto: DrillRequestDto):
    drill_request_dto.request_dto.metadata['taskId'] =f"{drill_request_dto.request_dto.metadata.get('taskId')}_{drill_request_dto.request_dto.type}"

    task_queue.put(copy.deepcopy(drill_request_dto))
    DebugUtils.log_on_demand("DrillQ",f"Task added to queue: {drill_request_dto.request_dto.metadata.get('taskId')}", toggle=False)
    
def process_task_in_thread(task:DrillRequestDto, drills_service: DrillServices):

    try:
        DebugUtils.log_on_demand("DrillQ", f"Thread started for task: {task.request_dto.metadata.get('taskId')}", toggle=False)
        drills_service.initiate_drill_generation(task)
    except Exception as e:
        ExceptionUtils.log_error_message(f"Error processing task in thread: {e}")
    finally:
        DebugUtils.log_on_demand("DrillQ", f"Thread finished for task: {task.request_dto.metadata.get('taskId')}", toggle=False)

def task_consumer():
    drills_service = DrillServices()

    while not shutdown_event.is_set():
        try:
            task:DrillRequestDto = task_queue.get(timeout=1)  
            if task is None:  
                DebugUtils.log_on_demand("DrillQ", "Received shutdown signal for task consumer.", toggle=False)
                break

            DebugUtils.log_on_demand("DrillQ", f"Processing task:{task.request_dto.metadata.get('taskId')}", toggle=False)
            task_thread = threading.Thread(
                target=process_task_in_thread, 
                args=(task, drills_service),
                daemon=True  
            )
            task_thread.start()
            time.sleep(sleep_time)
            
        except queue.Empty:
            continue
        except Exception as e:
            ExceptionUtils.log_error_message(f"Error processing task: {e}")
        else:
            task_queue.task_done()


def start_consumer():
    try:
        
        global consumer_thread, _worker_pool_started
        _worker_pool_started = True
        if consumer_thread and consumer_thread.is_alive():
            DebugUtils.log_on_demand("DrillQ", "Consumer thread is already running.", toggle=False)
            return
        consumer_thread = threading.Thread(target=task_consumer, daemon=True, name="ConsumerThread")
        consumer_thread.start()
        DebugUtils.log_on_demand("DrillQ", "Task consumer started.", toggle=False)
    except Exception as e:
        ExceptionUtils.log_error_message(f"Error in start_consumer: {e}")


def graceful_exit():

    DebugUtils.log_on_demand("DrillQ", "Stopping task consumer...", toggle=False)
    shutdown_event.set() 
    task_queue.put(None)  
    if consumer_thread:
        consumer_thread.join()  
    DebugUtils.log_on_demand("DrillQ", "Task consumer stopped.", toggle=False)
    task_queue.task_done()