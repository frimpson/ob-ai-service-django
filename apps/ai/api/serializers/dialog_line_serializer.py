from rest_framework import serializers
from apps.ai.api.dtos.dialog_line_dto import *
class DialogLineSerializer(serializers.Serializer):
    index = serializers.IntegerField(required = True)
    content = serializers.CharField(required = True)
    speaker_id = serializers.CharField(required = True)
    gender = serializers.CharField(required = True)
    voice_id = serializers.CharField(required = False)
    # allow empty timestamps when the client does not provide timing data
    start = serializers.CharField(required = False, allow_blank = True)
    end = serializers.CharField(required = False, allow_blank = True)



    def create(self):
        validated_data = self.validated_data
        
        return DialogLineDto(
            index = validated_data.get('index'),
            content = validated_data.get('content'),
            speaker_id = validated_data.get('speaker_id'),
            gender = validated_data.get('gender'),
            voice_id = validated_data.get('voice_id', ''),
            start = validated_data.get('start', ''),
            end = validated_data.get('end', '')
        )
        
