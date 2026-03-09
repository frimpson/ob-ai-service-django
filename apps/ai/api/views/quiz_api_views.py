import os
from django.http import JsonResponse
import requests
from rest_framework.decorators import api_view, authentication_classes
from rest_framework import status

from apps.ai.api.dtos.request_data_dto import RequestDataDto
from apps.ai.api.serializers.requests_serializer import RequestSerializer
from apps.ai.authentications.custom_basic_auth import CustomBasicAuth
from apps.ai.constants.enums import WebhookEvent
from apps.ai.services.ai_job_response_services import AiJobResponseServices
from apps.ai.services.quiz_services import QuizServices
from apps.ai.services.webhook_services import WebhookServices
from apps.ai.utils.debug_utils import DebugUtils
from apps.ai.utils.exception_utils import ExceptionUtils


def serialize_request(request: requests.Request, debug_label: str, webhook_event: WebhookEvent) -> RequestDataDto:
    """
    Serialize and validate request following activity_api_views pattern
    """
    try:
        serializer = RequestSerializer(data=request.data)
        
        if not serializer.is_valid():
            BE_host = os.getenv('URL_BE_NESTJS')
            webhook_url = f'{BE_host}/student2student/quiz/ai/webhook'
            
            response = AiJobResponseServices.generate_failed_response(
                request_dto=request.data,
                type=webhook_event,
                errorMessage=str(serializer.errors)
            )
            WebhookServices.send_data_to_webhook(
                request_dto=response,
                webhook_url=webhook_url,
                label=f'{debug_label} invalid serializer'
            )
            ExceptionUtils.log_error_message(f"Error serializing request: {serializer.errors}")
            raise Exception(f"Error serializing request: {serializer.errors}")
        
        request_dto = serializer.create()
        return request_dto
    except Exception as err:
        raise err


@api_view(['POST'])
@authentication_classes([CustomBasicAuth])
def generate_quiz_questions(request: requests.Request):
    """
    Generate quiz questions using AI
    Endpoint: POST /quiz/generate-questions
    Following activity_api_views pattern
    """
    try:
        request_dto = serialize_request(request, 'generate_quiz_questions', WebhookEvent.QUIZ_QUESTIONS_GENERATED)
        
        quiz_services = QuizServices()
        quiz_services.generate_and_response_quiz_result_to_webhook(request_dto)
        
        return JsonResponse({}, status=status.HTTP_200_OK)
    except Exception as e:
        ExceptionUtils.log_exception(e)
        return JsonResponse({}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

