import os
import threading
from django.http import JsonResponse
import requests
from rest_framework.response import Response
from rest_framework.decorators import api_view, authentication_classes
from rest_framework import status
from rest_framework.decorators import api_view
from apps.ai.utils.course_usage_utils import is_conversation_course
from apps.ai.api.serializers.generate_image_serializer import GenerateImageSerializer
from apps.ai.api.serializers.requests_serializer import RequestSerializer
from apps.ai.authentications.custom_basic_auth import CustomBasicAuth
from apps.ai.constants.enums import Usage, WebhookEvent
from apps.ai.constants.enums import AIJobEventStatus, AIJobEvent
from apps.ai.services.ai_job_response_services import AiJobResponseServices
from apps.ai.services.image_services import ImageServices
from apps.ai.services.vocabulary_services import VocabularyServices
from apps.ai.services.webhook_services import WebhookServices
from apps.ai.utils.debug_utils import DebugUtils

@api_view(['POST'])
@authentication_classes([CustomBasicAuth])
def generate_vocab_and_phrases(request: requests.Request):
    DebugUtils.log_on_demand('generate_vocab_and_phrases', request.data, toggle=False)
    serializer = RequestSerializer(data = request.data)

    if not serializer.is_valid():
        return failed_case()

    request_dto = serializer.create()
    request_dto.event_history[AIJobEvent.RECEIVE_FROM_BE.value] = AIJobEventStatus.COMPLETE.value
    DebugUtils.event_history('generate_image view', request_dto, toggle=False)
    vocabulary_service = VocabularyServices()  # Create an instance of VocabularyServices
    if is_conversation_course(request_dto.course_data['usage']):
        threading.Thread(target = vocabulary_service.response_vocab_augmentation_to_webhook, kwargs = {'request_dto': request_dto}).start()

    return JsonResponse({}, status = status.HTTP_200_OK)

@api_view(['POST'])
@authentication_classes([CustomBasicAuth])
def generate_input_translation(request: requests.Request):
    DebugUtils.log_on_demand('generate_input_translation', request.data, toggle=False)
    serializer = RequestSerializer(data = request.data)
    if not serializer.is_valid():
        return failed_case(serializer, request)
    request_dto = serializer.create()
    request_dto.event_history[AIJobEvent.RECEIVE_FROM_BE.value] = AIJobEventStatus.COMPLETE.value
    vocabulary_service = VocabularyServices()  # Create an instance of VocabularyServices
    generated_translations = vocabulary_service.generate_translations(request_dto)
    return JsonResponse(generated_translations, status = status.HTTP_200_OK)
    
    
def failed_case(serializer: RequestSerializer, request: requests.Request):
        BE_host = os.getenv('URL_BE_NESTJS')
        webhook_url = f'{BE_host}/ai-job/webhook'
        
        response = AiJobResponseServices.generate_failed_response(
            request_dto = request.data, 
            type = WebhookEvent.VOCABULARY_AUGMENTED,
            errorMessage = str(serializer.errors)
        )
        WebhookServices.send_data_to_webhook(request_dto = response, webhook_url = webhook_url, label = 'generate_image invalid serializer')
        return Response(serializer.errors, status = status.HTTP_400_BAD_REQUEST)
