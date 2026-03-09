from apps.ai.api.dtos.base_dto import BaseDto
from apps.grpc_service.proto import ai_service_pb2

class RequestDataDto(BaseDto):
    def __init__(self,
                 metadata=None,
                 course_data=None,
                 course_planner_data=None,
                 assistant_data=None,
                 ai_task_inputs=None,
                 status=None,
                 type=None,
                 data=None,
                 error=None,
                 protobuf_binary_data=None,
                 event_history={}):
        self.metadata = metadata or {}
        self.course_data = course_data or {}
        self.course_planner_data = course_planner_data or {}
        self.assistant_data = assistant_data or {}
        self.ai_task_inputs = ai_task_inputs or {}
        self.status = status
        self.type = type
        self.data = data or {}
        self.error = error
        self.protobuf_binary_data = protobuf_binary_data
        self.event_history = event_history or {}  
    

    @staticmethod
    def build_event_history_proto(event_history):
        return {key: value for key, value in event_history.items()}
  

    @staticmethod
    def from_proto(proto_request):
        metadata = dict(proto_request.metadata)
        ai_task_inputs = {}

        for key, value in proto_request.aiTaskInputs.items():
            
            if value.HasField("string_value"):
                ai_task_inputs[key] = value.string_value
            elif value.HasField("int_value"):
                ai_task_inputs[key] = value.int_value
            elif value.dynamic_map:
                ai_task_inputs[key] = RequestDataDto.transform_proto_map(value.dynamic_map)

        data = RequestDataDto.transform_proto_map(proto_request.data)
        event_history = {
            key: value for key, value in proto_request.eventHistory.items()
        }

        protobuf_binary_data = proto_request.protobufBinaryData or []

        return RequestDataDto(
            metadata=metadata,
            ai_task_inputs=ai_task_inputs,
            course_data=proto_request.courseData,
            course_planner_data=proto_request.coursePlannerData,
            assistant_data=proto_request.assistantData,
            status=proto_request.status,
            type=proto_request.type,
            data=data,
            error=proto_request.error,
            protobuf_binary_data=protobuf_binary_data,  
            event_history=event_history 

        )

    @staticmethod
    def transform_proto_map(proto_map):
        result = {}
        for key, value in proto_map.items():
            if value.HasField("string_value"):
                result[key] = value.string_value
            elif value.HasField("int_value"):
                result[key] = value.int_value
            elif value.dynamic_map:
                result[key] = RequestDataDto.transform_proto_map(value.dynamic_map)
        return result

    def to_proto(self):
        proto_request = ai_service_pb2.AiService(
            status=self.status,
            type=self.type,
            metadata=self.metadata,
            aiTaskInputs=self.build_proto_map(self.ai_task_inputs),
            data=self.build_proto_map(self.data),
            error=self.error,
            courseData=self.course_data,
            coursePlannerData=self.course_planner_data,
            assistantData=self.assistant_data,
            protobufBinaryData=self.protobuf_binary_data ,
            eventHistory=self.build_event_history_proto(self.event_history)  # Added field


        )
        return proto_request

    @staticmethod
    def build_proto_map(data_map):
        proto_map = {}
        for key, value in data_map.items():
            if isinstance(value, str):
                proto_map[key] = ai_service_pb2.DynamicMap(string_value=value)
            elif isinstance(value, int):
                proto_map[key] = ai_service_pb2.DynamicMap(int_value=value)
            elif isinstance(value, dict):
                proto_map[key] = ai_service_pb2.DynamicMap(dynamic_map=RequestDataDto.build_proto_map(value))
            else:
                print(f"Unsupported data type in build_proto_map for key {key}: {type(value)}")
        return proto_map

    def __to_dict__(self):
        return {
            "metadata": self.metadata,
            "course_data": self.course_data,
            "course_planner_data": self.course_planner_data,
            "assistant_data": self.assistant_data,
            "ai_task_inputs": self.ai_task_inputs,
            "status": self.status,
            "type": self.type,
            "data": self.data,
            "error": self.error,
            "protobuf_binary_data": self.protobuf_binary_data or [], 
            "event_history": self.event_history 
 
        }


