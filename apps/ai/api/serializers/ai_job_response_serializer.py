from rest_framework import serializers
from apps.ai.api.dtos.ai_job_response_dto import *
from apps.ai.constants.enums import WebhookEvent
class AiJobResponseSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices = [choice for choice in AiJobResponseStatus], required = True)
    type = serializers.ChoiceField(choices = [choice for choice in WebhookEvent], required = True)
    metadata = serializers.DictField(required = False)
    course_data = serializers.DictField(required=False)  
    assistant_data = serializers.DictField(required=False)  
    data = serializers.DictField(required = False)
    error = serializers.CharField(required = False, allow_blank=True)
    
    
    def validate_status(self, value):
        if isinstance(value, str):
            try:
                value = AiJobResponseStatus[value]
            except KeyError:
                raise serializers.ValidationError(f"Invalid status value: {value}")
        return value

    def validate_type(self, value):
        if isinstance(value, str):
            try:
                value = WebhookEvent[value]
            except KeyError:
                raise serializers.ValidationError(f"Invalid type value: {value}")
        return value

        
    def create(self, validated_data):      
        return AiJobResponseDto(**validated_data)
    
    def to_representation(self, instance):
        res = super().to_representation(instance)
        res['status'] = AiJobResponseStatus(res['status']).value
        res['type'] = WebhookEvent(res['type']).value
        return res