from rest_framework import serializers
from apps.ai.api.dtos.openai_generate_voice_dto import OpenAIVoiceModel, OpenAIVoiceOption, OpenAIVoiceResponseFormat, OpenAIGenerateVoiceDto

class OpenAIGenerateVoiceSerializer(serializers.Serializer):
    input = serializers.CharField(max_length = 4096, required = True)
    option = serializers.ChoiceField(choices = [choice.name for choice in OpenAIVoiceOption], default = OpenAIVoiceOption.ALLOY.name, required = False)
    model = serializers.ChoiceField(choices = [choice.name for choice in OpenAIVoiceModel], default = OpenAIVoiceModel.TTS1.name, required = False)
    response_format = serializers.ChoiceField(choices = [choice.name for choice in OpenAIVoiceResponseFormat], default = OpenAIVoiceResponseFormat.MP3.name, required = False)
    speed = serializers.IntegerField(default = 1, required = False)
    
    class Meta:
        model = OpenAIGenerateVoiceDto
        fields = ['input', 'option', 'model', 'response_format', 'speed']
        
    def create(self):
        input_text = self.validated_data['input']
        option = self.validated_data.get('option', OpenAIVoiceOption.ALLOY.name)
        model = self.validated_data.get('model', OpenAIVoiceModel.TTS1.name)
        response_format = self.validated_data.get('response_format', OpenAIVoiceResponseFormat.MP3.name)
        speed = self.validated_data.get('speed', 1)

        return OpenAIGenerateVoiceDto(
            input = input_text,
            option = OpenAIVoiceOption[option], 
            model = OpenAIVoiceModel[model], 
            response_format = OpenAIVoiceResponseFormat[response_format],
            speed = speed
        )
        
    def validate_option(self, data):
        value = data
        if not isinstance(value, str):
            value = data.name
            
        if value not in [choice.name for choice in OpenAIVoiceOption]:
            raise serializers.ValidationError("AI option does not support")
        return data
    
    def validate_model(self, data):
        value = data
        if not isinstance(value, str):
            value = data.name
            
        if value not in [choice.name for choice in OpenAIVoiceModel]:
            raise serializers.ValidationError("AI model does not support")
        return data
    
    def validate_response_format(self, data):
        value = data
        if not isinstance(value, str):
            value = data.name
            
        if value not in [choice.name for choice in OpenAIVoiceResponseFormat]:
            raise serializers.ValidationError("AI response format does not support")
        return data
    
    def validate_speed(self, value):
        min_speed = 0.25
        max_speed = 1
        
        if value is not None and (value < min_speed or value > max_speed):
            raise serializers.ValidationError(f"AI speed must be between {min_speed} and {max_speed}")
        return value