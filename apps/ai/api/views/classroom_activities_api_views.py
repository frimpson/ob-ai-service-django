import os
import threading

from django.http import JsonResponse
import requests
from rest_framework import status
from rest_framework.decorators import api_view, authentication_classes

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
from apps.ai.api.serializers.requests_serializer import RequestSerializer
from apps.ai.authentications.custom_basic_auth import CustomBasicAuth
from apps.ai.constants.enums import WebhookEvent
from apps.ai.services.ai_job_response_services import AiJobResponseServices
from apps.ai.services.classroom_activities_services import ClassroomActivitiesServices
from apps.ai.services.webhook_services import WebhookServices
from apps.ai.utils.debug_utils import DebugUtils
from apps.ai.utils.exception_utils import ExceptionUtils


def _generate_classroom_activity(request: requests.Request, webhook_event: WebhookEvent, activity_type: str):
    """
    Generic function to handle classroom activity generation requests

    Args:
        request: The HTTP request
        webhook_event: The webhook event type for this activity
        activity_type: The type of activity (e.g., "flashcards", "lesson_input")

    Returns:
        JsonResponse: The response
    """
    try:
        serializer = RequestSerializer(data=request.data)

        if not serializer.is_valid():
            ExceptionUtils.log_error_message(f"Error serializing request: {serializer.errors}")
            return JsonResponse(
                {"error": "Invalid request data", "details": serializer.errors},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Create DTO from validated data
        request_dto = serializer.create()
        # Create DTO from ai_task_inputs dictionary
        ai_task_inputs = request_dto.ai_task_inputs
        course_data = request_dto.course_data
        # Create appropriate DTO based on activity type
        classroom_activities_service = ClassroomActivitiesServices()
        if activity_type == "flashcards":
            activity_dto = GenerateFlashcardsClassroomDto(
                prompt=ai_task_inputs.get("prompt"),
                number_of_cards=ai_task_inputs.get("numberOfCards"),
                include_images=ai_task_inputs.get("includeImages"),
                level=ai_task_inputs.get("level"),
                course_language_name=course_data.get("courseLanguageName"),
                instructional_language_name=course_data.get("instructionalLanguageName"),
            )
            DebugUtils.logger.info(
                f"Generating {activity_dto.number_of_cards} flashcards for topic: {activity_dto.prompt}"
            )
            target_func = classroom_activities_service.generate_flashcards
        elif activity_type == "lesson_input":
            activity_dto = GenerateFlashcardsClassroomDto(
                prompt=ai_task_inputs.get("prompt"),
                number_of_cards=ai_task_inputs.get("numberOfCards"),
                include_images=ai_task_inputs.get("includeImages"),
                level=ai_task_inputs.get("level"),
                course_language_name=course_data.get("courseLanguageName"),
                instructional_language_name=course_data.get("instructionalLanguageName"),
            )
            DebugUtils.logger.info(
                f"Generating {activity_dto.number_of_cards} lesson input items for topic: {activity_dto.prompt}"
            )
            target_func = classroom_activities_service.generate_lesson_input
        elif activity_type == "multiple_choice":
            activity_dto = GenerateMultipleChoiceClassroomDto(
                prompt=ai_task_inputs.get("prompt"),
                number_of_questions=ai_task_inputs.get("numberOfQuestions"),
                level=ai_task_inputs.get("level"),
                course_language_name=course_data.get("courseLanguageName"),
                instructional_language_name=course_data.get("instructionalLanguageName"),
            )
            DebugUtils.logger.info(
                f"Generating {activity_dto.number_of_questions} multiple choice questions for topic: {activity_dto.prompt}"
            )
            target_func = classroom_activities_service.generate_multiple_choice
        elif activity_type == "true_false":
            activity_dto = GenerateMultipleChoiceClassroomDto(
                prompt=ai_task_inputs.get("prompt"),
                number_of_questions=ai_task_inputs.get("numberOfQuestions"),
                level=ai_task_inputs.get("level"),
                course_language_name=course_data.get("courseLanguageName"),
                instructional_language_name=course_data.get("instructionalLanguageName"),
            )
            DebugUtils.logger.info(
                f"Generating {activity_dto.number_of_questions} true/false questions for topic: {activity_dto.prompt}"
            )
            target_func = classroom_activities_service.generate_true_false
        elif activity_type == "listening_image_mc":
            activity_dto = GenerateListeningImageMcClassroomDto(
                prompt=ai_task_inputs.get("prompt"),
                number_of_questions=ai_task_inputs.get("numberOfQuestions"),
                number_of_answers=ai_task_inputs.get("numberOfAnswers"),
                level=ai_task_inputs.get("level"),
                course_language_name=course_data.get("courseLanguageName"),
                course_language_id=course_data.get("courseLanguageId"),
                instructional_language_name=course_data.get("instructionalLanguageName"),
            )
            DebugUtils.logger.info(
                f"Generating {activity_dto.number_of_questions} listening image MC questions for topic: {activity_dto.prompt}"
            )
            target_func = classroom_activities_service.generate_listening_image_mc
        elif activity_type == "reading_true_false":
            activity_dto = GenerateReadingTrueFalseClassroomDto(
                prompt=ai_task_inputs.get("prompt"),
                number_of_items=ai_task_inputs.get("numberOfItems", 1),
                number_of_questions=ai_task_inputs.get("numberOfQuestions"),
                include_images=ai_task_inputs.get("includeImages", "later"),
                level=ai_task_inputs.get("level"),
                course_language_name=course_data.get("courseLanguageName"),
                instructional_language_name=course_data.get("instructionalLanguageName"),
            )
            DebugUtils.logger.info(
                f"Generating {activity_dto.number_of_items} items with {activity_dto.number_of_questions} questions each for topic: {activity_dto.prompt}"
            )
            target_func = classroom_activities_service.generate_reading_true_false
        else:
            raise ValueError(f"Unknown activity type: {activity_type}")

        threading.Thread(
            target=target_func,
            args=(activity_dto, request_dto),
        ).start()

        return JsonResponse({}, status=status.HTTP_200_OK)

    except Exception as e:
        ExceptionUtils.log_exception(e)

        # Send error to webhook
        BE_host = os.getenv("URL_BE_NESTJS")
        if BE_host:
            webhook_url = f"{BE_host}/classroom-activities/ai/webhook"

            response = AiJobResponseServices.generate_failed_response(
                request_dto=request.data if hasattr(request, "data") else {},
                type=webhook_event,
                errorMessage=str(e),
            )
            WebhookServices.send_data_to_webhook(
                request_dto=response,
                webhook_url=webhook_url,
                label=f"generate_classroom_{activity_type} exception",
            )

        return JsonResponse(
            {"error": "Internal server error", "details": str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )


@api_view(["POST"])
@authentication_classes([CustomBasicAuth])
def generate_classroom_flashcards(request: requests.Request):
    """Generate flashcards for classroom activities"""
    return _generate_classroom_activity(
        request, WebhookEvent.FLASHCARD_CLASSROOM_GENERATED, "flashcards"
    )


@api_view(["POST"])
@authentication_classes([CustomBasicAuth])
def generate_classroom_lesson_input(request: requests.Request):
    """Generate lesson input (words and phrases) for classroom activities"""
    return _generate_classroom_activity(
        request, WebhookEvent.LESSON_INPUT_CLASSROOM_GENERATED, "lesson_input"
    )


@api_view(["POST"])
@authentication_classes([CustomBasicAuth])
def generate_classroom_multiple_choice(request: requests.Request):
    """Generate multiple choice questions for classroom activities"""
    return _generate_classroom_activity(
        request, WebhookEvent.MULTIPLE_CHOICE_CLASSROOM_GENERATED, "multiple_choice"
    )


@api_view(["POST"])
@authentication_classes([CustomBasicAuth])
def generate_classroom_true_false(request: requests.Request):
    """Generate true/false questions for classroom activities"""
    return _generate_classroom_activity(
        request, WebhookEvent.TRUE_FALSE_CLASSROOM_GENERATED, "true_false"
    )


@api_view(["POST"])
@authentication_classes([CustomBasicAuth])
def generate_classroom_listening_image_mc(request: requests.Request):
    """Generate listening image multiple choice questions for classroom activities"""
    return _generate_classroom_activity(
        request, WebhookEvent.IMAGE_MC_CLASSROOM_GENERATED, "listening_image_mc"
    )


@api_view(["POST"])
@authentication_classes([CustomBasicAuth])
def generate_classroom_reading_true_false(request: requests.Request):
    """Generate reading comprehension true/false questions for classroom activities"""
    return _generate_classroom_activity(
        request, WebhookEvent.READING_TRUE_FALSE_CLASSROOM_GENERATED, "reading_true_false"
    )
