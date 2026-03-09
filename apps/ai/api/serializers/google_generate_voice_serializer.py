from rest_framework import serializers
from apps.ai.api.dtos.google_generate_voice_dto import GoogleGenerateVoiceDto
from apps.ai.api.dtos.polly_generate_voice_dto import *
from apps.ai.services.voice_provider_services import VoiceId

class GoogleGenerateVoiceSerializer(serializers.Serializer):
    text = serializers.CharField(max_length = 4096, required = True)
    voice_id = serializers.CharField( required = True)
    
    course_data = serializers.DictField(required=False)
    assistant_data = serializers.DictField(required=False) 
    metadata = serializers.DictField(required = False)
    


        
    def create(self):
        text = serializers.CharField(max_length = 4096, required = True)
        voice_id = serializers.CharField( required = True)
        
        course_data = self.validated_data.get('course_data')
        assistant_data = self.validated_data.get('assistant_data')
        metadata = self.validated_data.get('metadata')
        

        return GoogleGenerateVoiceDto(
            text = self.validated_data.get('text'),
            voice_id = self.validated_data.get('voice_id'),
            
            metadata = metadata,
            assistant_data = assistant_data,
            course_data = course_data

        )
        
    