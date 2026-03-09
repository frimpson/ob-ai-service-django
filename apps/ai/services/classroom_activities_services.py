import os

from apps.ai.api.dtos.generate_flashcards_classroom_dto import GenerateFlashcardsClassroomDto
from apps.ai.api.dtos.generate_listening_image_mc_classroom_dto import (
    GenerateListeningImageMcClassroomDto,
)
from apps.ai.api.dtos.generate_multiple_choice_classroom_dto import (
    GenerateMultipleChoiceClassroomDto,
)
from apps.ai.api.dtos.generate_reading_true_false_classroom_dto import (
    GenerateReadingTrueFalseClassroomDto,
)
from apps.ai.api.dtos.request_data_dto import RequestDataDto
from apps.ai.constants.enums import WebhookEvent
from apps.ai.prompts.prompt_utils_classroom_activity import PromptUtilsClassroomActivity
from apps.ai.services.ai_job_response_services import AiJobResponseServices
from apps.ai.api.ai_services.ai_management_services import AiManagementServices
from apps.ai.services.webhook_services import WebhookServices
from apps.ai.utils.debug_utils import DebugUtils
from apps.ai.utils.exception_utils import ExceptionUtils
from utils.json_utils import JsonUtils


class ClassroomActivitiesServices:
    """Service for generating classroom activities (flashcards, multiple choice, etc.)"""

    def __init__(self):
        pass

    def _generate_classroom_content(
        self,
        dto: GenerateFlashcardsClassroomDto,
        request_dto: RequestDataDto,
        prompt_builder_func,
        webhook_event: WebhookEvent,
        system_message: str,
        label_prefix: str,
    ) -> dict:
        """
        Generic method for generating classroom content (flashcards, lesson input, etc.)

        Args:
            dto: DTO containing generation parameters
            request_dto: Request data DTO
            prompt_builder_func: Function to build the prompt
            webhook_event: Webhook event type for this generation
            system_message: System message for the AI
            label_prefix: Prefix for logging labels

        Returns:
            dict: Generated content in the specified JSON format
        """
        try:
            DebugUtils.log_on_demand(label_prefix, dto, toggle=False)

            DebugUtils.logger.info(f"{label_prefix} called for topic: {dto.prompt}")

            # Build the prompt using the provided builder function
            built_prompt = prompt_builder_func(
                prompt=dto.prompt,
                number_of_cards=dto.number_of_cards,
                course_language_name=dto.course_language_name,
                instructional_language_name=dto.instructional_language_name,
                level=dto.level,
                include_images=dto.include_images,
            )

            # Call AI service
            chat_service = AiManagementServices()
            result = chat_service.single_exchange(built_prompt, system_message)

            # Clean and validate the result
            cleaned_data = JsonUtils.clean_return_ai_data(result)

            # Send successful response to webhook if configured
            BE_host = os.getenv("URL_BE_NESTJS")
            if BE_host:
                webhook_url = f"{BE_host}/classroom-activities/ai/webhook"

                response_data = AiJobResponseServices.generate_completed_response(
                    request_dto,
                    type=webhook_event.value,
                    data=cleaned_data,
                )

                WebhookServices.send_data_to_webhook(
                    request_dto=response_data,
                    webhook_url=webhook_url,
                    label=f"{label_prefix} success",
                )

        except Exception as err:
            ExceptionUtils.log_exception(err)
            BE_host = os.getenv("URL_BE_NESTJS")
            if BE_host:
                webhook_url = f"{BE_host}/classroom-activities/ai/webhook"
                response = AiJobResponseServices.generate_failed_response(
                    request_dto,
                    type=webhook_event.value,
                    errorMessage=str(err),
                )
                WebhookServices.send_data_to_webhook(
                    request_dto=response,
                    webhook_url=webhook_url,
                    label=f"{label_prefix} error",
                )
            return None

    def generate_flashcards(
        self, flashcard_dto: GenerateFlashcardsClassroomDto, request_dto: RequestDataDto
    ) -> dict:
        """
        Generate flashcards for classroom activities

        Args:
            flashcard_dto: DTO containing flashcard generation parameters
            request_dto: Request data DTO

        Returns:
            dict: Generated flashcards in the specified JSON format
        """
        return self._generate_classroom_content(
            dto=flashcard_dto,
            request_dto=request_dto,
            prompt_builder_func=PromptUtilsClassroomActivity.build_prompt_for_classroom_flashcards,
            webhook_event=WebhookEvent.FLASHCARD_CLASSROOM_GENERATED,
            system_message=f"You are an expert language educator creating flashcards for {flashcard_dto.course_language_name}. You only respond in json format",
            label_prefix="generate_classroom_flashcards",
        )

    def generate_lesson_input(
        self, lesson_input_dto: GenerateFlashcardsClassroomDto, request_dto: RequestDataDto
    ) -> dict:
        """
        Generate lesson input (words and phrases) for classroom activities

        Args:
            lesson_input_dto: DTO containing lesson input generation parameters
            request_dto: Request data DTO

        Returns:
            dict: Generated lesson input in the specified JSON format
        """
        return self._generate_classroom_content(
            dto=lesson_input_dto,
            request_dto=request_dto,
            prompt_builder_func=PromptUtilsClassroomActivity.build_prompt_for_classroom_lesson_input,
            webhook_event=WebhookEvent.LESSON_INPUT_CLASSROOM_GENERATED,
            system_message=f"You are an expert language educator creating vocabulary and phrases for {lesson_input_dto.course_language_name}. You only respond in json format",
            label_prefix="generate_classroom_lesson_input",
        )

    def generate_multiple_choice(
        self, multiple_choice_dto: GenerateMultipleChoiceClassroomDto, request_dto: RequestDataDto
    ) -> dict:
        """
        Generate multiple choice questions for classroom activities

        Args:
            multiple_choice_dto: DTO containing multiple choice generation parameters
            request_dto: Request data DTO

        Returns:
            dict: Generated multiple choice questions in the specified JSON format
        """
        try:
            DebugUtils.log_on_demand(
                "generate_classroom_multiple_choice", multiple_choice_dto, toggle=False
            )

            DebugUtils.logger.info(
                f"generate_classroom_multiple_choice called for topic: {multiple_choice_dto.prompt}"
            )

            # Build the prompt using the multiple choice builder function
            built_prompt = PromptUtilsClassroomActivity.build_prompt_for_classroom_multiple_choice(
                prompt=multiple_choice_dto.prompt,
                number_of_questions=multiple_choice_dto.number_of_questions,
                course_language_name=multiple_choice_dto.course_language_name,
                instructional_language_name=multiple_choice_dto.instructional_language_name,
                level=multiple_choice_dto.level,
            )

            # Call AI service
            chat_service = AiManagementServices()
            system_message = f"You are an expert language educator creating multiple choice questions for {multiple_choice_dto.course_language_name}. You only respond in json format"
            result = chat_service.single_exchange(built_prompt, system_message)

            # Clean and validate the result
            cleaned_data = JsonUtils.clean_return_ai_data(result)

            # Send successful response to webhook if configured
            BE_host = os.getenv("URL_BE_NESTJS")
            if BE_host:
                webhook_url = f"{BE_host}/classroom-activities/ai/webhook"

                response_data = AiJobResponseServices.generate_completed_response(
                    request_dto,
                    type=WebhookEvent.MULTIPLE_CHOICE_CLASSROOM_GENERATED.value,
                    data=cleaned_data,
                )

                WebhookServices.send_data_to_webhook(
                    request_dto=response_data,
                    webhook_url=webhook_url,
                    label="generate_classroom_multiple_choice success",
                )

        except Exception as err:
            ExceptionUtils.log_exception(err)
            BE_host = os.getenv("URL_BE_NESTJS")
            if BE_host:
                webhook_url = f"{BE_host}/classroom-activities/ai/webhook"
                response = AiJobResponseServices.generate_failed_response(
                    request_dto,
                    type=WebhookEvent.MULTIPLE_CHOICE_CLASSROOM_GENERATED.value,
                    errorMessage=str(err),
                )
                WebhookServices.send_data_to_webhook(
                    request_dto=response,
                    webhook_url=webhook_url,
                    label="generate_classroom_multiple_choice error",
                )
            return None

    def generate_true_false(
        self, true_false_dto: GenerateMultipleChoiceClassroomDto, request_dto: RequestDataDto
    ) -> dict:
        """
        Generate true/false questions for classroom activities

        Args:
            true_false_dto: DTO containing true/false generation parameters
            request_dto: Request data DTO

        Returns:
            dict: Generated true/false questions in the specified JSON format
        """
        try:
            DebugUtils.log_on_demand("generate_classroom_true_false", true_false_dto, toggle=False)

            DebugUtils.logger.info(
                f"generate_classroom_true_false called for topic: {true_false_dto.prompt}"
            )

            # Build the prompt using the true/false builder function
            built_prompt = PromptUtilsClassroomActivity.build_prompt_for_classroom_true_false(
                prompt=true_false_dto.prompt,
                number_of_questions=true_false_dto.number_of_questions,
                course_language_name=true_false_dto.course_language_name,
                instructional_language_name=true_false_dto.instructional_language_name,
                level=true_false_dto.level,
            )

            # Call AI service
            chat_service = AiManagementServices()
            system_message = f"You are an expert language educator creating true/false questions for {true_false_dto.course_language_name}. You only respond in json format"
            result = chat_service.single_exchange(built_prompt, system_message)

            # Clean and validate the result
            cleaned_data = JsonUtils.clean_return_ai_data(result)

            # Send successful response to webhook if configured
            BE_host = os.getenv("URL_BE_NESTJS")
            if BE_host:
                webhook_url = f"{BE_host}/classroom-activities/ai/webhook"

                response_data = AiJobResponseServices.generate_completed_response(
                    request_dto,
                    type=WebhookEvent.TRUE_FALSE_CLASSROOM_GENERATED.value,
                    data=cleaned_data,
                )

                WebhookServices.send_data_to_webhook(
                    request_dto=response_data,
                    webhook_url=webhook_url,
                    label="generate_classroom_true_false success",
                )

        except Exception as err:
            ExceptionUtils.log_exception(err)
            BE_host = os.getenv("URL_BE_NESTJS")
            if BE_host:
                webhook_url = f"{BE_host}/classroom-activities/ai/webhook"
                response = AiJobResponseServices.generate_failed_response(
                    request_dto,
                    type=WebhookEvent.TRUE_FALSE_CLASSROOM_GENERATED.value,
                    errorMessage=str(err),
                )
                WebhookServices.send_data_to_webhook(
                    request_dto=response,
                    webhook_url=webhook_url,
                    label="generate_classroom_true_false error",
                )
            return None

    def generate_reading_true_false(
        self, reading_true_false_dto: GenerateReadingTrueFalseClassroomDto, request_dto: RequestDataDto
    ) -> dict:
        """
        Generate reading comprehension true/false questions for classroom activities.
        Students read passages and determine if statements are true or false.

        Args:
            reading_true_false_dto: DTO containing reading true/false generation parameters
            request_dto: Request data DTO

        Returns:
            dict: Generated reading true/false questions in the specified JSON format
        """
        try:
            DebugUtils.log_on_demand(
                "generate_classroom_reading_true_false", reading_true_false_dto, toggle=False
            )

            DebugUtils.logger.info(
                f"generate_classroom_reading_true_false called for topic: {reading_true_false_dto.prompt}"
            )

            # Build the prompt using the reading true/false builder function
            built_prompt = PromptUtilsClassroomActivity.build_prompt_for_classroom_reading_true_false(
                prompt=reading_true_false_dto.prompt,
                number_of_items=reading_true_false_dto.number_of_items,
                number_of_questions=reading_true_false_dto.number_of_questions,
                course_language_name=reading_true_false_dto.course_language_name,
                instructional_language_name=reading_true_false_dto.instructional_language_name,
                level=reading_true_false_dto.level,
                include_images=reading_true_false_dto.include_images,
            )

            # Call AI service
            chat_service = AiManagementServices()
            system_message = f"You are an expert language educator creating reading comprehension true/false questions for {reading_true_false_dto.course_language_name}. You only respond in json format"
            result = chat_service.single_exchange(built_prompt, system_message)

            # Clean and validate the result
            cleaned_data = JsonUtils.clean_return_ai_data(result)

            # Send successful response to webhook if configured
            BE_host = os.getenv("URL_BE_NESTJS")
            if BE_host:
                webhook_url = f"{BE_host}/classroom-activities/ai/webhook"

                response_data = AiJobResponseServices.generate_completed_response(
                    request_dto,
                    type=WebhookEvent.READING_TRUE_FALSE_CLASSROOM_GENERATED.value,
                    data=cleaned_data,
                )

                WebhookServices.send_data_to_webhook(
                    request_dto=response_data,
                    webhook_url=webhook_url,
                    label="generate_classroom_reading_true_false success",
                )

        except Exception as err:
            ExceptionUtils.log_exception(err)
            BE_host = os.getenv("URL_BE_NESTJS")
            if BE_host:
                webhook_url = f"{BE_host}/classroom-activities/ai/webhook"
                response = AiJobResponseServices.generate_failed_response(
                    request_dto,
                    type=WebhookEvent.READING_TRUE_FALSE_CLASSROOM_GENERATED.value,
                    errorMessage=str(err),
                )
                WebhookServices.send_data_to_webhook(
                    request_dto=response,
                    webhook_url=webhook_url,
                    label="generate_classroom_reading_true_false error",
                )
            return None

    def generate_listening_image_mc(
        self,
        listening_image_dto: GenerateListeningImageMcClassroomDto,
        request_dto: RequestDataDto,
    ) -> dict:
        """
        Generate listening image multiple choice questions for classroom activities.
        Students listen to audio and select the matching image.

        Args:
            listening_image_dto: DTO containing listening image MC generation parameters
            request_dto: Request data DTO

        Returns:
            dict: Generated listening image MC questions in the specified JSON format
        """
        try:
            DebugUtils.log_on_demand(
                "generate_classroom_listening_image_mc", listening_image_dto, toggle=False
            )

            DebugUtils.logger.info(
                f"generate_classroom_listening_image_mc called for topic: {listening_image_dto.prompt}"
            )
            # Build the prompt using the listening image MC builder function
            built_prompt = (
                PromptUtilsClassroomActivity.build_prompt_for_classroom_listening_image_mc(
                    prompt=listening_image_dto.prompt,
                    number_of_questions=listening_image_dto.number_of_questions,
                    number_of_answers=listening_image_dto.number_of_answers,
                    course_language_name=listening_image_dto.course_language_name,
                    instructional_language_name=listening_image_dto.instructional_language_name,
                    level=listening_image_dto.level,
                )
            )

            # Call AI service
            chat_service = AiManagementServices()
            system_message = f"You are an expert language educator creating listening comprehension exercises with image matching for {listening_image_dto.course_language_name}. You only respond in json format"
            result = chat_service.single_exchange(built_prompt, system_message)

            # Clean and validate the result
            cleaned_data = JsonUtils.clean_return_ai_data(result)

            # Send successful response to webhook if configured
            BE_host = os.getenv("URL_BE_NESTJS")
            if BE_host:
                webhook_url = f"{BE_host}/classroom-activities/ai/webhook"

                response_data = AiJobResponseServices.generate_completed_response(
                    request_dto,
                    type=WebhookEvent.IMAGE_MC_CLASSROOM_GENERATED.value,
                    data=cleaned_data,
                )
                print("response_data", response_data)

                WebhookServices.send_data_to_webhook(
                    request_dto=response_data,
                    webhook_url=webhook_url,
                    label="generate_classroom_listening_image_mc success",
                )

        except Exception as err:
            ExceptionUtils.log_exception(err)
            BE_host = os.getenv("URL_BE_NESTJS")
            if BE_host:
                webhook_url = f"{BE_host}/classroom-activities/ai/webhook"
                response = AiJobResponseServices.generate_failed_response(
                    request_dto,
                    type=WebhookEvent.IMAGE_MC_CLASSROOM_GENERATED.value,
                    errorMessage=str(err),
                )
                WebhookServices.send_data_to_webhook(
                    request_dto=response,
                    webhook_url=webhook_url,
                    label="generate_classroom_listening_image_mc error",
                )
            return None
