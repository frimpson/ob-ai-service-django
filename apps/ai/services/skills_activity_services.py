import json
import os
import random
import time
import copy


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
from apps.ai.utils.file_reader_utils import FileReaderUtils
from utils.immy_utils import ImmyUtils
from apps.ai.constants.enums import AIJobEvent, AIJobEventStatus, DrillType, WebhookEvent, Usage   
from apps.ai.utils.post_dialog_utils import PostDialogUtils, _ActivityProcessingArgs


class SkillsActivityServices: 
    vocabulary_services: VocabularyServices
    system_prompt: str
    webhook_url: str = f'{os.getenv("URL_BE_NESTJS")}/drills/ai/webhook'


    def __init__(self):
        self.vocabulary_services = VocabularyServices()

    
    
    def _get_item_count(self, level: int):
        if level < 3:
            return 4
        elif level < 5:
            return 6
        else:
            return 8

    def activity_creation_for_skills_course(self, dialog_dto: DialogDto, request_dto:RequestDataDto, dialog_data: any = None):
        voice_provider_services = VoiceProviderServices()
        available_voices = voice_provider_services.get_available_voices(request_dto.course_data['courseLanguageCode'])
        supports_voice = available_voices and len(available_voices) > 0
        
        level = request_dto.course_data['level']
        request_dto.ai_task_inputs['dialog_data'] = dialog_data
        
        dialog_content_config = FileReaderUtils.read_dialog_content_config()
        vocab_max_count = dialog_content_config['vocabulary']['newVocabularyCount'][str(level)]
        
        PostDialogUtils.sync_syllabus_vocabularies_to_dialog(dialog_dto, request_dto, vocab_max_count)

        
        lesson_position = 1
        lesson_flow_group = 1000
        request_dto.type = WebhookEvent.UNDEFINED
        
        DebugUtils.logger.info(f'===_activity_creation_for_converation_course lesson position {lesson_position}')
        DebugUtils.logger.info(f'===_activity_creation_for_converation_course lesson_flow_group {lesson_flow_group}')
        
        #### WARMUP SPOKEN ANSWER
        lesson_flow_data = PostDialogUtils.new_lesson_flow_group(lesson_flow_group, lesson_position)
        lesson_flow_group = lesson_flow_data['lesson_flow_group']
        lesson_position = lesson_flow_data['lesson_position']     
        
        lesson_position = PostDialogUtils.increment_lesson_position(lesson_position)
        

        if supports_voice:
            self.vocabulary_services.handle_drills_for_combining_vocabulary_and_dialog  (
                vocabularies = dialog_dto.vocabularies.data, 
                lines = dialog_dto.lines,
                request_dto = PostDialogUtils.create_request_dto_instance(request_dto, lesson_position, lesson_flow_group),
                drill_type = DrillType.SPOKEN_ANSWER,
                prompt_type = PromptType.SKILLS_SPOKEN_WARMUP_ANSWER,
                item_count = 1
            )
        
        
        #### GENERATE LESSON INPUTS
        lesson_flow_data = PostDialogUtils.new_lesson_flow_group(lesson_flow_group, lesson_position)
        lesson_flow_group = lesson_flow_data['lesson_flow_group']
        lesson_position = lesson_flow_data['lesson_position']     
        
        lesson_position = PostDialogUtils.increment_lesson_position(lesson_position)
        
        PostDialogUtils.generate_lesson_inputs_response(
                request_dto=PostDialogUtils.create_request_dto_instance(request_dto, lesson_position, lesson_flow_group), 
                lesson_position=lesson_position, 
                lesson_flow_group=lesson_flow_group, 
                vocab_chunk=dialog_dto.vocabularies, 
                webhook_url=self.webhook_url)


        #### CREATE DIALOG 
        lesson_flow_data = PostDialogUtils.new_lesson_flow_group(lesson_flow_group, lesson_position)
        lesson_flow_group = lesson_flow_data['lesson_flow_group']
        lesson_position = lesson_flow_data['lesson_position']     
        
        lesson_position = PostDialogUtils.increment_lesson_position(lesson_position)
        
        PostDialogUtils.response_dialog_lines_to_webhook(lines = dialog_dto.lines, 
                                               generated_dialog = dialog_dto.to_dict(), 
                                               request_dto = PostDialogUtils.create_request_dto_instance(request_dto, lesson_position, lesson_flow_group))

        #### AFTER DIALOG  
        lesson_position = PostDialogUtils.increment_lesson_position(lesson_position)
        DebugUtils.logger.info(f'===++_activity_creation_for_converation_course lesson position {lesson_position}')
        DebugUtils.logger.info(f'===++_activity_creation_for_converation_course lesson_flow_group {lesson_flow_group}')
        lesson_flow_data = PostDialogUtils.new_lesson_flow_group(lesson_flow_group, lesson_position)

        mc_item_count = self._get_item_count(level)
        self.vocabulary_services.handle_drills_for_vocabulary(
            vocabularies = dialog_dto.vocabularies.data, 
            request_dto = PostDialogUtils.create_request_dto_instance(request_dto, lesson_position, lesson_flow_group),
            drill_type = DrillType.MULTIPLE_CHOICES,
            prompt_type = PromptType.SKILLS_MULTIPLE_CHOICES_READING,
            item_count = mc_item_count
            )
            
        time.sleep(1)
            
        lesson_position = PostDialogUtils.increment_lesson_position(lesson_position)

        self.vocabulary_services.handle_drills_for_vocabulary(
            vocabularies = dialog_dto.vocabularies.data, 
            request_dto = PostDialogUtils.create_request_dto_instance(request_dto, lesson_position, lesson_flow_group),
            drill_type = DrillType.TRUE_FALSE,
            prompt_type= PromptType.SKILLS_TRUE_FALSE_READING,
            item_count = self._get_item_count(level)
            )
        time.sleep(1)
        
        lesson_position = PostDialogUtils.increment_lesson_position(lesson_position)

                    
        self.vocabulary_services.handle_drills_for_dialog(
            lines = dialog_dto.lines, 
            request_dto = PostDialogUtils.create_request_dto_instance(request_dto, lesson_position, lesson_flow_group),
            drill_type = DrillType.FLASH_CARD,
            prompt_type = PromptType.SKILLS_FLASH_CARD_FACTS,
            item_count = 4
        )
        if supports_voice:
            lesson_position = PostDialogUtils.increment_lesson_position(lesson_position)
            self.vocabulary_services.handle_drills_for_combining_vocabulary_and_dialog(
                vocabularies = dialog_dto.vocabularies.data, 
                lines = dialog_dto.lines, 
                request_dto = PostDialogUtils.create_request_dto_instance(request_dto, lesson_position, lesson_flow_group),
                drill_type = DrillType.SPOKEN_ANSWER,
                prompt_type = PromptType.SKILLS_SPOKEN_EXPECTED_ANSWER,
                item_count = 2
            )
            
            lesson_position = PostDialogUtils.increment_lesson_position(lesson_position)
            self.vocabulary_services.handle_drills_for_combining_vocabulary_and_dialog(
                vocabularies = dialog_dto.vocabularies.data, 
                lines = dialog_dto.lines, 
                request_dto = PostDialogUtils.create_request_dto_instance(request_dto, lesson_position, lesson_flow_group),
                drill_type = DrillType.PRACTICE_WHAT_YOU_KNOW,
                prompt_type = PromptType.SKILLS_PRACTICE_WHAT_YOU_KNOW,
                item_count = 2
            )
            

        
        request_dto.event_history[AIJobEvent.START_DRILL_GENERATION.value] = AIJobEventStatus.COMPLETE.value


