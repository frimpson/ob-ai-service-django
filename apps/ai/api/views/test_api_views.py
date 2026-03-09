import threading
from django.http import JsonResponse
import requests
from rest_framework import status
from rest_framework.decorators import api_view, authentication_classes
from apps.ai.api.dtos.ai_job_response_dto import AiJobResponseStatus
from apps.ai.api.serializers.requests_serializer import RequestSerializer
from apps.ai.authentications.custom_basic_auth import CustomBasicAuth
from apps.ai.constants.enums import WebhookEvent
from apps.ai.services.ai_job_response_services import AiJobResponseServices
from apps.ai.services.lesson_evaluation_services import LessonEvaluationServices
from apps.ai.services.placement_services import PlacementServices
from apps.ai.services.webhook_services import WebhookServices
from apps.ai.utils.debug_utils import DebugUtils
from apps.ai.utils.exception_utils import ExceptionUtils


@api_view(['POST'])
@authentication_classes([CustomBasicAuth])
def generate_reading_placement(request: requests.Request):
    DebugUtils.log_on_demand('generate_reading_placement',request.data, toggle=False )
    serializer = RequestSerializer(data = request.data)
            
    if not serializer.is_valid():
        response = AiJobResponseServices.generate_failed_response(
            request_dto = request.data,
            type = WebhookEvent.LISTENING_PLACEMENT_GENERATED,
            errorMessage = str(serializer.errors)
        )
        ExceptionUtils.log_error_message(f'GenerateListeningPlacementSerializer failed {serializer.errors}')  
        WebhookServices.send_data_to_webhook(request_dto = response, label = 'generate_listening_placement invalid serializer')
        return JsonResponse({}, status = status.HTTP_200_OK)
            
    request_dto = serializer.create()
    reading_placement_services = PlacementServices(request_dto)
    
    request.data['status'] = AiJobResponseStatus.RUNNING.value
    threading.Thread(target = reading_placement_services.response_running_status_to_webhook, kwargs = {'request_dto': request_dto, 'type': WebhookEvent.READING_PLACEMENT_GENERATED }).start()
    threading.Thread(target = reading_placement_services.response_reading_test_result_to_webhook, kwargs = {'request_dto': request_dto }).start()
    
    return JsonResponse({}, status = status.HTTP_200_OK)



@api_view(['POST'])
@authentication_classes([CustomBasicAuth])
def generate_listening_placement(request: requests.Request):
    DebugUtils.log_on_demand('generate_listening_placement',request.data, toggle=False )

    
    serializer = RequestSerializer(data = request.data)
            
    if not serializer.is_valid():
        response = AiJobResponseServices.generate_failed_response(
            request_dto = request.data,
            type = WebhookEvent.READING_PLACEMENT_GENERATED,
            errorMessage = str(serializer.errors)
        )
        ExceptionUtils.log_error_message(f'GenerateListeningPlacementSerializer failed {serializer.errors}')
            
        WebhookServices.send_data_to_webhook(request_dto = response, label = 'generate_listening_placement invalid serializer')
        return JsonResponse({}, status = status.HTTP_200_OK)
            
    request_dto = serializer.create()
    listening_placement_services = PlacementServices(request_dto)
            
    request.data['status'] = AiJobResponseStatus.RUNNING.value
    threading.Thread(target = listening_placement_services.response_running_status_to_webhook, kwargs = {'request_dto': request_dto, 'type': WebhookEvent.LISTENING_PLACEMENT_GENERATED }).start()
    threading.Thread(target = listening_placement_services.response_listening_placement_result_to_webhook, kwargs = {'request_dto': request_dto }).start()
    
    return JsonResponse({}, status = status.HTTP_200_OK)







@api_view(['POST'])
@authentication_classes([CustomBasicAuth])
def generate_evaluation(request: requests.Request):
    DebugUtils.log_on_demand('generate_evaluation',request.data, toggle=False )
    serializer = RequestSerializer(data = request.data)
            
    if not serializer.is_valid():
        response = AiJobResponseServices.generate_failed_response(
            request_dto = request.data,
            type = WebhookEvent.LESSON_EVALUATION_GENERATED,
            errorMessage = str(serializer.errors)
        )
        ExceptionUtils.log_error_message(f'generate_evaluation failed {serializer.errors}')  
        WebhookServices.send_data_to_webhook(request_dto = response, label = 'generate_reading_evaluation invalid serializer')
        return JsonResponse({}, status = status.HTTP_200_OK)
            
    request_dto = serializer.create()
    evaluation_services = LessonEvaluationServices(request_dto)
    
    request.data['status'] = AiJobResponseStatus.RUNNING.value
    threading.Thread(target = evaluation_services.response_running_status_to_webhook, kwargs = {'request_dto': request_dto, 'type': WebhookEvent.LESSON_EVALUATION_GENERATED }).start()
    threading.Thread(target = evaluation_services.response_dialog_result_to_webhook, kwargs = {'request_dto': request_dto }).start()
    
    return JsonResponse({}, status = status.HTTP_200_OK)

