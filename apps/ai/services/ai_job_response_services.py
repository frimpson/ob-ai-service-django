from apps.ai.api.dtos.ai_job_response_dto import AiJobResponseStatus
from apps.ai.api.dtos.request_data_dto import RequestDataDto
from apps.ai.api.serializers.ai_job_response_serializer import AiJobResponseSerializer
from apps.ai.api.serializers.requests_serializer import RequestSerializer
from apps.ai.constants.enums import WebhookEvent
from apps.ai.utils.debug_utils import DebugUtils
from apps.ai.utils.exception_utils import ExceptionUtils
from typing import Union

class AiJobResponseServices:
    @staticmethod
    def generate_running_status_response(request_dto:RequestDataDto, data, type: WebhookEvent):
        response = AiJobResponseServices._generate_common_request(request_dto = request_dto, type = type)
        response.status = AiJobResponseStatus.RUNNING.value
        response.data = data

        return response
    
    @staticmethod
    def generate_completed_response(request_dto:RequestDataDto, data, type: Union[str, WebhookEvent]):
        if isinstance(type, tuple):
            type_value = type[0]
        else:
            type_value = type
        type_value = type.value if isinstance(type, WebhookEvent) else str(type)
        request_dto.type = type_value
        request_dto.data = data
        request_dto.status = AiJobResponseStatus.COMPLETED.value
        return request_dto
    
    @staticmethod
    def generate_failed_response(request_dto: RequestDataDto, type: Union[WebhookEvent, str], errorMessage: str):
    
        try:
            # Handle type parameter whether it's string or enum
            event_type = type.value if isinstance(type, WebhookEvent) else str(type)
            
            request_dto.type = event_type
            request_dto.status = AiJobResponseStatus.FAILED.value
            request_dto.error = errorMessage
        except Exception as e:
            ExceptionUtils.log_error_message(f"{type}: {errorMessage} \n {request_dto}")
            
        return request_dto
    
    @staticmethod
    def generate_progress_response(request_dto: RequestDataDto, type: Union[str, WebhookEvent], current: int, total: int):
        """
        Generate progress response for async operations
        """
        event_type = type.value if isinstance(type, WebhookEvent) else str(type)
        request_dto.type = event_type
        request_dto.status = AiJobResponseStatus.RUNNING.value
        if not hasattr(request_dto, 'metadata') or request_dto.metadata is None:
            request_dto.metadata = {}
        request_dto.metadata['current'] = current
        request_dto.metadata['total'] = total
        return request_dto

    
    @staticmethod
    def _generate_common_request(request_dto: RequestDataDto, type: Union[str, WebhookEvent]):
        request_dto.type = type.value if isinstance(type, WebhookEvent) else type
        return request_dto
    
    @staticmethod
    def _serialize_response(request_dto:RequestDataDto):
        response = RequestSerializer(data = request_dto.__to_dict__())
        if response.is_valid():
            return_data = response.data
            return return_data
        ExceptionUtils.log_error_message(response.errors)
        return response.errors