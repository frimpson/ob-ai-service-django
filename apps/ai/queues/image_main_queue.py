import copy
import queue
import random
import threading
import time

from apps.ai.api.dtos.request_data_dto import RequestDataDto
from apps.ai.constants.enums import ImageProvider
from apps.ai.services.image_services import ImageServices
from apps.ai.utils.debug_utils import DebugUtils
from apps.ai.utils.exception_utils import ExceptionUtils

task_queue = queue.Queue()

shutdown_event = threading.Event()
global worker_pool_started
worker_pool_started = False
sleep_time = 1
providers = [ImageProvider.DEEPAI, ImageProvider.STABLE_DIFFUSION, ImageProvider.DALLE]


def add_task(request_dto: RequestDataDto):
    # Initialize retry count if not present
    if "retry_count" not in request_dto.metadata:
        request_dto.metadata["retry_count"] = 0

    task_queue.put(copy.deepcopy(request_dto))
    DebugUtils.log_on_demand(
        "Image Main Q:",
        f"Task added to queue: {request_dto.metadata.get('taskId')} (Retry #{request_dto.metadata.get('retry_count', 0)})",
        toggle=False,
    )


def process_task_in_thread(task: RequestDataDto, image_services_services: ImageServices):
    MAX_RETRIES = 3  # Maximum number of retry attempts

    try:
        DebugUtils.log_on_demand(
            "Image Main Q:", f"Thread started for task: {task.metadata.get('taskId')}", toggle=True
        )

        def retry_callback(failed_task):
            if failed_task.metadata["retry_count"] < MAX_RETRIES:
                failed_task.metadata["retry_count"] += 1
                DebugUtils.log_on_demand(
                    "Image Main Q:",
                    f"Retrying failed task: {failed_task.metadata.get('taskId')} (Attempt {failed_task.metadata['retry_count']}/{MAX_RETRIES})",
                    toggle=True,
                )
                add_task(failed_task)
            else:
                DebugUtils.log_on_demand(
                    "Image Main Q:",
                    f"Max retries reached for task: {failed_task.metadata.get('taskId')}",
                    toggle=True,
                )

        provider = random.choice(providers)
        image_services_services.handle_generating_images(
            task, provider, retry_callback=retry_callback
        )
    except Exception as e:
        ExceptionUtils.log_error_message(f"Image Main Q: Error processing task in thread: {e}")
    finally:
        DebugUtils.log_on_demand(
            "Image Main Q:", f"Thread finished for task: {task.metadata.get('taskId')}", toggle=True
        )


def task_consumer():
    while not shutdown_event.is_set():
        try:
            task: RequestDataDto = task_queue.get(timeout=1)
            if task is None:
                DebugUtils.log_on_demand(
                    "Image Main Q:", "Received shutdown signal for task consumer.", toggle=False
                )
                break

            DebugUtils.log_on_demand(
                "Image Main Q:", f"Processing task:{task.metadata.get('taskId')}", toggle=False
            )
            image_services_services: ImageServices = ImageServices()
            task_thread = threading.Thread(
                target=process_task_in_thread,
                args=(task, image_services_services),
                daemon=True,  # Daemon thread to ensure it doesn't block shutdown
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
            DebugUtils.log_on_demand(
                "Image Main Q:", "Consumer thread is already running.", toggle=False
            )
            return
        consumer_thread = threading.Thread(target=task_consumer, daemon=True, name="ConsumerThread")
        consumer_thread.start()
        DebugUtils.log_on_demand("Image Main Q:", "Task consumer started.", toggle=False)
    except Exception as e:
        ExceptionUtils.log_error_message(f"Error in start_consumer: {e}")


def graceful_exit():
    DebugUtils.log_on_demand("Image Main Q:", "Stopping task consumer...", toggle=False)
    shutdown_event.set()
    task_queue.put(None)
    if consumer_thread:
        consumer_thread.join()
    DebugUtils.log_on_demand("Image Main Q:", "Task consumer stopped.", toggle=False)
