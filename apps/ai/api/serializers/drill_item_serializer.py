from rest_framework import serializers
from apps.ai.api.dtos.drill_item_dto import DrillItemDto

class DrillItemSerializer(serializers.Serializer):
    index = serializers.IntegerField(required = True)
    data = serializers.ListField(child = serializers.CharField(required = True), required = True)
    correctIndex = serializers.IntegerField(required = True)
        
    def create(self):
        validated_data = self.validated_data
        
        return DrillItemDto(
            index = validated_data.get('index'),
            data = validated_data.get('data'),
            correctIndex = validated_data.get('correctIndex')
        )