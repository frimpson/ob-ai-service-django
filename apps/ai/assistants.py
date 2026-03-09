import json
import random
from apps.ai.api.dtos.generate_dialog_dto import GenerateDialogDto
from apps.ai.api.dtos.request_data_dto import RequestDataDto
from apps.ai.constants.enums import WebhookEvent
from apps.ai.instance import OpenAIInstance
from openai import resources
import time
import logging

from apps.ai.services.webhook_services import WebhookServices
from apps.ai.utils.debug_utils import DebugUtils
from apps.ai.utils.exception_utils import ExceptionUtils
from apps.ai.prompts.prompt_utils_drills import PromptUtilsDrills


class OpenAIAssistants:
    _assistant: resources.Beta.assistants.__class__
    assistant_data = {}
    generate_dialog_dto: GenerateDialogDto
    instructions: str
    logger = logging.getLogger('ai')


    def __init__(
        self,
        assistant_data,
        instructions: str = None,
        id: str = None,
        model="gpt-4o-mini",
        max_retries: int = 3,
        retry_delay: int = 2,
    ):
        DebugUtils.log_on_demand(
            "Assistant Init: ", id, message2=instructions, toggle=False
        )
        openai = OpenAIInstance.instance().get_openai()
        retries = 0

        if not instructions:
            instructions = "you are an expert teacher of second languages"
        self.instructions = instructions

        while retries < max_retries:
            try:
                if id is None or id == "" or retries > 0:
                    ExceptionUtils.traceback("OpenAIAssistants INIT")
                    self._assistant = openai.beta.assistants.create(
                        instructions=instructions,
                        model=model,
                        tools=[{"type": "code_interpreter"}],
                    )
                    DebugUtils.log_on_demand(
                        "Assistant Init: Created Assistant",
                        self._assistant.id,
                        toggle=False,
                    )

                    if self.assistant.id:
                        break
                else:
                    self._assistant = OpenAIAssistants.retrieve_assistant(id)
                break

            except Exception as e:
                ExceptionUtils.log_exception(e)

                retries += 1
                if retries >= max_retries:
                    raise e
                time.sleep(retry_delay)

        self.assistant_data = assistant_data
        self.assistant_data["assistantId"] = self._assistant.id

    @property
    def assistant(self):
        return self._assistant

    def clone_assistant(self):

        return OpenAIAssistants(self.assistant_data, instructions=self.instructions)

    def create_thread(self, assistant_id: str):
        openai = OpenAIInstance.instance().get_openai()

        created_thread = openai.beta.threads.create(
            metadata={"assistant_id": assistant_id}
        )
        self.assistant_data["threadId"] = created_thread.id
        return created_thread

    def check_thread_belongs_to_assistant(
        self, thread_id: str, assistant_id: str
    ) -> bool:
        openai = OpenAIInstance.instance().get_openai()
        try:
            # Hypothetical method to get details of a thread
            thread_details = openai.beta.threads.retrieve(thread_id)
            return thread_details.metadata["assistant_id"] == assistant_id
        except Exception as e:
            return False

    def create_new_message(self, thread_id: str, prompt: str):
        if not thread_id:
            raise ValueError("Thread Id is null")
        if thread_id.strip() == "":
            raise ValueError("Thread id cannot be empty")

        if prompt.strip() == "":
            raise ValueError("Prompt cannot be empty")

        openai = OpenAIInstance.instance().get_openai()
        message = openai.beta.threads.messages.create(
            thread_id=thread_id,
            role="user",
            content=prompt,
        )

        DebugUtils.log_on_demand("AI Response", message, toggle=False)

        return message

    def run_assistant(self, thread_id: str, assistant_id: str):
        try:
            if thread_id.strip() == "":
                raise ValueError("Thread id cannot be empty")

            if assistant_id.strip() == "":
                raise ValueError("Assistant id cannot be empty")

            openai = OpenAIInstance.instance().get_openai()
            run = openai.beta.threads.runs.create(
                thread_id=thread_id,
                assistant_id=assistant_id,
            )
            return run
        except Exception as err:
            ExceptionUtils.log_exception(err)
            raise err

    @staticmethod
    def retrieve_assistant(assistant_id: str):
        if assistant_id.strip() == "":
            raise ValueError("Assistant id cannot be empty")

        openai = OpenAIInstance.instance().get_openai()
        try:
            assistant = openai.beta.assistants.retrieve(assistant_id=assistant_id)
        except Exception as e: 
            ExceptionUtils.log_exception(e)
            
        DebugUtils.log_on_demand("Retrieve Assistant", f"{assistant}", toggle=False)
        return assistant

    def list_messages(self, thread_id: str):
        if thread_id.strip() == "":
            raise ValueError("Thread id cannot be empty")

        openai = OpenAIInstance.instance().get_openai()
        messages = openai.beta.threads.messages.list(thread_id=thread_id)

        logged_history = ""
        for message in messages:
            logged_history += "<><><><><><>\n\n"
            logged_history += str(message)
        DebugUtils.log_on_demand(
            "Assistant Message History", logged_history, toggle=False
        )

        return messages

    def retrieve_message(self, thread_id: str, message_id: str):
        if thread_id.strip() == "":
            raise ValueError("Thread id cannot be empty")

        if message_id.strip() == "":
            raise ValueError("Message id cannot be empty")

        openai = OpenAIInstance.instance().get_openai()
        message = openai.beta.threads.messages.retrieve(
            thread_id=thread_id, message_id=message_id
        )

        DebugUtils.log_on_demand("retrieve_message ", message, toggle=False)

        return message

    def retrieve_run(self, thread_id: str, run_id: str):
        if thread_id.strip() == "":
            raise ValueError("Thread id cannot be empty")

        if run_id.strip() == "":
            raise ValueError("Run id cannot be empty")

        openai = OpenAIInstance.instance().get_openai()
        run = openai.beta.threads.runs.retrieve(run_id=run_id, thread_id=thread_id)
        return run

    def poll_run_until_completion(
        self, thread_id: str, run_id: str, label="unspecified"
    ):
        run_status = None
        is_completed = False
        polling_interval = 1000  # Polling interval in milliseconds

        while not is_completed:
            try:
                run_status = self.retrieve_run(thread_id, run_id)
                self.logger.debug(f"polling label {label}")
                self.logger.debug(f"polling run_status.status {run_status.status}")

                # Check if the run is completed
                if run_status.status == "completed" or run_status.status == "failed" or run_status.status == "cancelled":
                    is_completed = True
                    DebugUtils.log_on_demand('AI Returned', f'AI process ended for {label}', toggle=False)
                    if run_status.status == "failed" or run_status.status == "cancelled":
                        ExceptionUtils.log_error_message(f"AI Failed {run_status}")
                else:
                    # Wait for the specified interval before polling again
                    time.sleep(polling_interval / 1000)  
            except Exception as error:
                ExceptionUtils.log_exception(error)
                raise error

        final_messages = self.list_messages(thread_id)

        if final_messages is None or len(final_messages.data) == 0:
            raise Exception("Failed to retrieve final messages from the thread")

        return {
            "status": run_status.status,
            "message": final_messages.data[0].content[0].text.value,
        }

    def list_runs(self, thread_id: str):
        """
        List all runs associated with a specific thread.

        :param thread_id: The ID of the thread.
        :return: A list of run objects.
        """
        if not thread_id.strip():
            raise ValueError("Thread ID cannot be empty")

        openai = OpenAIInstance.instance().get_openai()
        try:
            runs = openai.beta.threads.runs.list(thread_id=thread_id)
            DebugUtils.log_on_demand(
                f"List Runs for Thread {thread_id}", runs, toggle=False
            )
            return runs.data  # Assuming 'data' holds the list of runs
        except Exception as e:
            ExceptionUtils.log_exception(e)
            ExceptionUtils.log_error_message(f"Error listing runs for thread {thread_id}: {e}")
            return []


    def handle_busy_thread(self, thread_id:str,  request_dto: RequestDataDto, attempts: int):
        try:
            active_run_id = self.get_active_run_id(thread_id)
            if active_run_id:
                DebugUtils.logger.info(f"Attempting to terminate active run {active_run_id}.")
                terminated = self.terminate_run(thread_id, active_run_id)
                if terminated:
                    DebugUtils.logger.info(f"Successfully terminated run {active_run_id}.")
                else:
                    ExceptionUtils.log_error_message(f"Failed to terminate run {active_run_id}.")
            else:
                self._assistant = self.clone_assistant()
            # Create a new thread and retry
            thread = self.create_thread(assistant_id=self._assistant.id)
            request_dto.assistant_data["threadId"] = thread.id
            if attempts < 3:
                attempts += 1
                wait_time = (2**attempts) + random.uniform(0, 1)
                ExceptionUtils.log_error_message(f"Retrying with new thread in {wait_time:.2f} seconds...")
                time.sleep(wait_time)
                return True
            else:
                ExceptionUtils.log_error_message("Maximum retry attempts reached in exception handler.")
                return False
        except Exception as err:
            ExceptionUtils.log_exception(err)
            return False

    def get_run_info(self, thread_id: str, run_id: str):
        """
        Retrieve detailed information about a specific run.

        :param thread_id: The ID of the thread.
        :param run_id: The ID of the run.
        :return: A run object containing detailed information.
        """
        if not thread_id.strip():
            raise ValueError("Thread ID cannot be empty")
        if not run_id.strip():
            raise ValueError("Run ID cannot be empty")

        openai = OpenAIInstance.instance().get_openai()
        try:
            run_info = openai.beta.threads.runs.retrieve(
                thread_id=thread_id, run_id=run_id
            )
            DebugUtils.log_on_demand(
                f"Run Info for Run {run_id}", run_info, toggle=False
            )
            return run_info
        except Exception as e:
            ExceptionUtils.log_exception(e)
            return None

    def terminate_run(self, thread_id: str, run_id: str):
        """
        Terminate an active run.

        :param thread_id: The ID of the thread.
        :param run_id: The ID of the run to terminate.
        :return: True if termination was successful, False otherwise.
        """
        if not thread_id.strip():
            raise ValueError("Thread ID cannot be empty")
        if not run_id.strip():
            raise ValueError("Run ID cannot be empty")

        openai = OpenAIInstance.instance().get_openai()
        try:
            terminated_run = openai.beta.threads.runs.cancel(
                thread_id=thread_id, run_id=run_id
            )
            DebugUtils.log_on_demand(
                f"Terminated Run {run_id}", terminated_run, toggle=False
            )
            return True
        except Exception as e:
            DebugUtils.log_on_demand('terminate_run', 'Terminate Failed', toggle=False)
            ExceptionUtils.log_exception(e)
            return False

    def has_active_runs(self, thread_id: str) -> bool:
        """
        Check if there are any active runs associated with a thread.

        :param thread_id: The ID of the thread.
        :return: True if any run is active, False otherwise.
        """
        runs = self.list_runs(thread_id)
        for run in runs:
            if run.status == "in_progress":
                DebugUtils.log_on_demand(
                    f"Active run detected: {run.id}", run, toggle=False
                )
                return True
        DebugUtils.log_on_demand(
            f"No active runs for thread {thread_id}", runs, toggle=False
        )
        return False

    def get_active_run_id(self, thread_id: str) -> str:
        """
        Retrieve the ID of the active run for a thread, if any.

        :param thread_id: The ID of the thread.
        :return: The active run ID or None if no active run exists.
        """
        runs = self.list_runs(thread_id)
        for run in runs:
            if run.status == "in_progress":
                DebugUtils.log_on_demand(
                    f"Active Run ID for Thread {thread_id}: {run.id}", run, toggle=False
                )
                return run.id
        return None
