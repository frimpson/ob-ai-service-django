import json
import os
import random
import time
import copy


from apps.ai.utils.file_reader_utils import FileReaderUtils
from apps.ai.api.dtos.vocabulary_wrapper_dto import VocabularyWrapperDto
from apps.ai.services.ai_job_response_services import AiJobResponseServices
from apps.ai.services.webhook_services import WebhookServices
from apps.ai.utils.exception_utils import ExceptionUtils
from apps.ai.api.dtos.dialog_line_dto import DialogLineDto
from apps.ai.api.dtos.dialog_dto import DialogDto
from apps.ai.api.dtos.vocabulary_dto import VocabularyDto
from apps.ai.constants.enums import LessonStyle, PromptType
from apps.ai.api.dtos.request_data_dto import RequestDataDto
from apps.ai.services.vocabulary_services import VocabularyServices
from apps.ai.services.voice_provider_services import VoiceProviderServices
from apps.ai.utils.debug_utils import DebugUtils
from utils.immy_utils import ImmyUtils
from apps.ai.constants.enums import AIJobEvent, AIJobEventStatus, DrillType, WebhookEvent, Usage   
from apps.ai.utils.post_dialog_utils import PostDialogUtils, _ActivityProcessingArgs


class EvaluationActivityServices: 
    vocabulary_services: VocabularyServices
    system_prompt: str
    webhook_url: str = f'{os.getenv("URL_BE_NESTJS")}/drills/ai/webhook'


    def __init__(self):
        self.vocabulary_services = VocabularyServices()

    
    
    def _get_item_count(self, level: int, base_count: int = 4):
        if level < 3:
            return base_count
        elif level < 5:
            return base_count + 2
        else:
            return base_count + 4
        
        
    def activity_creation_for_lesson_evaluation_reading(self, dialog_dto: DialogDto, request_dto:RequestDataDto,  vocab_dtos: VocabularyWrapperDto, dialog_data: any = None):
        if vocab_dtos is None or len(vocab_dtos) <= 0:
            vocab_dtos = dialog_dto.vocabularies

        include_previous_lessons = request_dto.ai_task_inputs.get('include_previous_lessons', False)
        level = int(request_dto.course_data.get('level', 3))
        
        dialog_content_config = FileReaderUtils.read_dialog_content_config()
        vocab_max_count = dialog_content_config['vocabulary']['newVocabularyCount'][str(level)]
        
        request_dto.ai_task_inputs['dialog_data'] = dialog_data
        voice_provider_services = VoiceProviderServices()
        available_voices = voice_provider_services.get_available_voices(request_dto.course_data['courseLanguageCode'])
        supports_voice = available_voices and len(available_voices) > 0
        PostDialogUtils.sync_syllabus_vocabularies_to_dialog(dialog_dto, request_dto, vocab_max_count)
        level = request_dto.course_data['level']

        
        lesson_position = 1
        lesson_flow_group = 1000
        request_dto.type = WebhookEvent.UNDEFINED
        
        DebugUtils.logger.info(f'===activity_creation_for_lesson_evaluation_reading lesson position {lesson_position}')
        DebugUtils.logger.info(f'===activity_creation_for_lesson_evaluation_reading lesson_flow_group {lesson_flow_group}')
        


        #### CREATE DIALOG 
        lesson_flow_data = PostDialogUtils.new_lesson_flow_group(lesson_flow_group, lesson_position)
        lesson_flow_group = lesson_flow_data['lesson_flow_group']
        lesson_position = lesson_flow_data['lesson_position']     
        
        lesson_position = PostDialogUtils.increment_lesson_position(lesson_position)
        
        PostDialogUtils.response_dialog_lines_to_webhook(lines = dialog_dto.lines, 
                                               generated_dialog = dialog_dto.to_dict(), 
                                               request_dto = PostDialogUtils.create_request_dto_instance(request_dto, lesson_position, lesson_flow_group))

        ##### TEST ACTIVITY #####
        
        lesson_flow_data = PostDialogUtils.new_lesson_flow_group(lesson_flow_group, lesson_position)
        lesson_flow_group = lesson_flow_data['lesson_flow_group']
        lesson_position = lesson_flow_data['lesson_position']  
        
        lesson_position = PostDialogUtils.increment_lesson_position(lesson_position)
        
        self.vocabulary_services.handle_drills_for_combining_vocabulary_and_dialog(
            lines = dialog_dto.lines, 
            vocabularies= dialog_dto.vocabularies.data, 
            request_dto = PostDialogUtils.create_request_dto_instance(request_dto, lesson_position, lesson_flow_group), 
            drill_type = DrillType.READING_MULTIPLE_CHOICES_TEST,
            prompt_type = PromptType.MULTIPLE_CHOICES_READING_TEST,
            item_count = self._get_item_count(level,4)
            )
        
        time.sleep(1)
        DebugUtils.logger.info('activity_creation_for_lesson_evaluation_reading grammar')
        lesson_position = PostDialogUtils.increment_lesson_position(lesson_position)

        self.vocabulary_services.handle_drills_for_dialog(
            lines = dialog_dto.lines, 
            request_dto = PostDialogUtils.create_request_dto_instance(request_dto, lesson_position, lesson_flow_group), 
            drill_type = DrillType.READING_MULTIPLE_CHOICES_TEST,
            prompt_type = PromptType.MULTIPLE_CHOICES_DIALOG_GRAMMAR,
            item_count = self._get_item_count(level,4)
            )
        lesson_position = PostDialogUtils.increment_lesson_position(lesson_position)

        self.vocabulary_services.handle_drills_for_combining_vocabulary_and_dialog(
            lines = dialog_dto.lines, 
            vocabularies= dialog_dto.vocabularies.data, 
            request_dto = PostDialogUtils.create_request_dto_instance(request_dto, lesson_position, lesson_flow_group), 
            drill_type = DrillType.TRUE_FALSE,
            prompt_type = PromptType.TRUE_FALSE_READING,
            item_count = self._get_item_count(level,4)
            )        

        
        if include_previous_lessons and supports_voice:
            self.vocabulary_services.handle_drills_for_dialog(
                    lines = dialog_dto.lines, 
                    request_dto = PostDialogUtils.create_request_dto_instance(request_dto, lesson_position, lesson_flow_group), 
                    drill_type = DrillType.SPOKEN_ANSWER,
                    prompt_type = PromptType.SPOKEN_EXPECTED_ANSWER,
                    item_count = self._get_item_count(level,2)
                    )
        
    def activity_creation_for_lesson_evaluation(self, dialog_dto: DialogDto, request_dto:RequestDataDto,  vocab_dtos: VocabularyWrapperDto, dialog_data: any = None):
        if vocab_dtos is None or len(vocab_dtos) <= 0:
            vocab_dtos = dialog_dto.vocabularies

        include_previous_lessons = request_dto.ai_task_inputs.get('include_previous_lessons', False)
        level = int(request_dto.course_data.get('level', 3))
        
        dialog_content_config = FileReaderUtils.read_dialog_content_config()
        vocab_max_count = dialog_content_config['vocabulary']['newVocabularyCount'][str(level)]
        request_dto.ai_task_inputs['dialog_data'] = dialog_data
        voice_provider_services = VoiceProviderServices()
        available_voices = voice_provider_services.get_available_voices(request_dto.course_data['courseLanguageCode'])
        supports_voice = available_voices and len(available_voices) > 0
        PostDialogUtils.sync_syllabus_vocabularies_to_dialog(dialog_dto, request_dto, vocab_max_count)
        level = request_dto.course_data['level']

        
        lesson_position = 1
        lesson_flow_group = 1000
        request_dto.type = WebhookEvent.UNDEFINED
        
        DebugUtils.logger.info(f'===activity_creation_for_lesson_evaluation lesson position {lesson_position}')
        DebugUtils.logger.info(f'===activity_creation_for_lesson_evaluation lesson_flow_group {lesson_flow_group}')
        


        #### CREATE DIALOG 
        lesson_flow_data = PostDialogUtils.new_lesson_flow_group(lesson_flow_group, lesson_position)
        lesson_flow_group = lesson_flow_data['lesson_flow_group']
        lesson_position = lesson_flow_data['lesson_position']     
        
        lesson_position = PostDialogUtils.increment_lesson_position(lesson_position)
        
        PostDialogUtils.response_dialog_lines_to_webhook(lines = dialog_dto.lines, 
                                               generated_dialog = dialog_dto.to_dict(), 
                                               request_dto = PostDialogUtils.create_request_dto_instance(request_dto, lesson_position, lesson_flow_group))
        
        ##### TEST ACTIVITY #####
        lesson_flow_data = PostDialogUtils.new_lesson_flow_group(lesson_flow_group, lesson_position)
        lesson_flow_group = lesson_flow_data['lesson_flow_group']
        lesson_position = lesson_flow_data['lesson_position']  
        
        lesson_position = PostDialogUtils.increment_lesson_position(lesson_position)
        
        if supports_voice:
            self.vocabulary_services.handle_drills_for_dialog(
                lines = dialog_dto.lines, 
                request_dto = PostDialogUtils.create_request_dto_instance(request_dto, lesson_position, lesson_flow_group), 
                drill_type = DrillType.LISTENING_MULTIPLE_CHOICES_TEST,
                prompt_type = PromptType.MULTIPLE_CHOICES_DIALOG_LISTENING,
                item_count = self._get_item_count(level,4)
                
                )
        time.sleep(1)
        
        lesson_position = PostDialogUtils.increment_lesson_position(lesson_position)

        self.vocabulary_services.handle_drills_for_combining_vocabulary_and_dialog(
            vocabularies= dialog_dto.vocabularies.data, 
            lines = dialog_dto.lines, 
            request_dto = PostDialogUtils.create_request_dto_instance(request_dto, lesson_position, lesson_flow_group), 
            drill_type = DrillType.READING_MULTIPLE_CHOICES_TEST,
            prompt_type = PromptType.MULTIPLE_CHOICES_READING,
            item_count = self._get_item_count(level,4)
            )
        
        time.sleep(1)
        lesson_position = PostDialogUtils.increment_lesson_position(lesson_position)

        self.vocabulary_services.handle_drills_for_combining_vocabulary_and_dialog(
            lines = dialog_dto.lines, 
            vocabularies= dialog_dto.vocabularies.data, 
            request_dto = PostDialogUtils.create_request_dto_instance(request_dto, lesson_position, lesson_flow_group), 
            drill_type = DrillType.TRUE_FALSE,
            prompt_type = PromptType.SKILLS_TRUE_FALSE_READING,
            item_count = self._get_item_count(level,4)
            )
        lesson_position = PostDialogUtils.increment_lesson_position(lesson_position)

        
        self.vocabulary_services.handle_drills_for_combining_vocabulary_and_dialog(
            vocabularies= dialog_dto.vocabularies.data, 
            lines = dialog_dto.lines, 
            request_dto = PostDialogUtils.create_request_dto_instance(request_dto, lesson_position, lesson_flow_group), 
            drill_type = DrillType.SPOKEN_ANSWER,
            prompt_type = PromptType.SPOKEN_EXPECTED_ANSWER,
            item_count = self._get_item_count(level,3)
        )


