from rest_framework import serializers
from apps.ai.api.dtos.polly_generate_voice_dto import *
from apps.ai.services.voice_provider_services import VoiceId

class PollyGenerateVoiceSerializer(serializers.Serializer):


    engine = serializers.ChoiceField(choices = [choice.name for choice in PollyVoiceEngine], default = PollyVoiceEngine.STANDARD.name, required = False)
    output_format = serializers.ChoiceField(choices = [choice.name for choice in PollyVoiceOutputFormat], default = PollyVoiceOutputFormat.MP3.name, required = False)
    sample_rate = serializers.ChoiceField(choices = [choice.name for choice in PollyVoiceSampleRate], default = PollyVoiceSampleRate.SAMPLE_RATE_24000.name, required = False)
    text_type = serializers.ChoiceField(choices = [choice.name for choice in PollyTextType], default = PollyTextType.SSML.name, required = False)
    volume = serializers.ChoiceField(choices = [choice.name for choice in PollyVoiceVolume], default = PollyVoiceVolume.DEFAULT.name, required = False)
    speed_rate = serializers.IntegerField(default = 100, required = False)
    
    course_data = serializers.DictField(required=True)
    assistant_data = serializers.DictField(required=True) 
    metadata = serializers.DictField(required = True)
    ai_task_inputs = serializers.DictField(required = True)
        
    class Meta:
        model = PollyGenerateVoiceDto
        fields = '__all__'
        
    def create(self):
        engine = self.validated_data.get('engine', PollyVoiceEngine.STANDARD.name)
        output_format = self.validated_data.get('output_format', PollyVoiceOutputFormat.MP3.name)
        sample_rate = self.validated_data.get('sample_rate', PollyVoiceSampleRate.SAMPLE_RATE_24000.name)
        text_type = self.validated_data.get('text_type', PollyTextType.SSML.name)
        volume = self.validated_data.get('volume', PollyVoiceVolume.DEFAULT.name)
        speed_rate = self.validated_data.get('speed_rate', 100)
        course_data = self.validated_data.get('course_data')
        assistant_data = self.validated_data.get('assistant_data')
        metadata = self.validated_data.get('metadata')
        ai_task_inputs = self.validated_data.get('ai_task_inputs')

        return PollyGenerateVoiceDto(
            text = ai_task_inputs['text'],
            engine = PollyVoiceEngine[engine],
            output_format = PollyVoiceOutputFormat[output_format],
            sample_rate = PollyVoiceSampleRate[sample_rate],
            text_type = PollyTextType[text_type],
            voice_id = ai_task_inputs['voiceId'],
            volume = PollyVoiceVolume[volume],
            speed_rate = speed_rate,
            metadata = metadata,
            assistant_data = assistant_data,
            course_data = course_data
        )
        
    def validate_engine(self, data):
        value = data
        if not isinstance(value, str):
            value = data.name
            
        if value not in [choice.name for choice in PollyVoiceEngine]:
            raise serializers.ValidationError("AI engine does not support")
        return data
    
    def validate_output_format(self, data):
        value = data
        if not isinstance(value, str):
            value = data.name
            
        if value not in [choice.name for choice in PollyVoiceOutputFormat]:
            raise serializers.ValidationError("AI output format does not support")
        return data
    
    def validate_sample_rate(self, data):
        value = data
        if not isinstance(value, str):
            value = data.name
            
        if value not in [choice.name for choice in PollyVoiceSampleRate]:
            raise serializers.ValidationError("AI sample rate does not support")
        return data
    
    def validate_text_type(self, data):
        value = data
        if not isinstance(value, str):
            value = data.name
            
        if value not in [choice.name for choice in PollyTextType]:
            raise serializers.ValidationError("AI text type does not support")
        return data
    
    
    def validate_volume(self, data):
        value = data
        if not isinstance(value, str):
            value = data.name
            
        if value not in [choice.name for choice in PollyVoiceVolume]:
            raise serializers.ValidationError("AI volume does not support")
        return data
    
    def validate_speed_rate(self, value):
        min_speed_rate = 20
        max_speed_rate = 200
        
        if value is not None and (value < min_speed_rate or value > max_speed_rate):
            raise serializers.ValidationError(f"AI speed rate must be between {min_speed_rate} and {max_speed_rate}")
        return value