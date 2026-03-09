from rest_framework import serializers
from apps.ai.api.dtos.dialog_dto import DialogDto
from apps.ai.api.serializers.dialog_line_serializer import DialogLineSerializer
from apps.ai.api.serializers.vocabulary_wrapper_serializer import VocabularyWrapperSerializer

class DialogSerializer(serializers.Serializer):
    context = serializers.CharField(required = False)
    introduction = serializers.CharField(required = False)
    index = serializers.IntegerField(required = True)
    lines = serializers.ListField(child = DialogLineSerializer(), required = True)
    vocabularies = VocabularyWrapperSerializer(required = True)
            
    def create(self):
        validated_data = self.validated_data
        lines_data = validated_data.pop('lines', [])
        vocabularies_data = validated_data.pop('vocabularies', {})
        
        dialog_lines = []
        
        for line_data in lines_data:
            dialog_line_serializer = DialogLineSerializer(data = line_data)
            if dialog_line_serializer.is_valid():
                line_data = dialog_line_serializer.create()
                line_data.voice_id = ""
                dialog_lines.append(line_data)
        
        vocabulary_serializer = VocabularyWrapperSerializer(data = vocabularies_data)
        if vocabulary_serializer.is_valid():
            vocabularies = vocabulary_serializer.create()
        else:
            vocabularies = None
                
        dialog_data = {
            **validated_data,
            'lines': dialog_lines,
            'vocabularies': vocabularies
        }
        
        return DialogDto(**dialog_data)