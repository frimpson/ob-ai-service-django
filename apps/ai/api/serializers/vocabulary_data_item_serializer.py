from rest_framework import serializers
from apps.ai.api.dtos.vocabulary_data_item_dto import VocabularyDataItemDto


class VocabularyDataItemSerializer(serializers.Serializer):
    index = serializers.IntegerField(required=True)
    jsonData = serializers.JSONField(required=True)

    def create(self):
        validated_data = self.validated_data
        
        return VocabularyDataItemDto(
            index=validated_data.get('index'),
            jsonData=validated_data.get('jsonData', {})
        )

