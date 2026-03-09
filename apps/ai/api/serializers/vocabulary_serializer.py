from rest_framework import serializers
from apps.ai.api.dtos.vocabulary_dto import *
class VocabularySerializer(serializers.Serializer):
    index = serializers.IntegerField(required = True)
    value = serializers.CharField(required = True)
    explanation = serializers.CharField(required = False, allow_blank=True)
    voice_id = serializers.ChoiceField(choices = [choice.name for choice in PollyVoiceId], required = False)
    part_of_speech = serializers.CharField(required = False)
    neural_voice = serializers.BooleanField(required = False)
    standard_voice = serializers.BooleanField(required = False)
    long_form_voice = serializers.BooleanField(required = False)
    jsonData = serializers.JSONField(required = False)
    
    def create(self):
        validated_data = self.validated_data
        voice_id = validated_data.get('voice_id'),
        voice =  PollyVoiceId[validated_data['voice_id']] if 'voice_id' in validated_data is not None else None
        
        return VocabularyDto(
            index = validated_data.get('index'),
            value = validated_data.get('value'),
            explanation = validated_data.get('explanation', ''),
            voice_id = voice,
            neural_voice = validated_data.get('neural_voice'),
            standard_voice = validated_data.get('standard_voice'),
            long_form_voice = validated_data.get('long_form_voice'),
            part_of_speech = validated_data.get('part_of_speech'),
            jsonData = validated_data.get('jsonData', {})
            
        )