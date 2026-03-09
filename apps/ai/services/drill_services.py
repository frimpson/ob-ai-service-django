import os
from queue import Queue
import random
import time

from jsonschema import validate

from apps.ai.api.dtos.drill_request_dto import DrillRequestDto
from apps.ai.api.dtos.request_data_dto import RequestDataDto
from apps.ai.constants.enums import (
    AIJobEvent,
    AIJobEventStatus,
    AiProvider,
    DrillType,
    PromptType,
    WebhookEvent,
)
from apps.ai.prompts.prompt_utils_manager import get_prompt_type
from apps.ai.services.ai_job_response_services import AiJobResponseServices
from apps.ai.api.ai_services.ai_management_services import AiManagementServices
from apps.ai.services.webhook_services import WebhookServices
from apps.ai.utils.debug_utils import DebugUtils
from apps.ai.utils.exception_utils import ExceptionUtils
from utils.json_utils import JsonUtils


class DrillServices:
    uuid_queue: Queue

    def __init__(self):
        self.uuid_queue = Queue()

    def response_running_status_to_webhook(self, request_data: RequestDataDto, type=WebhookEvent):
        webhook_url = f"{os.getenv('URL_BE_NESTJS')}/drills/ai/webhook"
        WebhookServices.send_running_status_response_to_course_webhook(
            request_data, type=type, webhook_url=webhook_url
        )
        self.uuid_queue.put(request_data.assistant_data["currentUuid"])
        
    def initiate_drill_generation(self, drill_request_dto: DrillRequestDto):
        request_data = drill_request_dto.request_dto
        drill_type = drill_request_dto.drill_type
        self.generate_and_response_drill_result_to_webhook(request_data, drill_type)

    def generate_and_response_drill_result_to_webhook(self, request_dto:RequestDataDto, drill_type: DrillType):
        response = {}
        webhook_url = f"{os.getenv('URL_BE_NESTJS')}/drills/ai/webhook"

        try:
            DebugUtils.log_on_demand(
                "generate_and_response_drill_result_to_webhook", request_dto.type, toggle=False
            )
            DebugUtils.log_on_demand(
                "generate_and_response_drill_result_to_webhook", drill_type, toggle=False
            )

            generated_drill = self.generate_drill(request_dto=request_dto)

            if generated_drill is None:
                raise Exception("Can not generate drill")
            DebugUtils.log_on_demand('generate_and_response_drill_result_to_webhook got drill', generated_drill, toggle=False)
            
            generated_drill['type'] = drill_type.value
            response = AiJobResponseServices.generate_completed_response(
                request_dto,
                data=generated_drill,
                type=self.get_webhook_type(drill_type=drill_type, request_dto=request_dto),
            )
        except Exception as e:
            ExceptionUtils.log_exception(e)
            request_dto.event_history[AIJobEvent.FINISH_DRILL_GENERATION.value] = (
                AIJobEventStatus.FAILED.value
            )

            response = AiJobResponseServices.generate_failed_response(
                request_dto,
                type=self.get_webhook_type(drill_type=drill_type, request_dto=request_dto),
                errorMessage=str(e),
            )
        request_dto.event_history[AIJobEvent.FINISH_DRILL_GENERATION.value] = (
            AIJobEventStatus.COMPLETE.value
        )

        WebhookServices.send_data_to_webhook(
            request_dto=response,
            webhook_url=webhook_url,
            label="generate_and_response_drill_result_to_webhook",
        )

    def _current_webhook_type(self, webhook_type_name: str):
        for event in WebhookEvent:
            if event.value == webhook_type_name:
                current_type = event
                break
        else:
            current_type = WebhookEvent.UNDEFINED
        return current_type

    def get_webhook_type(self, drill_type: DrillType, request_dto: RequestDataDto):
        webhook_type_name = request_dto.type
        current_type = self._current_webhook_type(webhook_type_name)

        if current_type == WebhookEvent.UNDEFINED:
            if drill_type == DrillType.MULTIPLE_CHOICES:
                return WebhookEvent.MULTIPLE_CHOICES_GENERATED
            elif drill_type == DrillType.LISTENING_MULTIPLE_CHOICES:
                return WebhookEvent.MULTIPLE_CHOICES_GENERATED
            elif drill_type == DrillType.LISTENING_MULTIPLE_CHOICES_TEST:
                return WebhookEvent.MULTIPLE_CHOICES_GENERATED
            elif drill_type == DrillType.READING_MULTIPLE_CHOICES_TEST:
                return WebhookEvent.MULTIPLE_CHOICES_GENERATED
            elif (drill_type == DrillType.TRUE_FALSE):
                return WebhookEvent.TRUE_FALSE_GENERATED  
            elif (drill_type == DrillType.FLASH_CARD):
                return WebhookEvent.FLASHCARD_GENERATED      
            elif (drill_type == DrillType.SPOKEN_ANSWER):
                return WebhookEvent.SPOKEN_ANSWER_GENERATED   
            elif (drill_type == DrillType.SPEAKING_ANALYZER):
                return WebhookEvent.SPEAKING_ANALYZER_GENERATED   
            elif (drill_type == DrillType.MATCHING):
                return WebhookEvent.MATCHING_GENERATED  
            elif (drill_type == DrillType.LESSON_INPUTS):
                return WebhookEvent.LESSON_INPUTS_GENERATED
            elif (drill_type == DrillType.PRACTICE_WHAT_YOU_KNOW):
                return WebhookEvent.PRACTICE_WHAT_YOU_KNOW_GENERATED

        else:
            return current_type
        ExceptionUtils.log_error_message(f"get_webhook_type None")
        return None

    def generate_drill(self, request_dto: RequestDataDto, attempts: int = 0):
        try:
            DebugUtils.log_on_demand("generate_drill", request_dto, toggle=False)
            target_language = request_dto.course_data["courseLanguageName"]
            instructional_language = request_dto.course_data["instructionalLanguageName"]
            level = request_dto.course_data["level"]

            DebugUtils.logger.info(f"Drill Generation called for {request_dto.type}")

            _built_prompt = get_prompt_type(
                request_dto, target_language, instructional_language, level
            )

            chatService = AiManagementServices()
            result = chatService.single_exchange(
                _built_prompt,
                f"You are an expert second language curriculum developer for {target_language}. You only respond in json format",
            )

            DebugUtils.log_on_demand("============== generate_drill result", result, toggle=False)
            DebugUtils.logger.info(f"Drill Generated for {request_dto.type}")

            cleaned_data = JsonUtils.clean_return_ai_data(result)
            is_valid = self.is_drill_valid(cleaned_data, request_dto.ai_task_inputs["prompt_type"])
            if is_valid:
                return cleaned_data
            elif attempts < 3:
                attempts = attempts + 1
                self.generate_drill(request_dto, attempts)
            else:
                return None

        except Exception as err:
            if attempts < 3:
                attempts += 1
                wait_time = (2**attempts) + random.uniform(0, 1)
                time.sleep(wait_time)
                return self.generate_drill(request_dto, attempts)

            else:
                ExceptionUtils.log_error_message(
                    "Maximum retry attempts reached in exception handler."
                )
                ExceptionUtils.log_error_message(err)
                return None

    def is_drill_valid(self, dialog: dict, prompt_type: PromptType) -> bool:
        if (
            prompt_type == PromptType.MULTIPLE_CHOICES_READING.value
            or prompt_type == PromptType.TRUE_FALSE_READING.value
            or prompt_type == PromptType.MULTIPLE_CHOICES_LISTENING.value
            or prompt_type == PromptType.MULTIPLE_CHOICES_LISTENING_COMPREHENSION.value
        ):
            return self._validate_reading_mc_tf(dialog)
        else:
            return True

    def _validate_reading_mc_tf(self, dialog: dict):
        schema = {
            "type": "object",
            "properties": {
                "instruction": {"type": "string", "minLength": 1},
                "index": {"type": "integer"},
                "data": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "index": {"type": "integer"},
                            "data": {
                                "type": "array",
                            },
                            "correctIndex": {"type": "integer"},
                        },
                        "required": ["index"],
                    },
                },
            },
            "required": ["instruction", "index", "data"],
        }

        try:
            validate(instance=dialog, schema=schema)
            return True
        except Exception as e:
            ExceptionUtils.log_exception(e)
            return False
