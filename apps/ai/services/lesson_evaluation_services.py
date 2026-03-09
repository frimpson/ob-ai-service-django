

import os
import time
from apps.ai.api.dtos.dialog_dto import DialogDto
from apps.ai.api.dtos.dialog_line_dto import DialogLineDto
from apps.ai.constants.enums import PromptType
from apps.ai.api.dtos.generate_dialog_dto import GenerateDialogDto
from apps.ai.api.dtos.request_data_dto import RequestDataDto
from apps.ai.api.serializers.dialog_serializer import DialogSerializer
import json
from apps.ai.prompts.prompt_utils_generic import PromptUtilsGeneric
from apps.ai.services.ai_job_response_services import AiJobResponseServices
from apps.ai.services.dialog_services import DialogServices
from apps.ai.services.image_services import ImageServices
from apps.ai.services.vocabulary_services import VocabularyServices
from apps.ai.services.voice_provider_services import VoiceProviderServices
from apps.ai.services.webhook_services import WebhookServices
from apps.ai.utils.debug_utils import DebugUtils
from apps.ai.utils.dto_utils import create_vocabulary_dtos
from apps.ai.utils.exception_utils import ExceptionUtils
from apps.ai.prompts.prompt_utils_drills import PromptUtilsDrills

from apps.ai.prompts.prompt_utils_dialog import PromptUtilsDialog
from apps.ai.constants.enums import AIJobEvent, AIJobEventStatus, DrillType, WebhookEvent

import copy
from apps.ai.services.post_dialog_services import PostDialogServices
class LessonEvaluationServices: 
    image_services: ImageServices
    vocabulary_services: VocabularyServices
    generate_dialog_dto: GenerateDialogDto
    dialog_services: DialogServices
    post_dialog_services: PostDialogServices
    system_prompt: str

    def __init__(self, request_dto: RequestDataDto = None):
      
        self.image_services = ImageServices()
        self.dialog_services = DialogServices(request_dto)
        self.system_prompt = PromptUtilsGeneric.generate_assistant_prompt(
                request_dto.course_data['courseLanguageName'], 
                request_dto.course_data['instructionalLanguageName'], 
                request_dto.course_data['level'], 
                request_dto.course_data["courseDescription"],
                request_dto.course_data['usage'])
        
        self.vocabulary_services = VocabularyServices()
        self.post_dialog_services = PostDialogServices()
        
    def response_running_status_to_webhook(self, request_dto:RequestDataDto, type = WebhookEvent.DIALOG_GENERATED):
        WebhookServices.send_running_status_response_to_course_webhook(request_dto, type = type)
        
    def response_dialog_result_to_webhook(self, request_dto:RequestDataDto):
        try:
            DebugUtils.log_on_demand(" --- 1. LessonEvaluationServicesStart dialog generation", request_dto, toggle=False)
            request_dto.event_history[AIJobEvent.AI_SEND_TO_CLOUD_SERVICE.value] = AIJobEventStatus.COMPLETE.value
            built_prompt = self.generate_dialog_prompt(request_dto)

            lines =request_dto.ai_task_inputs.get('dialog_lines', [])
            result = None
            if len(lines) > 0:
                result = self.dialog_services.generate_dialog_with_extant_lines(dto = request_dto, built_prompt = built_prompt)
            else:
                result = self.dialog_services.generate_dialog(dto = request_dto, built_prompt = built_prompt)
            
            if result is None:
                return None
            data = result["data"]
            DebugUtils.log_on_demand('LessonEvaluationServices dialog created', result, toggle=False)
            DebugUtils.log_on_demand('LessonEvaluationServicesdialog created data', data, toggle=False)
            request_dto.event_history[AIJobEvent.AI_RECEIVE_FROM_CLOUD_SERVICE.value] = AIJobEventStatus.COMPLETE.value
                
            dialog_serializer = DialogSerializer(data = data)

            if not dialog_serializer.is_valid():
                raise Exception(f"Invalid dialog ${dialog_serializer.errors}")

            dialog_dto = dialog_serializer.create()
            DebugUtils.log_on_demand('dialog dto created', dialog_dto, toggle=False)


            if dialog_dto.lines is None or len(dialog_dto.lines) <= 0:
                raise ValueError("LessonEvaluationServices Failed to generate dialog lines: dialog lines cannot be empty")
            
            DebugUtils.log_on_demand(' LessonEvaluationServices dialog_dto', dialog_dto, toggle=False)
            voice_provider_services = VoiceProviderServices()
            character_count = request_dto.ai_task_inputs.get('character_num', 2)
            
            
            dialog_dto.lines = voice_provider_services._generate_voice_id(dialog_dto.lines, request_dto.course_data['courseLanguageCode'], character_count)

            
            self.post_dialog_services.post_dialog_creation(dialog_dto, request_dto, vocab_dtos=[], dialog_data=data)
     
                        
        except Exception as e:
            ExceptionUtils.log_exception(e)
            request_dto.event_history[AIJobEvent.AI_FAILED.value] = AIJobEventStatus.FAILED.value

            response = AiJobResponseServices.generate_failed_response(
                request_dto, 
                type = WebhookEvent.DIALOG_GENERATED,
                errorMessage = str(e)
            )

            WebhookServices.send_data_to_webhook(request_dto = response, label = 'response_dialog_result_to_webhook error')
            
    
             

        
        
        

    def response_dialog_lines_to_webhook(self, lines: list[DialogLineDto], generated_dialog: any, request_dto:RequestDataDto):
        try:

            # new_lines = self._get_voice_from_provider(lines, request_data)
            
            response = AiJobResponseServices.generate_completed_response(
                request_dto = request_dto,
                data = {
                    **generated_dialog,
                    
                    'lines': list(map(lambda line: line.__to_dict__(), lines))
                },
                type = WebhookEvent.DIALOG_GENERATED
            )
            
            response = {
                'dialog_lines': (None, json.dumps(response.__to_dict__()), 'application/json'),
            }

            DebugUtils.log_on_demand(f"response_dialog_lines_to_webhook ", response, toggle=False)
            
            BE_host = os.getenv('URL_BE_NESTJS')
            webhook_url = f'{BE_host}/courses/ai/webhook'
            WebhookServices.send_data_to_webhook(request_dto=request_dto, files = response, webhook_url=webhook_url, label ='response_dialog_lines_to_webhook')
            
        except Exception as e:
            ExceptionUtils.log_exception(e)
            raise e
    
    def get_language_code(self, request_data):
        target_language = None
        if "metadata" in request_data and "courseLanguageCode" in request_data["metadata"]:
            target_language = request_data["metadata"]["courseLanguageCode"]
            return target_language
        else:
            raise Exception('get_language_code target_language not found')
     
    

    def generate_dialog_prompt(self, dto: RequestDataDto, segment_count: int = 1):
        try:  
            _built_prompt = ''  
            if dto.ai_task_inputs.get('character_num', 2) > 1:
                _built_prompt = PromptUtilsDialog.prompt_generate_test_dialog_with_dialog_lines(request_dto = dto, segment_count=segment_count)  
            else: 
                _built_prompt = PromptUtilsDialog.prompt_generate_test_monolog_with_monolog_lines(request_dto = dto, segment_count=segment_count)  
            return _built_prompt
        except:
            ExceptionUtils.log_exception(f"Error in generate_dialog: {dto}")
            return None

    
    
    
           
    
    
        
