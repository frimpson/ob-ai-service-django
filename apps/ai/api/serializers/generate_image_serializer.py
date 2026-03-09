from rest_framework import serializers
from apps.ai.api.dtos.generate_image_dto import *

class GenerateImageSerializer(serializers.Serializer):
    prompt = serializers.CharField(required = True)
    uuid = serializers.CharField(required = True),
    model = serializers.ChoiceField(choices = [choice.name for choice in AiImageModel], default = AiImageModel.V3.name, required = False)
    image_count = serializers.IntegerField(default = 4, required = False)
    size = serializers.ChoiceField(choices = [choice.name for choice in ImageSize], default = ImageSize.LARGE.name, required = False)
    style = serializers.CharField(default = None, required = False)    
    
    def create(self):
        prompt = self.validated_data.get('prompt')
        uuid = self.validated_data.get('uuid')
        model = self.validated_data.get('model', AiImageModel.V3.name)
        image_count = self.validated_data.get('image_count', 1)
        size = self.validated_data.get('size', ImageSize.LARGE.name)
        style = self.validated_data.get('style', None)

        return GenerateImageDto(
            prompt = prompt,
            uuid = uuid,
            model = AiImageModel[model],
            imageCount = image_count,
            size = ImageSize[size],
            style = style
        )