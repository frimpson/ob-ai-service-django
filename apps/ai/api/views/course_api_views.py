import threading
from django.http import JsonResponse
import requests
from rest_framework import status
from rest_framework.decorators import api_view, authentication_classes
from apps.ai.api.serializers.ai_job_response_serializer import AiJobResponseSerializer
from apps.ai.api.serializers.requests_serializer import RequestSerializer
from apps.ai.authentications.custom_basic_auth import CustomBasicAuth
from apps.ai.constants.enums import AIJobEvent, AIJobEventStatus, WebhookEvent
from apps.ai.services.ai_job_response_services import AiJobResponseServices
from apps.ai.services.course_services import CourseServices
from apps.ai.services.dialog_services import DialogServices
from apps.ai.services.image_services import ImageServices
from apps.ai.services.webhook_services import WebhookServices
from apps.ai.utils.debug_utils import DebugUtils
from apps.ai.utils.exception_utils import ExceptionUtils

@api_view(['POST'])
@authentication_classes([CustomBasicAuth])
def generate_syllabus(request: requests.Request):
    DebugUtils.log_on_demand('generate_syllabus', request.data, toggle=False)
    serializer = RequestSerializer(data = request.data)

    if not serializer.is_valid():
        response = AiJobResponseServices.generate_failed_response(
            request_dto = request.data, 
            type = WebhookEvent.SYLLABUS_GENERATED,
            errorMessage = str(serializer.errors)
        )
        ExceptionUtils.log_error_message(f"generate_syllabus  {str(serializer.errors)}")
            
        WebhookServices.send_data_to_webhook(request_dto = response, label = 'generate_syllabus invalid serializer')
        return JsonResponse({}, status = status.HTTP_200_OK)
    
    request_dto = serializer.create()

    course_services = CourseServices(
        assistant_data = request_dto.assistant_data,
        instructional_language = request_dto.course_data['instructionalLanguageName'],
        lesson_count=request_dto.ai_task_inputs['lessonCount'],
        target_language = request_dto.course_data['courseLanguageName'],
        level = request_dto.course_data['level'],
        prompt = request_dto.ai_task_inputs['prompt'],
        usage = request_dto.course_data['usage']

    )
    
    threading.Thread(target = course_services.response_running_status_to_webhook, kwargs = {'request_data': request_dto }).start()
    threading.Thread(target = course_services.response_syllabus_result_to_webhook, kwargs = {'request_dto': request_dto }).start()

    return JsonResponse({}, status = status.HTTP_200_OK)

@api_view(['POST'])
@authentication_classes([CustomBasicAuth])
def  generate_dialog(request: requests.Request):
    DebugUtils.log_on_demand('generate_dialog', request.data, toggle=False)
    serializer = RequestSerializer(data = request.data)
            
    if not serializer.is_valid():
        response = AiJobResponseServices.generate_failed_response(
            request_dto = request.data,
            type = WebhookEvent.DIALOG_GENERATED,
            errorMessage = str(serializer.errors)
        )
            
        WebhookServices.send_data_to_webhook(request_dto = response, label = 'generate_dialog invalid' )
        return JsonResponse({}, status = status.HTTP_200_OK, label = 'generate_syllabus invalid serializer')
    
    
            
    dto = serializer.create()
    dialog_services = DialogServices( request_dto = dto)
    dto.event_history[AIJobEvent.RECEIVE_FROM_BE.value] = AIJobEventStatus.COMPLETE.value

            
    threading.Thread(target = dialog_services.response_running_status_to_webhook, kwargs = {'request_dto': dto }).start()
    threading.Thread(target = dialog_services.process_dialog_request, kwargs = {'request_dto': dto}).start()
    
    return JsonResponse({}, status = status.HTTP_200_OK)

@api_view(['POST'])
@authentication_classes([CustomBasicAuth])
def  generate_dialog_chat(request: requests.Request):
    DebugUtils.log_on_demand('generate_dialog', request.data, toggle=False)
    serializer = RequestSerializer(data = request.data)
            
    if not serializer.is_valid():
        response = AiJobResponseServices.generate_failed_response(
            request_dto = request.data,
            type = WebhookEvent.DIALOG_GENERATED,
            errorMessage = str(serializer.errors)
        )
            
        WebhookServices.send_data_to_webhook(request_dto = response, label = 'generate_dialog invalid' )
        return JsonResponse({}, status = status.HTTP_200_OK, label = 'generate_syllabus invalid serializer')
    
    
            
    dto = serializer.create()
    dialog_services = DialogServices( request_dto = dto)
    dto.event_history[AIJobEvent.RECEIVE_FROM_BE.value] = AIJobEventStatus.COMPLETE.value

            
    threading.Thread(target = dialog_services.response_running_status_to_webhook, kwargs = {'request_dto': dto }).start()
    threading.Thread(target = dialog_services.process_dialog_request, kwargs = {'request_dto': dto}).start()
    
    return JsonResponse({}, status = status.HTTP_200_OK)

