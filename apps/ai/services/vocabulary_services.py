import os
from queue import Queue
import random
import time
from apps.ai.prompts.prompt_utils_i18n import PromptUtilsI18n
from apps.ai.utils.course_usage_utils import is_conversation_course
from apps.ai.api.dtos.vocabulary_data_item_dto import VocabularyDataItemDto
from apps.ai.api.dtos.dialog_line_dto import DialogLineDto
from apps.ai.api.dtos.drill_request_dto import DrillRequestDto
from apps.ai.prompts.prompt_utils_skills_drills import PromptUtilsSkillsDrills
from apps.ai.queues import drill_queue


from apps.ai.api.dtos.request_data_dto import RequestDataDto
from apps.ai.api.dtos.vocabulary_dto import VocabularyDto
from apps.ai.assistants import OpenAIAssistants
import json
from apps.ai.constants.enums import AIJobEvent, AIJobEventStatus, AiProvider, DrillType, PromptType, Usage, WebhookEvent
from apps.ai.services.ai_job_response_services import AiJobResponseServices
from apps.ai.api.ai_services.ai_management_services import AiManagementServices
from apps.ai.services.drill_services import DrillServices
from apps.ai.services.image_services import ImageServices
from apps.ai.services.webhook_services import WebhookServices
from apps.ai.utils.debug_utils import DebugUtils
from apps.ai.utils.exception_utils import ExceptionUtils
from apps.ai.prompts.prompt_utils_drills import PromptUtilsDrills
from utils.json_utils import JsonUtils

class VocabularyServices:
    _RETRY_TEMPERATURES = [0.3, 0.4, 0.6]
    _assistant: OpenAIAssistants
    uuid_queue: Queue
    image_services: ImageServices 
    drill_services: DrillServices
    

    def __init__(self):
        self.image_services = ImageServices()
        self.uuid_queue = Queue()
            
        self.drill_services = DrillServices()
        
    def get_language_code(self, request_dto:RequestDataDto):
        target_language_code = request_dto.course_data["courseLanguageCode"]
        return target_language_code

        
    def response_vocabularies_to_webhook(self, vocabularies: list[VocabularyDto], request_dto:RequestDataDto):
        try:
            for index, vocabulary in enumerate(vocabularies):
                vocabulary.voice_id = random.choice(['MALE_1', 'FEMALE_1'])
            response = AiJobResponseServices.generate_completed_response(
                request_dto ,
                data = {
                    'vocabularies': list(map(lambda vocabulary: vocabulary.__to_dict__(), vocabularies))
                },
                type = WebhookEvent.VOCABULARY_GENERATED
                
            )
            response = {
                'vocabularies': (None, json.dumps(response.__to_dict__()), 'application/json'),
            }
            WebhookServices.send_data_to_webhook(request_dto=request_dto, files = response, label = 'response_vocabularies_to_webhook')
            DebugUtils.log_on_demand('response_vocabularies_to_webhook', 'complete. returning', toggle=False)
            
        except Exception as e:
            DebugUtils.logger.error(f'Error!!! response_vocabularies_to_webhook 5 {e}')  
            ExceptionUtils.log_exception(e)
            
    
    def response_vocab_augmentation_to_webhook(self, request_dto:RequestDataDto):
        try:
            if not request_dto.ai_task_inputs['raw_text']:
                DebugUtils.log_on_demand('response_vocab_augmentation_to_webhook','no raw_text provided')
            
            self.drill_services.response_running_status_to_webhook(request_data = request_dto, type = WebhookEvent.VOCABULARY_AUGMENTED)
            self.generate_vocab_augmentation_result_to_webhook(request_dto)
        except Exception as e:
            ExceptionUtils.log_exception(e)
            raise e

        
    def response_running_status_to_webhook(self, request_data:RequestDataDto, type = WebhookEvent):
        webhook_url = f'{os.getenv("URL_BE_NESTJS")}/drills/ai/webhook'
        WebhookServices.send_running_status_response_to_course_webhook(request_data, type = type, webhook_url = webhook_url)
        self.uuid_queue.put(request_data.assistant_data["currentUuid"])

   
        
    def handle_drills_for_vocabulary(self, 
                                     vocabularies: list[VocabularyDataItemDto], 
                                     request_dto:RequestDataDto, 
                                     drill_type: DrillType, 
                                     prompt_type:PromptType,
                                     item_count: int = 4):
        if vocabularies is None or len(vocabularies) <= 0:
            DebugUtils.logger.warning('handle_drills_for_vocabulary vocabularies is empty')
            return
        
        self.drill_services.response_running_status_to_webhook(request_data = request_dto, type = self.drill_services.get_webhook_type(drill_type = drill_type, request_dto=request_dto))
        DebugUtils.log_on_demand('handle_drills_for_vocabulary', vocabularies, request_dto, toggle=False)
        vocabularies_data = []
        for vocabulary in vocabularies:
            vocabularies_data.append(vocabulary.jsonData)
        request_dto.ai_task_inputs['vocabularies_for_generation'] =  f"vocabularies: {vocabularies_data}" 
        request_dto.ai_task_inputs['drill_type'] = drill_type.value
        request_dto.ai_task_inputs['prompt_type'] = prompt_type.value
        request_dto.ai_task_inputs['item_count'] = item_count

        
        drill_request_dto =  DrillRequestDto(
            request_dto = request_dto, 
            drill_type = drill_type)
        
        drill_queue.add_task(drill_request_dto)
        

        
    def handle_drills_for_dialog(self, 
                                 lines: list[DialogLineDto], 
                                 request_dto:RequestDataDto, 
                                 drill_type: DrillType,
                                 prompt_type: PromptType,
                                 item_count: int = 4):
        
        DebugUtils.log_on_demand('handle_drills_for_dialog', drill_type,request_dto, toggle=False)

        if lines is None or len(lines) <= 0:
            return
        
        self.drill_services.response_running_status_to_webhook(request_data = request_dto, type = self.drill_services.get_webhook_type(drill_type = drill_type, request_dto=request_dto))
        
        request_dto.ai_task_inputs['dialog_lines_for_generation'] =  f"lines: {list(map(lambda line: line.content, lines))}" 
        request_dto.ai_task_inputs['drill_type'] = drill_type.value
        request_dto.ai_task_inputs['prompt_type'] = prompt_type.value
        request_dto.type = drill_type.value
        request_dto.ai_task_inputs['item_count'] = item_count

        drill_request_dto =  DrillRequestDto(
            request_dto = request_dto, 
            drill_type = drill_type)

        
        drill_queue.add_task(drill_request_dto)
        
    def handle_drills_for_combining_vocabulary_and_dialog(self, 
                                 vocabularies: list[VocabularyDataItemDto], 
                                 lines: list[DialogLineDto], 
                                 request_dto:RequestDataDto, 
                                 drill_type: DrillType,
                                 prompt_type: PromptType,
                                 item_count: int = 4):
        
        DebugUtils.log_on_demand('handle_drills_for_dialog', drill_type,request_dto, toggle=False)

        if lines is None or len(lines) <= 0:
            return
        elif vocabularies is None or len(vocabularies) <= 0:
            return
        
        self.drill_services.response_running_status_to_webhook(request_data = request_dto, type = self.drill_services.get_webhook_type(drill_type = drill_type, request_dto=request_dto))
        
        vocabularies_data = []
        for vocabulary in vocabularies:
            vocabularies_data.append(vocabulary.jsonData)
        request_dto.ai_task_inputs['dialog_lines_for_generation'] =  f"lines: {list(map(lambda line: line.content, lines))}" 
        request_dto.ai_task_inputs['vocabularies_for_generation'] =  f"vocabularies: {vocabularies_data}" 
        request_dto.ai_task_inputs['drill_type'] = drill_type.value
        request_dto.ai_task_inputs['prompt_type'] = prompt_type.value
        request_dto.type = drill_type.value
        request_dto.ai_task_inputs['item_count'] = item_count

        drill_request_dto =  DrillRequestDto(
            request_dto = request_dto, 
            drill_type = drill_type)

        
        drill_queue.add_task(drill_request_dto)
        
    def generate_vocab_augmentation_result_to_webhook(self, request_dto:RequestDataDto, attempts = 0):
        response = {}
        webhook_url = f'{os.getenv("URL_BE_NESTJS")}/courses/ai/webhook'
        
        try:


            generated_vocab = self.generate_vocab_and_phrases(request_dto = request_dto)
            DebugUtils.log_on_demand('generate_vocab_and_phrases_result_to_webhook 1',generated_vocab, None, toggle=False )


            if generated_vocab is None:
                raise Exception("AI failed. Can not generate vocab")
            
            generated_vocab = generated_vocab
            DebugUtils.log_on_demand('generate_vocab_and_phrases_result_to_webhook 2',generated_vocab, None, toggle=False )
            
            response = AiJobResponseServices.generate_completed_response(
                request_dto,
                data = generated_vocab,
                type = WebhookEvent.VOCABULARY_AUGMENTED,
            )   
            request_dto.event_history[AIJobEvent.FINISH_VOCAB_GENERATION.value] = AIJobEventStatus.COMPLETE.value  
        except Exception as e:
            
            response = self._handle_aijob_error(e, request_dto, attempts)
            request_dto.event_history[AIJobEvent.FINISH_VOCAB_GENERATION.value] = AIJobEventStatus.FAILED.value

        

        WebhookServices.send_data_to_webhook(request_dto = response, webhook_url = webhook_url, label = 'generate_and_response_drill_result_to_webhook')
    
    def _handle_aijob_error(self, err: Exception, dto:RequestDataDto, attempts: int):
            ExceptionUtils.log_exception(err)
            dto.event_history[AIJobEvent.FINISH_VOCAB_GENERATION.value] = AIJobEventStatus.FAILED.value
            
            if attempts < 3:
                attempts += 1
                wait_time = (2 ** attempts) + random.uniform(0, 1)
                DebugUtils.logger.info(f"Retrying with new thread in {wait_time:.2f} seconds...")
                time.sleep(wait_time)
                return self.generate_vocab_augmentation_result_to_webhook(dto, attempts)
            else:
                response = AiJobResponseServices.generate_failed_response(
                    dto, 
                    type = WebhookEvent.VOCABULARY_AUGMENTED,
                    errorMessage = str(err)
                )  
                return response 
            
    def generate_vocab_prompt(self, request_dto: RequestDataDto):
        if is_conversation_course(request_dto.course_data['usage']):
            return PromptUtilsDrills.build_prompt_generate_vocab(request_dto)
        elif request_dto.course_data['usage'] == Usage.SKILLS_COURSE.value:
            return PromptUtilsSkillsDrills.build_prompt_generate_vocab(request_dto)
        else:
            raise Exception('generate_vocab_prompt usage not found')

    def generate_vocab_and_phrases(self, request_dto: RequestDataDto, attempts = 0):
        try:
            DebugUtils.log_on_demand('generate_vocab_and_phrases', request_dto, toggle=False)
            instructional_language = request_dto.course_data['instructionalLanguageName']

            _built_prompt =  self.generate_vocab_prompt(request_dto)
            chatService = AiManagementServices()
            temperature = self._RETRY_TEMPERATURES[attempts] if attempts < len(self._RETRY_TEMPERATURES) else 0.6
            run_result = chatService.single_exchange(_built_prompt, f'You are an expert second language curriculum developer for {instructional_language}. You only respond in json format', temperature=temperature)

            DebugUtils.log_on_demand('============== generate_vocab_and_phrases result', run_result, toggle=False)
            if run_result is not None:
                cleaned_data = JsonUtils.clean_return_ai_data(run_result)
                DebugUtils.log_on_demand('============== generate_vocab_and_phrases cleaned_text', cleaned_data, toggle=False )                
                return cleaned_data
            else : 
                return None
        except Exception as err:
            ExceptionUtils.log_exception(err)
            if attempts < 3:
                attempts += 1
                wait_time = (2 ** attempts) + random.uniform(0, 1)
                DebugUtils.logger.info(f"Retrying with new thread in {wait_time:.2f} seconds...")
                time.sleep(wait_time)
                return self.generate_vocab_and_phrases(request_dto, attempts)
            else:
                ExceptionUtils.log_exception(err)
                raise err
            
    def generate_translations(self, request_dto: RequestDataDto, attempts = 0):
        try:
            DebugUtils.log_on_demand('generate_vocab_and_phrases', request_dto, toggle=False)
            
            instructional_language = request_dto.course_data['instructionalLanguageName']
            course_language = request_dto.course_data['courseLanguageName']

            _built_prompt =  PromptUtilsI18n.generate_translation_prompt(request_dto)
            chatService = AiManagementServices()
            temperature = self._RETRY_TEMPERATURES[attempts] if attempts < len(self._RETRY_TEMPERATURES) else 0.6
            run_result = chatService.single_exchange(_built_prompt, f'You are an expert translator between {course_language} and {instructional_language}. You only respond in json format', aiProvider=AiProvider.GROQ, temperature=temperature)
            
            DebugUtils.log_on_demand('============== generate_translations result', run_result, toggle=False)
            if run_result is not None:
                cleaned_data = JsonUtils.clean_return_ai_data(run_result)
                DebugUtils.log_on_demand('============== generate_translations cleaned_data', cleaned_data, toggle=False)
                
                # Validate the structure matches translate_inputs_sample
                self.validate_translate_inputs(cleaned_data)
                
                return cleaned_data
            else:
                raise ValueError("LLM returned None result")
        except Exception as err:
            ExceptionUtils.log_exception(err)
            if attempts < 3:
                attempts += 1
                wait_time = (2 ** attempts) + random.uniform(0, 1)
                DebugUtils.logger.info(f"Retrying with new thread in {wait_time:.2f} seconds...")
                time.sleep(wait_time)
                return self.generate_translations(request_dto, attempts)
            else:
                ExceptionUtils.log_exception(err)
                raise err
    
    def validate_translate_inputs(self, run_result):
        """
        Validates that the provided run_result matches the translate_inputs_sample structure.
        
        Expected format:
        {
            "activityId": "string (non-empty)",
            "translations": [
                {
                    "value": "string (non-empty)",
                    "explanation": "string (non-empty)"
                }
            ]
        }
        
        Args:
            run_result: The data to validate (dict or JSON string)
            
        Raises:
            ValueError: If the data does not strictly adhere to the expected structure
        """
        import json
        
        try:
            # If run_result is a string, parse it as JSON
            if isinstance(run_result, str):
                run_result = json.loads(run_result)
            
            # Check that run_result is a dictionary
            if not isinstance(run_result, dict):
                raise ValueError("Validation failed: root element must be a dictionary")
            
            # Check activityId exists and is a non-empty string
            if "activityId" not in run_result:
                raise ValueError("Validation failed: missing required field 'activityId'")
            if not isinstance(run_result["activityId"], str):
                raise ValueError("Validation failed: 'activityId' must be a string")
            if len(run_result["activityId"]) == 0:
                raise ValueError("Validation failed: 'activityId' must be a non-empty string")
            
            # Check translations exists and is a list
            if "translations" not in run_result:
                raise ValueError("Validation failed: missing required field 'translations'")
            if not isinstance(run_result["translations"], list):
                raise ValueError("Validation failed: 'translations' must be a list")
            
            # Validate each translation item
            for index, translation in enumerate(run_result["translations"]):
                if not isinstance(translation, dict):
                    raise ValueError(f"Validation failed: translation item at index {index} must be a dictionary")
                
                # Check value field
                if "value" not in translation:
                    raise ValueError(f"Validation failed: translation item at index {index} missing required field 'value'")
                if not isinstance(translation["value"], str):
                    raise ValueError(f"Validation failed: translation item at index {index} field 'value' must be a string")
                if len(translation["value"]) == 0:
                    raise ValueError(f"Validation failed: translation item at index {index} field 'value' must be a non-empty string")
                
                # Check explanation field
                if "explanation" not in translation:
                    raise ValueError(f"Validation failed: translation item at index {index} missing required field 'explanation'")
                if not isinstance(translation["explanation"], str):
                    raise ValueError(f"Validation failed: translation item at index {index} field 'explanation' must be a string")
                if len(translation["explanation"]) == 0:
                    raise ValueError(f"Validation failed: translation item at index {index} field 'explanation' must be a non-empty string")
                
                # Check for extra fields (strict validation)
                allowed_fields = {"value", "explanation"}
                extra_fields = set(translation.keys()) - allowed_fields
                if extra_fields:
                    raise ValueError(f"Validation failed: translation item at index {index} contains extra fields: {', '.join(extra_fields)}")
            
            # Check for extra fields at root level (strict validation)
            allowed_root_fields = {"activityId", "translations"}
            extra_root_fields = set(run_result.keys()) - allowed_root_fields
            if extra_root_fields:
                raise ValueError(f"Validation failed: root level contains extra fields: {', '.join(extra_root_fields)}")
            
        except json.JSONDecodeError as e:
            raise ValueError(f"Validation failed: invalid JSON format - {str(e)}")
        except (ValueError, TypeError) as e:
            # Re-raise ValueError as-is, wrap other exceptions
            if isinstance(e, ValueError):
                raise
            raise ValueError(f"Validation failed: {str(e)}")
        
   
          