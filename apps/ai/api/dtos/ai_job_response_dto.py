from enum import Enum
from apps.ai.constants.enums import WebhookEvent

class AiJobResponseStatus(Enum):
    PENDING = 'pending'
    RUNNING = 'running'
    COMPLETED = 'completed'
    FAILED = 'failed'

class AiJobResponseDto:
    def __init__(self,
            status: AiJobResponseStatus,
            type: WebhookEvent,
            metadata: any,
            data: any,
            error: str = None,
            course_data: any = {},
            assistant_data: any = {}
        ):
        self.status = status
        self.type = type
        self.metadata = metadata
        self.data = data
        self.error = error
        self.course_data = course_data
        self.assistant_data = assistant_data