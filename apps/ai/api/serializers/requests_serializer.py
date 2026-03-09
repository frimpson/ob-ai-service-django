from rest_framework import serializers

from apps.ai.api.dtos.request_data_dto import RequestDataDto


class RequestSerializer(serializers.Serializer):
    metadata = serializers.DictField(required=False)
    course_data = serializers.DictField(required=False)
    course_planner_data = serializers.DictField(required=False)
    assistant_data = serializers.DictField(required=False)
    ai_task_inputs = serializers.DictField(required=False)
    status = serializers.CharField(required=False)
    type = serializers.CharField(required=False)
    data = serializers.DictField(required=False)
    error = serializers.CharField(required=False, allow_blank=True)

    def create(self):
        metadata = self.validated_data.get("metadata")
        course_data = self.validated_data.get("course_data")
        course_planner_data = self.validated_data.get("course_planner_data")
        assistant_data = self.validated_data.get("assistant_data")
        ai_task_inputs = self.validated_data.get("ai_task_inputs")
        status = self.validated_data.get("status")
        type = self.validated_data.get("type")
        data = self.validated_data.get("data")
        error = self.validated_data.get("error")

        return RequestDataDto(
            metadata=metadata,
            course_data=course_data,
            course_planner_data=course_planner_data,
            assistant_data=assistant_data,
            ai_task_inputs=ai_task_inputs,
            status=status,
            type=type,
            data=data,
            error=error,
        )
