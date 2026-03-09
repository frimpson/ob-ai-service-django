import random
import time
import copy


from apps.ai.utils.course_usage_utils import is_conversation_course, is_language_course_or_eval, is_lesson_evaluation, is_pronunciation_course, is_skills_or_speaking_eval
from apps.ai.api.dtos.dialog_dto import DialogDto
from apps.ai.api.dtos.dialog_line_dto import DialogLineDto
from apps.ai.constants.enums import PromptType
from apps.ai.api.dtos.request_data_dto import RequestDataDto
from apps.ai.api.serializers.dialog_serializer import DialogSerializer
import json
from jsonschema import validate
from apps.ai.prompts.prompt_utils_generic import PromptUtilsGeneric
from apps.ai.prompts.prompt_utils_skills_dialog import PromptUtilsSkillsDialog
from apps.ai.services.ai_job_response_services import AiJobResponseServices
from apps.ai.api.ai_services.ai_management_services import AiManagementServices
from apps.ai.api.ai_services.anthropic_chat_services import AnthropicChatService
from apps.ai.services.image_services import ImageServices
from apps.ai.api.ai_services.openai_chat_services import OpenAIChatService
from apps.ai.services.post_dialog_services import PostDialogServices
from apps.ai.services.vocabulary_services import VocabularyServices
from apps.ai.services.voice_provider_services import VoiceProviderServices
from apps.ai.services.webhook_services import WebhookServices
from apps.ai.utils.debug_utils import DebugUtils
from apps.ai.utils.exception_utils import ExceptionUtils
from apps.ai.prompts.prompt_utils_drills import PromptUtilsDrills

from apps.ai.prompts.prompt_utils_dialog import PromptUtilsDialog
from utils.immy_utils import ImmyUtils
from utils.json_utils import JsonUtils
from apps.ai.constants.enums import AIJobEvent, AIJobEventStatus, AiProvider, DrillType, WebhookEvent, Usage   

from concurrent.futures import ThreadPoolExecutor, as_completed
import copy
class DialogServices:
    _RETRY_TEMPERATURES = [0.3, 0.4, 0.6]
    image_services: ImageServices
    vocabulary_services: VocabularyServices
    post_dialog_services: PostDialogServices
    system_prompt: str

    def __init__(self, request_dto: RequestDataDto = None):
      
        self.image_services = ImageServices()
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
        
    def process_dialog_request(self, request_dto:RequestDataDto):
        try:
            DebugUtils.log_on_demand(" --- 1. Start dialog generation", request_dto, toggle=False)
            request_dto.event_history[AIJobEvent.AI_SEND_TO_CLOUD_SERVICE.value] = AIJobEventStatus.COMPLETE.value
            
            built_prompt = self.generate_prompt(request_dto)
            
            lines =request_dto.ai_task_inputs.get('dialog_lines', [])
            result = None
            if len(lines) > 0:
                result = self.generate_dialog_with_extant_lines(dto = request_dto, built_prompt = built_prompt)
            else:
                result = self.generate_dialog(dto = request_dto, built_prompt = built_prompt)
            
            if result is None:
                return None
            data = result["data"]
            DebugUtils.log_on_demand('dialog created', result, toggle=False)
            DebugUtils.log_on_demand('dialog created data', data, toggle=False)
            # Normalize empty introduction by falling back to context
            if not data.get("introduction") or str(data["introduction"]).strip() == "":
                data["introduction"] = data.get("context", "")
            request_dto.event_history[AIJobEvent.AI_RECEIVE_FROM_CLOUD_SERVICE.value] = AIJobEventStatus.COMPLETE.value
                
            dialog_serializer = DialogSerializer(data = data)

            if not dialog_serializer.is_valid():
                raise Exception(f"Invalid dialog ${dialog_serializer.errors}")

            dialog_dto = dialog_serializer.create()
            DebugUtils.log_on_demand('dialog dto created', dialog_dto, toggle=False)


            if dialog_dto.lines is None or len(dialog_dto.lines) <= 0:
                raise ValueError("Failed to generate dialog lines: dialog lines cannot be empty")
            
            DebugUtils.log_on_demand('dialog_dto', dialog_dto, toggle=False)
            voice_provider_services = VoiceProviderServices()

            language_code = request_dto.course_data['courseLanguageCode']
            character_num = request_dto.ai_task_inputs['character_num']
            
            available_voices = voice_provider_services.get_available_dialog_voices(language_code)

            if available_voices and len(available_voices) > 0:
                dialog_dto.lines = voice_provider_services._generate_voice_id(dialog_dto.lines, language_code, character_num)
                request_dto.metadata['voice_supported'] = True
            else:
                request_dto.metadata['voice_supported'] = False

            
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
            
    def generate_vocab_prompt(self, request_dto: RequestDataDto):
        if is_language_course_or_eval(request_dto.course_data['usage']):
            return PromptUtilsDialog.prompt_generate_vocabulary_with_extant_lines(request_dto, 1)
        elif is_skills_or_speaking_eval(request_dto.course_data['usage']):
            return PromptUtilsSkillsDialog.prompt_generate_vocabulary_with_extant_lines(request_dto, 1)
        elif is_pronunciation_course(request_dto.course_data['usage']):
            return PromptUtilsDialog.prompt_generate_pronounciation_vocabulary_with_extant_lines(request_dto, 1)
        else:
            raise Exception('generate_vocab_prompt usage not found')
    
    
    def get_language_code(self, request_data):
        target_language = None
        if "metadata" in request_data and "courseLanguageCode" in request_data["metadata"]:
            target_language = request_data["metadata"]["courseLanguageCode"]
            return target_language
        else:
            raise Exception('get_language_code target_language not found')
     
    def _process_large_input(self, dto: RequestDataDto):
        
        chunk_size = 55
        input_lines = dto.ai_task_inputs['dialog_lines']
        if not input_lines:
            return [input_lines]
        total_chars = len(str(input_lines))
        chars_per_line = total_chars / len(input_lines)
        if chars_per_line > 250:
            chunk_size = 25
        elif chars_per_line > 200:
            chunk_size = 35
            
        DebugUtils.log_on_demand('_process_large_input chunk_size', chunk_size, f"total chars: {total_chars}", toggle=False)
        
        if len(input_lines) > chunk_size:
            chunk_size = chunk_size
            chunks = []
            
            for i in range(0, len(input_lines), chunk_size):
                chunk = input_lines[i:i + chunk_size]
                chunks.append(chunk)
                
            return chunks
        
        return [input_lines]
    
    def generate_dialog_with_extant_lines(self, dto: RequestDataDto, built_prompt:str):

        # worry about dialog size and ai token usage
        line_segments = self._process_large_input(dto)
        total_segments = len(line_segments)
        outputs = {}
        DebugUtils.logger.info(f"STARTING generate_dialog_with_extant_lines lessonId: {dto.metadata.get('lessonId')} {dto.course_data.get('instructionalLanguageName')} {dto.course_data.get('level')} {dto.course_data.get('usage')}  segments: {total_segments}")

        vocabulary_prompt = self.generate_vocab_prompt(request_dto =  copy.deepcopy(dto))
        vocabulary_result = None
        provider = AiManagementServices.get_random_provider()

        with ThreadPoolExecutor() as executor:
            # Start vocabulary generation concurrently
            vocab_future = executor.submit(self.generate_vocabs, copy.deepcopy(dto), vocabulary_prompt, provider)
            
            futures = {
                executor.submit(self._generate_segment_with_dto, copy.deepcopy(dto), built_prompt, segment, i, total_segments, provider): i
                for i, segment in enumerate(line_segments)
            }

            for future in as_completed(futures):
                index, result = future.result()
                if result is None:
                    return None
                outputs[index] = result["data"]
            
            # Get vocabulary result
            vocabulary_result = vocab_future.result()

        # Sort outputs by original segment order
        ordered_outputs = [outputs[i] for i in sorted(outputs.keys())]

        result = self.combine_dialog_segments(ordered_outputs,  copy.deepcopy(dto))
        DebugUtils.log_on_demand('generate_dialog', result, f"lessonId {dto.metadata['lessonId']}", toggle=False)
        
        DebugUtils.log_on_demand('generate_vocabulary', vocabulary_result, f"lessonId {dto.metadata['lessonId']}", toggle=False)
        
        if vocabulary_result and "data" in vocabulary_result and "vocabularies" in vocabulary_result["data"]:
            result["data"]["vocabularies"] = vocabulary_result["data"]["vocabularies"]
        DebugUtils.logger.info(f"ENDING generate_dialog_with_extant_lines lessonId: {dto.metadata.get('lessonId')} {dto.course_data.get('instructionalLanguageName')} {dto.course_data.get('level')} {dto.course_data.get('usage')} {total_segments}")
        return result

    def generate_dialog(self, dto: RequestDataDto, built_prompt:str, provider:AiProvider = AiProvider.GEMINI):
        # no need to worry about dialog size

        result = self.generate_dialog_segment(dto, built_prompt, aiProvider=provider)
        DebugUtils.log_on_demand('generate_dialog', result, f"lessonId {dto.metadata['lessonId']}", toggle=False)
        return result

    def _generate_segment_with_dto(self, dto: RequestDataDto, built_prompt:str, segment, index, segment_count, provider:AiProvider = AiProvider.GEMINI):
        """Helper function to process a dialog segment with an isolated DTO copy."""
        dto.ai_task_inputs['dialog_lines'] = segment
        return index, self.generate_dialog_segment(dto, built_prompt, aiProvider=provider)

        
    def combine_dialog_segments(self, segments, dto: RequestDataDto):
        combined = {
                "context": segments[0]["context"],
                "introduction": segments[0]["context"] if (not segments[0].get("introduction") or str(segments[0].get("introduction", "")).strip() == "") else segments[0]["introduction"],
                "index": segments[0]["index"],
                "lines": [],
                "vocabularies": []
            }
            
        for segment in segments:
                combined["lines"].extend(segment["lines"])
                
        count = 0
        for line in combined["lines"]:
            line["index"] = count
            count += 1
                
        return {'data': combined,
                    'thread_id': dto.assistant_data['currentUuid'],
                    'assistant_id': dto.assistant_data['currentUuid']
                }
    

    def generate_dialog_segment(self, dto: RequestDataDto, built_prompt,  aiProvider:AiProvider = AiProvider.GEMINI, attempts = 0):
        DebugUtils.logger.info(f"Generating dialog with {aiProvider.value}")
        try:    
                
            result= self.call_ai(dto, built_prompt, aiProvider, attempts)
            
            is_valid = False
            if result and 'data' in result:
                is_valid = self.is_dialog_valid(result['data'])
                
            if is_valid:
                DebugUtils.log_on_demand('generate_dialog', 'confirmed valid',f"lessonId {dto.metadata['lessonId']}",toggle=False)
                return result
            else:
                DebugUtils.logger.error(f"generate_dialog invalid data: {result} attempts: {attempts}")   
                return self.retry_generation(dto, built_prompt, result, attempts + 1)
        except:
            ExceptionUtils.log_exception(f"Error in generate_dialog: {dto}")
            return None
        
    def generate_vocabs(self, dto: RequestDataDto, built_prompt, aiProvider:AiProvider = AiProvider.ANTHROPIC, attempts = 0):
        DebugUtils.logger.info(f"Generating vocabularies with {aiProvider.value}")
        try:    
            if attempts > 2:
                DebugUtils.logger.error(f"FAILED generate_vocabs attempts: {attempts}")
                return None
            elif attempts > 0:
                DebugUtils.logger.info(f"Retrying generate_vocabs attempts: {attempts}")
            
            result= self.call_ai(dto, built_prompt, aiProvider, attempts)
            
            is_valid = False
            if result and 'data' in result:
                is_valid = self.is_vocabularies_valid(result['data'])
                
            if is_valid:
                DebugUtils.log_on_demand('generate_dialog', 'confirmed valid',f"lessonId {dto.metadata['lessonId']}",toggle=False)
                return result
            else:
                DebugUtils.logger.error(f"generate_dialog invalid data: {result} attempts: {attempts}")   
                return self.generate_vocabs(dto, built_prompt, result, attempts + 1)
        except:
            ExceptionUtils.log_exception(f"Error in generate_dialog: {dto}")
            return None
        
    def generate_prompt(self, dto: RequestDataDto, segment_count: int = 1):
        if is_lesson_evaluation(dto.course_data['usage']):
            return self.generate_evaluation_prompt(dto, segment_count)
        
        if is_pronunciation_course(dto.course_data['usage']):
            return self.generate_pronunciation_dialog_prompt(dto, segment_count)
        elif is_conversation_course(dto.course_data['usage']):
            return self.generate_dialog_prompt(dto, segment_count)
        elif dto.course_data['usage'] == Usage.READING_COURSE.value:
            return self.generate_reading_prompt(dto, segment_count)
        elif dto.course_data['usage'] == Usage.SKILLS_COURSE.value:
            return self.generate_skills_dialog_prompt(dto, segment_count)
        else:
            raise Exception('generate_prompt usage not found')
        
    def generate_evaluation_prompt(self, dto: RequestDataDto, segment_count: int = 1):
        evaluation_focus_prompt = PromptUtilsDialog.prompt_identify_core_content(dto)
        chatService = AiManagementServices()
        core_focus= chatService.single_exchange(evaluation_focus_prompt, self.system_prompt)
        dto.ai_task_inputs['core_focus'] = core_focus
    
        if dto.course_data['usage'] == Usage.LESSON_EVALUATION.value:
            return self.generate_lesson_evaluation_prompt(dto, segment_count)
        elif dto.course_data['usage'] == Usage.LESSON_EVALUATION_READING.value:
            return self.generate_lesson_evaluation_reading_prompt(dto, segment_count)
        else:
            raise Exception('generate_evaluation_prompt usage not found')
    
    def generate_reading_prompt(self, dto: RequestDataDto, segment_count: int = 1):
        _built_prompt = ''
            
        from_video = dto.ai_task_inputs.get('from_video', dto.ai_task_inputs.get('fromVideo', False))

        if len(dto.ai_task_inputs['dialog_lines']) > 0 and from_video == True:
            _built_prompt = PromptUtilsDialog.prompt_generate_reading_from_transcript_lines(request_dto = dto, segment_count=segment_count)  
            self.system_prompt =f"You are an expert in teaching {dto.course_data.get('courseLanguageName')} language as a second language."
        elif len(dto.ai_task_inputs['dialog_lines']) > 0: 
            _built_prompt = PromptUtilsDialog.prompt_generate_reading_with_extant_text(request_dto = dto, segment_count=segment_count)  
            self.system_prompt =f"You are an expert in teaching {dto.course_data.get('courseLanguageName')} language as a second language."
        else: 
            _built_prompt = PromptUtilsDialog.prompt_generate_reading(request_dto = dto)
        return _built_prompt
    
    def generate_lesson_evaluation_prompt(self, dto: RequestDataDto, segment_count: int = 1):
        try:    
            _built_prompt = ''
            
            if len(dto.ai_task_inputs['dialog_lines']) == 0 and dto.ai_task_inputs['character_num'] > 1:
                _built_prompt = PromptUtilsDialog.prompt_generate_evaluation_dialog(request_dto = dto, segment_count=segment_count)  
                self.system_prompt =f"You are an expert in teaching {dto.course_data.get('courseLanguageName')} language as a second language."
            elif len(dto.ai_task_inputs['dialog_lines']) == 0:
                _built_prompt = PromptUtilsDialog.prompt_generate_evaluation_monolog(request_dto = dto, segment_count=segment_count)  
                self.system_prompt =f"You are an expert in teaching {dto.course_data.get('courseLanguageName')} language as a second language."
            else:
                _built_prompt = self.generate_dialog_prompt(dto, segment_count)
            return _built_prompt
        except:
            ExceptionUtils.log_exception(f"Error in generate_dialog: {dto}")
            return None
    
    def generate_lesson_evaluation_reading_prompt(self, dto: RequestDataDto, segment_count: int = 1):
        try:    
            _built_prompt = ''
            
            if len(dto.ai_task_inputs['dialog_lines']) == 0:
                _built_prompt = PromptUtilsDialog.prompt_generate_lesson_evaluation_reading(request_dto = dto)  
                self.system_prompt =f"You are an expert in teaching {dto.course_data.get('courseLanguageName')} language as a second language."
            else:
                _built_prompt = self.generate_dialog_prompt(dto, segment_count)
            return _built_prompt
        except:
            ExceptionUtils.log_exception(f"Error in generate_dialog: {dto}")
            return None

    def generate_dialog_prompt(self, dto: RequestDataDto, segment_count: int = 1):
        try:    
            _built_prompt = ''
            
            from_video = dto.ai_task_inputs.get('from_video', dto.ai_task_inputs.get('fromVideo', False))

            if len(dto.ai_task_inputs['dialog_lines']) > 0 and from_video == True:
                _built_prompt = PromptUtilsDialog.prompt_generate_transcript_with_transcript_lines(request_dto = dto, segment_count=segment_count)  
                self.system_prompt =f"You are an expert in teaching {dto.course_data.get('courseLanguageName')} language as a second language."
            elif len(dto.ai_task_inputs['dialog_lines']) > 0 and dto.ai_task_inputs['character_num'] > 1:
                _built_prompt = PromptUtilsDialog.prompt_generate_dialog_with_extant_lines(request_dto = dto, segment_count=segment_count)  
                self.system_prompt =f"You are an expert in teaching {dto.course_data.get('courseLanguageName')} language as a second language."
            elif len(dto.ai_task_inputs['dialog_lines']) > 0 and dto.ai_task_inputs['character_num'] == 1:
                _built_prompt = PromptUtilsDialog.prompt_generate_monolog_with_extant_lines(request_dto = dto, segment_count=segment_count) 
                self.system_prompt =f"You are an expert in teaching {dto.course_data.get('courseLanguageName')} language as a second language."
            elif dto.ai_task_inputs['character_num'] == 1:
                _built_prompt = PromptUtilsDialog.prompt_generate_monolog(request_dto = dto)  
            else: 
                _built_prompt = PromptUtilsDialog.prompt_generate_dialog(request_dto = dto)
            return _built_prompt
        except:
            ExceptionUtils.log_exception(f"Error in generate_dialog: {dto}")
            return None
    
    def generate_pronunciation_dialog_prompt(self, dto: RequestDataDto, segment_count: int = 1):
        try:    
            _built_prompt = ''
            from_video = dto.ai_task_inputs.get('from_video', dto.ai_task_inputs.get('fromVideo', False))
            if len(dto.ai_task_inputs['dialog_lines']) > 0 and from_video == True:
                _built_prompt = PromptUtilsDialog.prompt_generate_transcript_with_transcript_lines(request_dto=dto, segment_count=segment_count)
                self.system_prompt = f"You are an expert in teaching {dto.course_data.get('courseLanguageName')} language pronunciation"
            elif len(dto.ai_task_inputs['dialog_lines']) > 0 and dto.ai_task_inputs['character_num'] > 1:
                _built_prompt = PromptUtilsDialog.prompt_generate_dialog_with_extant_lines(request_dto=dto, segment_count=segment_count)
                self.system_prompt = f"You are an expert in teaching {dto.course_data.get('courseLanguageName')} language pronunciation"
            elif len(dto.ai_task_inputs['dialog_lines']) > 0 and dto.ai_task_inputs['character_num'] == 1:
                _built_prompt = PromptUtilsDialog.prompt_generate_monolog_with_extant_lines(request_dto=dto, segment_count=segment_count)
                self.system_prompt = f"You are an expert in teaching {dto.course_data.get('courseLanguageName')} language pronunciation"
            elif dto.ai_task_inputs['character_num'] == 1:
                _built_prompt = PromptUtilsDialog.prompt_generate_monolog(request_dto=dto)
            else: 
                _built_prompt = PromptUtilsDialog.prompt_generate_pronunciation_dialog(request_dto=dto)
            return _built_prompt
        except:
            ExceptionUtils.log_exception(f"Error in generate_pronunciation_dialog: {dto}")
            return None
        
    def generate_skills_dialog_prompt(self, dto: RequestDataDto, segment_count: int = 1):
        try:    
            _built_prompt = ''
            
            from_video = dto.ai_task_inputs.get('from_video', dto.ai_task_inputs.get('fromVideo', False))

            if len(dto.ai_task_inputs['dialog_lines']) > 0 and from_video == True:
                _built_prompt = PromptUtilsSkillsDialog.prompt_generate_transcript_with_extant_lines(request_dto = dto, segment_count=segment_count)  
                self.system_prompt =f"You are an expert in teaching {dto.course_data.get('courseLanguageName')} language as a second language."
            elif len(dto.ai_task_inputs['dialog_lines']) > 0 and dto.ai_task_inputs['character_num'] > 1:
                _built_prompt = PromptUtilsSkillsDialog.prompt_generate_dialog_with_extant_lines(request_dto = dto, segment_count=segment_count)  
                self.system_prompt =f"You are an expert in teaching {dto.course_data.get('courseLanguageName')} language as a second language."
            elif len(dto.ai_task_inputs['dialog_lines']) > 0 and dto.ai_task_inputs['character_num'] == 1:
                _built_prompt = PromptUtilsSkillsDialog.prompt_generate_monolog_with_extant_lines(request_dto = dto, segment_count=segment_count) 
                self.system_prompt =f"You are an expert in teaching {dto.course_data.get('courseLanguageName')} language as a second language."
            elif dto.ai_task_inputs['character_num'] == 1:
                _built_prompt = PromptUtilsSkillsDialog.prompt_generate_monolog(request_dto = dto)  
            else: 
                _built_prompt = PromptUtilsSkillsDialog.prompt_generate_dialog(request_dto = dto)
            return _built_prompt
        except:
            ExceptionUtils.log_exception(f"Error in generate_dialog: {dto}")
            return None

    def retry_generation(self, dto: RequestDataDto, built_prompt:str, run_result:str, aiProvider:AiProvider, attempts = 0):
        if attempts < 2:
            attempts = attempts + 1
            
            DebugUtils.log_on_demand('generate_dialog retry', run_result, f"lessonId {dto.metadata['lessonId']}",toggle=False)
            if aiProvider.value == AiProvider.GEMINI.value:
                return self.call_ai(dto, built_prompt, AiProvider.ANTHROPIC, attempts=attempts)
            elif aiProvider.value == AiProvider.ANTHROPIC.value:
                return self.call_ai(dto, built_prompt, AiProvider.OPENAI, attempts=attempts)
            else:
                return self.call_ai(dto, built_prompt, AiProvider.GEMINI, attempts=attempts)
        else:
            return None
        
    def call_ai(self,dto: RequestDataDto, built_prompt:str, aiProvider:AiProvider = AiProvider.GEMINI, attempts = 0):
        try:
            DebugUtils.log_on_demand('call_ai', built_prompt, toggle=False)
            chatService = AiManagementServices()
            temperature = self._RETRY_TEMPERATURES[attempts] if attempts < len(self._RETRY_TEMPERATURES) else 0.6
            run_result= chatService.single_exchange(built_prompt, self.system_prompt, aiProvider, best=True, temperature=temperature)

            if run_result is not None:
                DebugUtils.log_on_demand('generate_dialog raw message run_result["message"]', run_result, f"lessonId {dto.metadata['lessonId']}",toggle=False)
                cleaned_data = JsonUtils.clean_return_ai_data(run_result)
                
                return {"data": cleaned_data, "thread_id": dto.assistant_data['currentUuid'], "assistant_id": dto.assistant_data['currentUuid']}
                    
            else : 
                DebugUtils.logger.error(f"generate_dialog invalid data run_result: {run_result}")  
                return self.retry_generation(dto, built_prompt,run_result, attempts + 1)

        except Exception as err:
            return self.retry_generation(dto, built_prompt, 'None', attempts + 1)
        
        

            
    def clean_dialog(self, dialog):
        """
        Cleans and validates dialog format by converting Python dict syntax to proper JSON.
        
        Args:
            dialog: A string or dict containing the dialog data
            
        Returns:
            dict: Cleaned dialog data
            
        Raises:
            JSONDecodeError: If the dialog cannot be parsed into valid JSON
        """
        try:
            # If dialog is already a dict, convert it to string first
            if isinstance(dialog, dict):
                dialog_str = str(dialog)
            else:
                dialog_str = dialog
                
            # Use ast.literal_eval to safely evaluate Python dict string
            import ast
            cleaned_dict = ast.literal_eval(dialog_str)
            
            # Convert to proper JSON and back to ensure valid format
            cleaned = json.loads(json.dumps(cleaned_dict))
            
            return cleaned
        except json.JSONDecodeError as e:
            # Handle JSON parsing errors
            raise json.JSONDecodeError(
                f"Invalid JSON format: {str(e)}", 
                e.doc, 
                e.pos
            )
        except (ValueError, SyntaxError) as e:
            # Handle ast.literal_eval errors
            error_msg = f"Invalid dialog format: {str(e)}"
            DebugUtils.logger.warning(error_msg)
            raise ValueError(error_msg)

            
    def is_dialog_vocab_combo_valid(self, dialog: dict) -> bool:
        schema = {
            "type": "object",
            "properties": {
                "context": {"type": "string", "minLength": 1},
                "index": {"type": "integer"},
                "lines": {
                    "type": "array",
                    "minItems": 1,
                    "items": {
                        "type": "object",
                        "properties": {
                            "index": {"type": "integer"},
                            "content": {"type": "string", "minLength": 1},
                        },
                        "required": ["index", "content"]
                    }
                },
                "vocabularies": {
                    "type": "object",
                    "properties": {
                        "instruction": {"type": "string", "minLength": 1},
                        "index": {"type": "integer"},
                        "type": {"type": "string", "minLength": 1},
                        "data": {
                            "type": "array",
                            "minItems": 1,
                            "items": {
                                "type": "object",
                                "properties": {
                                    "index": {"type": "integer"},
                                    "jsonData": {"type": "object"}
                                },
                                "required": ["index", "jsonData"]
                            }
                        }
                    },
                    "required": ["instruction", "index", "type", "data"]
                }
            },
            "required": ["context", "introduction", "index", "lines", "vocabularies"]
        }
        
        try:
            cleaned_dialog = self.clean_dialog(dialog)
            validate(instance = cleaned_dialog, schema = schema)
            return True
        except Exception as e:
           ExceptionUtils.log_error_message(f"Dialog validation failed: {dialog}")
           ExceptionUtils.log_exception(e)
           return False
        
    def is_vocabularies_valid(self, dialog: dict) -> bool:
        schema = {
            "type": "object",
            "properties": {
                "context": {"type": "string", "minLength": 1},
                "index": {"type": "integer"},
                "vocabularies": {
                    "type": "object",
                    "properties": {
                        "instruction": {"type": "string", "minLength": 1},
                        "index": {"type": "integer"},
                        "type": {"type": "string", "minLength": 1},
                        "data": {
                            "type": "array",
                            "minItems": 1,
                            "items": {
                                "type": "object",
                                "properties": {
                                    "index": {"type": "integer"},
                                    "jsonData": {"type": "object"}
                                },
                                "required": ["index", "jsonData"]
                            }
                        }
                    },
                    "required": ["instruction", "index", "type", "data"]
                }
            },
            "required": ["vocabularies"]
        }
        
        try:
            cleaned_dialog = self.clean_dialog(dialog)
            validate(instance = cleaned_dialog, schema = schema)
            return True
        except Exception as e:
           ExceptionUtils.log_error_message(f"Vocabularies validation failed: {dialog}")
           ExceptionUtils.log_exception(e)
           return False

    def is_dialog_valid(self, dialog: dict) -> bool:
        schema = {
            "type": "object",
            "properties": {
                "lines": {
                    "type": "array",
                    "minItems": 1,
                    "items": {
                        "type": "object",
                        "properties": {
                            "index": {"type": "integer"},
                            "content": {"type": "string", "minLength": 1},
                        },
                        "required": ["index", "content"]
                    }
                }
            },
            "required": ["introduction", "lines"]
        }
        
        try:
            cleaned_dialog = self.clean_dialog(dialog)
            validate(instance = cleaned_dialog, schema = schema)
            return True
        except Exception as e:
           ExceptionUtils.log_error_message(f"Dialog validation failed: {dialog}")
           ExceptionUtils.log_exception(e)
           return False
        
    
    
           
    
    
        
