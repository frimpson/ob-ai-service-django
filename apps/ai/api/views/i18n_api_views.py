from django.http import JsonResponse
import requests
from rest_framework import status
from rest_framework.decorators import api_view, authentication_classes
from apps.ai.api.serializers.requests_serializer import RequestSerializer
from apps.ai.authentications.custom_basic_auth import CustomBasicAuth
from apps.ai.utils.debug_utils import DebugUtils
from apps.ai.services.i18n_service import I18nService


@api_view(['POST'])
@authentication_classes([CustomBasicAuth])
def translate_i18n_json(request: requests.Request):
    DebugUtils.log_on_demand('generate_reading_placement',request.data, toggle=False )
    serializer = RequestSerializer(data = request.data)
            
    if not serializer.is_valid():
        return JsonResponse({}, status = status.HTTP_400_BAD_REQUEST)
            
    request_dto = serializer.create()
    
    i18n_service = I18nService()
    result = i18n_service.generate_i18n(request_dto)
    DebugUtils.log_on_demand('translate_i18n_json result', result, toggle=False)
    if result is None:
        return JsonResponse({}, status = status.HTTP_500_INTERNAL_SERVER_ERROR)
    return JsonResponse(result, status = status.HTTP_200_OK)
