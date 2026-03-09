from rest_framework import serializers
from apps.ai.api.dtos.generate_dialog_dto import GenerateDialogDto



class GenerateDialogSerializer(serializers.Serializer):
    assistant_id = serializers.CharField(required = True)
    uuid = serializers.CharField(required = True)
    thread_id = serializers.CharField(required = True)
    lesson_content = serializers.CharField(required = True)
    character_num = serializers.IntegerField(required = False, default = 2)
    context = serializers.CharField(required = True)
    
    dialog_lines = serializers.ListField(
        child = serializers.CharField(),
        default = []
    )

    target_language = serializers.CharField(required = False)
    instructional_language = serializers.CharField(required = False)
    initial_prompt = serializers.CharField(required = False)
    metadata = serializers.DictField(required = False)
    course_data = serializers.DictField(required=False)
    assistant_data = serializers.DictField(required=False)  
        
    def create(self):
        uuid = self.validated_data.get('uuid')
        assistant_id = self.validated_data.get('assistant_id')
        thread_id = self.validated_data.get('thread_id')
        lesson_content = self.validated_data.get('lesson_content')
        character_num = self.validated_data.get('character_num')
        context = self.validated_data.get('context')
        dialog_lines = self.validated_data.get('dialog_lines')
        target_language = self.validated_data.get('target_language')
        instructional_language = self.validated_data.get('instructional_language')
        initial_prompt = self.validated_data.get('initial_prompt')
        metadata = self.validated_data.get('metadata')
        course_data = self.validated_data.get('course_data')
        assistant_data = self.validated_data.get('assistant_data')
                
        return GenerateDialogDto(
            assistant_id = assistant_id,
            uuid= uuid,
            thread_id = thread_id,
            lesson_content = lesson_content,
            character_num = character_num,
            context = context,
            dialog_lines = dialog_lines,
            target_language = target_language,
            instructional_language = instructional_language,
            initial_prompt = initial_prompt,
            metadata = metadata,
            assistant_data = assistant_data,
            course_data = course_data
        )