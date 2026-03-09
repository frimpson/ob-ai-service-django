from queue import Queue
from apps.ai.api.dtos.request_data_dto import RequestDataDto
from apps.ai.api.serializers.requests_serializer import RequestSerializer
from apps.ai.assistants import OpenAIAssistants
import json
from jsonschema import validate
from apps.ai.constants.enums import Usage, WebhookEvent
from apps.ai.prompts.prompt_utils_generic import PromptUtilsGeneric
from apps.ai.prompts.prompt_utils_syllabus import PromptUtilsSyllabus
from apps.ai.services.ai_job_response_services import AiJobResponseServices
from apps.ai.services.webhook_services import WebhookServices
from apps.ai.utils.exception_utils import ExceptionUtils
from apps.ai.utils.course_usage_utils import is_conversation_course_or_eval, is_reading_course, is_skills_course
from apps.ai.prompts.prompt_utils_drills import PromptUtilsDrills
from utils.json_utils import JsonUtils

class CourseServices: 
    _assistant: OpenAIAssistants
    uuid_queue: Queue

    def __init__(self, 
                 assistant_data: dict, 
                 target_language: str,  
                 instructional_language: str , 
                 lesson_count: int, 
                 level: str = "1", 
                 prompt: str = None,
                 usage: Usage = Usage.COURSE):
        #TODO: find assistant based on course_id and user_id => if dont exist, create one
        self.uuid_queue = Queue()

        if target_language.strip() == "":
            raise ValueError("Target language cannot be empty")
        
        if instructional_language.strip() == "":
            raise ValueError("Instructional language cannot be empty")
        
        self._target_language = target_language
        self._instructional_language = instructional_language
        self._level = level
        self._lesson_count = lesson_count
        

        _instructions = PromptUtilsGeneric.generate_assistant_prompt(target_language, instructional_language, level, prompt, usage)
        self._assistant = OpenAIAssistants(assistant_data = assistant_data, instructions = _instructions)
        
    @property
    def target_language(self):
        return self._target_language

    @target_language.setter
    def target_language(self, new_value):
        self._target_language = new_value
        
        
    @property
    def instructional_language(self):
        return self._instructional_language
    
    @instructional_language.setter
    def instructional_language(self, new_value):
        self._instructional_language = new_value
        
    @property
    def level(self):
        return self._level

    @level.setter
    def level(self, new_value):
        self._level = new_value
        
    def response_running_status_to_webhook(self, request_data):
        WebhookServices.send_running_status_response_to_course_webhook(request_data, type = WebhookEvent.SYLLABUS_GENERATED)
        self.uuid_queue.put(request_data.assistant_data["currentUuid"])
        
    def response_syllabus_result_to_webhook(self, request_dto:RequestDataDto):
        try:
            uuid = self.uuid_queue.get()
            while uuid == None:
                return
            
            data = self.generate_syllabus_with_assistant_and_prompt(prompt = request_dto.ai_task_inputs['prompt'], usage = request_dto.course_data['usage'])
            
            request_dto.assistant_data["assistantUuid"] = uuid
            request_dto.assistant_data["assistantId"] = self._assistant.assistant.id
            request_dto.assistant_data["threadId"] = data['thread_id']
            
                
            response = AiJobResponseServices.generate_completed_response(
                request_dto,
                data = data,
                type = WebhookEvent.SYLLABUS_GENERATED
            )
        except Exception as e:
            ExceptionUtils.log_exception(e)
            response = AiJobResponseServices.generate_failed_response(
                request_dto, 
                type = WebhookEvent.SYLLABUS_GENERATED,
                errorMessage = str(e)
            )
            
        WebhookServices.send_data_to_webhook(request_dto = response, label = 'response_syllabus_result_to_webhook ')
        
    def generate_syllabus_with_assistant_and_prompt(self, prompt: str, usage: str):
        syllabus_with_thread = self.generate_syllabus_and_thread(prompt, usage)

        return {
            "assistant_id": self._assistant.assistant.id,
            "prompt": prompt,
            **syllabus_with_thread,
        }
        
        
    def generate_prompt_for_syllabus(self, prompt: str, usage:str):
        if is_conversation_course_or_eval(usage):
            return PromptUtilsSyllabus.build_prompt_generate_syllabus(
                prompt, 
                self._lesson_count, 
                self.target_language, 
                self.instructional_language, 
                self.level) 
        elif is_reading_course(usage):
            return PromptUtilsSyllabus.build_prompt_generate_reading_syllabus(
                prompt, 
                self._lesson_count, 
                self.target_language, 
                self.instructional_language, 
                self.level)
        elif is_skills_course(usage):
            return PromptUtilsSyllabus.build_prompt_generate_skill_syllabus(
                prompt, 
                self._lesson_count, 
                self.target_language, 
                self.instructional_language, 
                self.level)
        else:
            raise ValueError("Invalid usage")
            
            
    def generate_syllabus_and_thread(self, prompt: str, usage: str):
        if (prompt.strip() == ""):
            raise ValueError("Prompt cannot be empty")
        
        lib_assistant = self._assistant.assistant
        if (lib_assistant.id is None):
            raise ValueError("Assistant cannot be empty")
        
        max_retries = 2
        attempt = 0
        
        while attempt <= max_retries:
            try:
                #TODO: find thread_id based on course_id and user_id => if dont exist, create one

                created_thread = self._assistant.create_thread(assistant_id = lib_assistant.id)
                
                _built_prompt = self.generate_prompt_for_syllabus(prompt, usage)
                self.prompt = _built_prompt
                
                self._assistant.create_new_message(created_thread.id, _built_prompt)
                run_assistant = self._assistant.run_assistant(created_thread.id, lib_assistant.id)
                    
                run_result = self._assistant.poll_run_until_completion(created_thread.id, run_assistant.id, 'syllabus')
                if run_result is not None and run_result['status'] == 'completed':
                    cleaned_data = JsonUtils.clean_return_ai_data(run_result["message"])
                    is_valid = self.is_course_syllabus_valid(cleaned_data)
                    if is_valid:
                        return {
                            "thread_id": created_thread.id,
                            "syllabus": cleaned_data
                        }
                
                # If we reach here, the result was not valid, increment attempt
                attempt += 1
                
            except Exception as e:
                attempt += 1
                if attempt > max_retries:
                    # Log the error if you have logging configured
                    # logger.error(f"Failed to generate syllabus after {max_retries + 1} attempts: {str(e)}")
                    return None
        
        # If all retries exhausted
        return None
            
    def is_course_syllabus_valid(self, course_syllabus: dict) -> bool:
        schema = {
            "type": "object",
            "properties": {
                "title": {"type": "string", "minLength": 1},
                "description": {"type": "string", "minLength": 1},
                "learningOutcome": {"type": "string", "minLength": 1},
                "sections": {
                    "type": "array",
                    "minItems": 1,
                    "items": {
                        "type": "object",
                        "properties": {
                            "title": {"type": "string", "minLength": 1},
                            "lessons": {
                                "type": "array",
                                "minItems": 1,
                                "items": {
                                    "type": "object",
                                    "properties": {
                                        "index": {"type": "integer"},
                                        "title": {"type": "string", "minLength": 1}
                                    },
                                "required": ["index", "title"]
                                }
                            }
                        },
                        "required": ["title", "lessons"]
                    }
                }
            },
            "required": ["title", "description", "learningOutcome", "sections"]
        }
        
        try:
            validate(instance = course_syllabus, schema = schema)
            return True
        except Exception as e:
           ExceptionUtils.log_exception(e)
           return False
        
   