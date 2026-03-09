from rest_framework import serializers
from apps.ai.api.dtos.vocabulary_wrapper_dto import VocabularyWrapperDto
from apps.ai.api.serializers.vocabulary_data_item_serializer import VocabularyDataItemSerializer


class VocabularyWrapperSerializer(serializers.Serializer):
    instruction = serializers.CharField(required=True)
    index = serializers.IntegerField(required=True)
    type = serializers.CharField(required=True)
    data = serializers.ListField(child=VocabularyDataItemSerializer(), required=True)

    def create(self):
        validated_data = self.validated_data
        data_list = validated_data.pop('data', [])
        
        vocabulary_data_items = []
        
        for item_data in data_list:
            item_serializer = VocabularyDataItemSerializer(data=item_data)
            if item_serializer.is_valid():
                vocabulary_item = item_serializer.create()
                vocabulary_data_items.append(vocabulary_item)
        
        vocabulary_wrapper_data = {
            **validated_data,
            'data': vocabulary_data_items
        }
        
        return VocabularyWrapperDto(**vocabulary_wrapper_data)

