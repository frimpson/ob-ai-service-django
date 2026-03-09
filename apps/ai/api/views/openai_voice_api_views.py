from rest_framework.response import Response
from rest_framework import status
from rest_framework.decorators import api_view, authentication_classes
from apps.ai.api.serializers.openai_generate_voice_serializer import OpenAIGenerateVoiceSerializer
from apps.ai.authentications.custom_basic_auth import CustomBasicAuth
from apps.ai.services.openai_voice_services import OpenAIVoiceServices
from django.http import HttpResponse
    
@api_view(['POST'])
@authentication_classes([CustomBasicAuth])
def generate_voice(request):
    serializer = OpenAIGenerateVoiceSerializer(data = request.data)

    if not serializer.is_valid():
        return Response(serializer.errors, status = status.HTTP_400_BAD_REQUEST)
    
    dto = serializer.create()
    voice = OpenAIVoiceServices().generate_voice(dto = dto)
    
    return HttpResponse(voice, status = status.HTTP_200_OK, content_type='audio/mpeg')