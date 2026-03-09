import os

from django.http import JsonResponse
import requests
from rest_framework import status
from rest_framework.decorators import api_view, authentication_classes
from rest_framework.response import Response

from apps.ai.api.serializers.requests_serializer import RequestSerializer
from apps.ai.authentications.custom_basic_auth import CustomBasicAuth
from apps.ai.constants.enums import AIJobEvent, AIJobEventStatus, WebhookEvent
from apps.ai.queues import image_main_queue
from apps.ai.services.ai_job_response_services import AiJobResponseServices
from apps.ai.services.webhook_services import WebhookServices
from apps.ai.utils.debug_utils import DebugUtils


@api_view(["POST"])
@authentication_classes([CustomBasicAuth])
def generate_image(request: requests.Request):
    DebugUtils.log_on_demand("generate_image", request.data, toggle=False)

    serializer = RequestSerializer(data=request.data)

    if not serializer.is_valid():
        BE_host = os.getenv("URL_BE_NESTJS")
        webhook_url = f"{BE_host}/ai-job/webhook"

        response = AiJobResponseServices.generate_failed_response(
            request_dto=request.data,
            type=WebhookEvent.IMAGE_GENERATED,
            errorMessage=str(serializer.errors),
        )
        WebhookServices.send_data_to_webhook(
            request_dto=response, webhook_url=webhook_url, label="generate_image invalid serializer"
        )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    request_dto = serializer.create()
    request_dto.event_history[AIJobEvent.RECEIVE_FROM_BE.value] = AIJobEventStatus.COMPLETE.value
    DebugUtils.log_on_demand("generate_image", request_dto.ai_task_inputs, toggle=False)

    image_main_queue.add_task(request_dto)

    return JsonResponse({}, status=status.HTTP_200_OK)
