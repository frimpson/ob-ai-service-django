import json
import os
from queue import Queue
from apps.ai.api.dtos.request_data_dto import RequestDataDto
from apps.ai.api.serializers.requests_serializer import RequestSerializer
from apps.ai.api.ai_services.ai_management_services import AiManagementServices
from apps.ai.api.ai_services.anthropic_chat_services import AnthropicChatService
from apps.ai.api.ai_services.openai_chat_services import OpenAIChatService
from apps.ai.constants.enums import AiProvider, DrillType, WebhookEvent
from apps.ai.services.ai_job_response_services import AiJobResponseServices
from apps.ai.services.webhook_services import WebhookServices
from apps.ai.utils.debug_utils import DebugUtils
from apps.ai.utils.exception_utils import ExceptionUtils
from apps.ai.prompts.prompt_utils_drills import PromptUtilsDrills
from apps.ai.prompts.prompt_utils_generic import PromptUtilsGeneric
from apps.ai.prompts.prompt_utils_tests import PromptUtilsTests
from utils.json_utils import JsonUtils
from jsonschema import validate
from enum import Enum


class PlacementServices: 
    
    system_prompt: str

    def __init__(self, request_dto:RequestDataDto):
      
        self.system_prompt = PromptUtilsGeneric.generate_assistant_prompt(
                request_dto.course_data.get('courseLanguageName'), 
                request_dto.course_data.get('instructionalLanguageName'), 
                request_dto.course_data.get('level'), 
                request_dto.course_data.get("courseDescription", None),
                request_dto.course_data.get('usage'))

    def response_running_status_to_webhook(self, request_dto:RequestDataDto, type = WebhookEvent):
        webhook_url = f'{os.getenv("URL_BE_NESTJS")}/placement-test/ai/webhook'
        WebhookServices.send_running_status_response_to_course_webhook(request_dto, type = type, webhook_url = webhook_url)

    def response_reading_test_result_to_webhook(self, request_dto:RequestDataDto):
        response = {}
        webhook_url = f'{os.getenv("URL_BE_NESTJS")}/placement-test/ai/webhook'
        
        try:

            
            generated_reading_placement = self.generate_reading_test( request_dto = request_dto)

            if generated_reading_placement is None:
                raise Exception("Can not generate reading_placement")
        
            response = AiJobResponseServices.generate_completed_response(
                request_dto,
                data = generated_reading_placement,
                type = request_dto.type
            )     
            DebugUtils.log_on_demand(" Placement Generated ", generated_reading_placement, toggle=False)
        except Exception as e:
            ExceptionUtils.log_exception(e)

            response = AiJobResponseServices.generate_failed_response(
                request_dto, 
                type = request_dto.type,
                errorMessage = str(e)
            )
            
        WebhookServices.send_data_to_webhook(request_dto = response, webhook_url = webhook_url, label = 'placement test')
        

    def response_listening_placement_result_to_webhook(self, request_dto:RequestDataDto):
        response = {}
        webhook_url = f'{os.getenv("URL_BE_NESTJS")}/placement-test/ai/webhook'
        
        try:
            
            generated_listening_placement = self.generate_listening_placement( request_dto = request_dto)

            if generated_listening_placement is None:
                raise Exception("Can not generate listening_placement")
        
            
            response = AiJobResponseServices.generate_completed_response(
                request_dto,
                data = generated_listening_placement,
                type = WebhookEvent.LISTENING_PLACEMENT_GENERATED,
            )     
            DebugUtils.log_on_demand(" Placement Generated ", response, toggle=False)
            
        except Exception as e:
            ExceptionUtils.log_exception(e)

            response = AiJobResponseServices.generate_failed_response(
                request_dto, 
                type = WebhookEvent.LISTENING_PLACEMENT_GENERATED,
                errorMessage = str(e)
            )
            DebugUtils.log_on_demand('failed listening', response, toggle=False)
        
        DebugUtils.log_on_demand(" sending ", response, toggle=False)
        WebhookServices.send_data_to_webhook(request_dto = response, webhook_url = webhook_url, label = 'placement test')
        

            
            

        
    def clean_data(self, run_result):
        try:
            cleaned_data = JsonUtils.clean_return_ai_data(run_result)
            is_valid = self.is_placement_valid(cleaned_data)
            if is_valid:
                return cleaned_data
            else:
                raise Exception
        except Exception as e:
            ExceptionUtils.log_exception(e)
            raise e
        
    def _get_cefr_exemplars(self, request_dto: RequestDataDto):
        try:
            target_language = request_dto.course_data['courseLanguageName']
            chatService = AiManagementServices()            
            _built_prompt = PromptUtilsGeneric.build_prompt_for_cefr_exemplars(request_dto)

            run_result = chatService.single_exchange(_built_prompt, f'You are an expert second language curriculum developer for {target_language}. Tou understand CEFR levels for {target_language}. You only respond in json format')

            if run_result:
                cleaned_data = JsonUtils.clean_return_ai_data(run_result)
                DebugUtils.log_on_demand('cefr_exemplars', cleaned_data, toggle=False)
                return cleaned_data
            else:
                ExceptionUtils.log_error_message(f'failed to return _get_cefr_exemplars {run_result}') 

                raise Exception
            
        except Exception as err:
            ExceptionUtils.log_error_message(err)
        
        

    def generate_reading_test(self, request_dto: RequestDataDto, aiProvider:AiProvider = AiProvider.ANTHROPIC, attempts = 0):
        try:  
            
            _built_prompt = ''
            cefr_exemplars = self._get_cefr_exemplars(request_dto)
            _built_prompt = PromptUtilsTests.build_prompt_for_reading_placement(request_dto, cefr_exemplars)
            
            chatService = AiManagementServices()
            run_result= chatService.single_exchange(_built_prompt, self.system_prompt)

        
            if run_result is not None:
                return self.clean_data(run_result)
        except Exception as e:
            ExceptionUtils.log_exception(e)
            if attempts < 3:
                attempts = attempts + 1
                return self.generate_reading_test(request_dto,  AiProvider.OPENAI, attempts)
        
    def generate_listening_placement(self, request_dto: RequestDataDto, attempts = 0):
        try:
            cefr_exemplars = self._get_cefr_exemplars(request_dto)
            target_language = request_dto.course_data['courseLanguageName']
            chatService = AiManagementServices()

            _built_prompt = PromptUtilsTests.build_prompt_for_listening_placement(request_dto, cefr_exemplars)
            run_result = chatService.single_exchange(_built_prompt, f'You are an expert second language curriculum developer for {target_language}. Tou understand CEFR levels for {target_language}. You only respond in json format', best=False)
            DebugUtils.log_on_demand('generate_listening_placement result', run_result, toggle=False)
            if run_result is not None and len(run_result) > 0:
                return self.clean_data(run_result)
        except  Exception as e:
            if attempts < 3:
                DebugUtils.logger.info(f'Retry attempt {attempts}')
                ExceptionUtils.log_exception(e)
                
                attempts = attempts + 1
                return self.generate_listening_placement(request_dto, attempts=attempts+1)
            
    def clean_placement_data(self, placement: dict) -> dict:
        """
        Clean and transform placement data to match the expected schema.
        """
        try:
            cleaned_placement = placement.copy()
            
            # Ensure we have the base required fields
            if "data" not in cleaned_placement:
                raise ValueError("Missing 'data' field in placement")
                
            # Process each item in the data array
            cleaned_data = []
            for item in cleaned_placement["data"]:
                cleaned_item = {
                    "index": item["index"],
                    "correctIndex": item.get("correctIndex", 0),
                    # Rename 'Data' to 'jsonData'
                    "jsonData": item["Data"] if "Data" in item else item.get("jsonData", {})
                }
                cleaned_data.append(cleaned_item)
                
            cleaned_placement["data"] = cleaned_data
            return cleaned_placement
            
        except Exception as e:
            # Log the error and raise it for handling by the caller
            print(f"Error cleaning placement data: {str(e)}")
            raise  

            
    def is_placement_valid(self, placement: dict) -> bool:
        cleaned_placement = self.clean_placement_data(placement)

        DebugUtils.log_on_demand('is_placement_valid ', cleaned_placement, toggle=False)
        schema = {
                "$schema": "http://json-schema.org/draft-07/schema#",
                "type": "object",
                "properties": {
                    "instruction": {
                    "type": "string"
                    },
                    "data": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                        "index": {
                            "type": "integer"
                        },
                        "jsonData": {
                            "type": "object",
                            "properties": {
                            "question": {
                                "type": "string"
                            },
                            "answers": {
                                "type": "array",
                                "items": {
                                "type": "string"
                                }
                            },
                            "correctAnswer": {
                                "type": "string"
                            },
                            "cefrLevel": {
                                "type": "string"
                            }
                            },
                            "required": ["question", "answers", "correctAnswer", "cefrLevel"]
                        },
                        "correctIndex": {
                            "type": "integer"
                        }
                        },
                        "required": ["index", "jsonData", "correctIndex"]
                    }
                    }
                },
                "required": ["instruction", "data"]
                }

        
        try:
            validate(instance = cleaned_placement, schema = schema)
            return True
        except Exception as e:
            ExceptionUtils.log_exception(e)

            return False


    

    