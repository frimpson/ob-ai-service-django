import json
import os
import random
import time
import copy

from apps.ai.services.shorts_activity_services import ShortsActivityServices
from apps.ai.api.dtos.vocabulary_wrapper_dto import VocabularyWrapperDto
from apps.ai.services.reading_activity_services import ReadingActivityServices
from apps.ai.services.skills_activity_services import SkillsActivityServices
from apps.ai.services.conversation_activity_services import ConversationActivityServices
from apps.ai.services.pronunciation_activity_services import PronunciationActivityServices
from apps.ai.services.evaluation_activity_services import EvaluationActivityServices
from apps.ai.api.dtos.dialog_dto import DialogDto
from apps.ai.api.dtos.vocabulary_dto import VocabularyDto
from apps.ai.constants.enums import LessonStyle, PromptType
from apps.ai.api.dtos.request_data_dto import RequestDataDto
from apps.ai.services.vocabulary_services import VocabularyServices
from apps.ai.services.voice_provider_services import VoiceProviderServices
from apps.ai.utils.debug_utils import DebugUtils
from apps.ai.constants.enums import AIJobEvent, AIJobEventStatus, DrillType, WebhookEvent, Usage   
from apps.ai.utils.post_dialog_utils import PostDialogUtils


class PostDialogServices: 
    vocabulary_services: VocabularyServices
    system_prompt: str
    webhook_url: str = f'{os.getenv("URL_BE_NESTJS")}/drills/ai/webhook'

    def __init__(self):
        self.vocabulary_services = VocabularyServices()                  
            
             
    def post_dialog_creation(self, dialog_dto: DialogDto, request_dto:RequestDataDto, vocab_dtos: VocabularyWrapperDto = None, dialog_data: any = None):
        DebugUtils.log_on_demand('_post_dialog_creation', dialog_dto, toggle=False)
        
        if dialog_dto.vocabularies is None or len(dialog_dto.vocabularies.data) <= 0:
            raise ValueError("Failed to generate dialog vocabularies: dialog vocabularies cannot be empty")
        

        
        if request_dto.course_data.get('usage') == Usage.COURSE.value:
            ConversationActivityServices()._activity_creation_for_conversation_course(dialog_dto=dialog_dto, request_dto=request_dto, dialog_data=dialog_data)
        elif request_dto.course_data.get('usage') == Usage.PRONUNCIATION.value:
            PronunciationActivityServices()._activity_creation_for_pronunciation_course(dialog_dto=dialog_dto, request_dto=request_dto, dialog_data=dialog_data)
        elif request_dto.course_data.get('usage') == Usage.SHORTS_COURSE.value:
            ShortsActivityServices()._activity_creation_for_shorts_course(dialog_dto=dialog_dto, request_dto=request_dto, dialog_data=dialog_data)
        elif request_dto.course_data.get('usage') == Usage.SKILLS_COURSE.value:
            SkillsActivityServices().activity_creation_for_skills_course(dialog_dto=dialog_dto, request_dto=request_dto, dialog_data=dialog_data)
        elif request_dto.course_data.get('usage') == Usage.LESSON_EVALUATION.value:
            EvaluationActivityServices().activity_creation_for_lesson_evaluation(dialog_dto=dialog_dto, request_dto=request_dto, vocab_dtos=vocab_dtos, dialog_data=dialog_data)    
        elif request_dto.course_data.get('usage') == Usage.LESSON_EVALUATION_READING.value:
            EvaluationActivityServices().activity_creation_for_lesson_evaluation_reading(dialog_dto=dialog_dto, request_dto=request_dto, vocab_dtos=vocab_dtos, dialog_data=dialog_data)   
        elif request_dto.course_data.get('usage') == Usage.READING_COURSE.value:
            ReadingActivityServices()._activity_creation_for_reading_course(dialog_dto=dialog_dto, request_dto=request_dto, vocab_dtos=vocab_dtos, dialog_data=dialog_data)
        else:
            DebugUtils.logger.error(f'post_dialog_creation Usage not supported: {request_dto.course_data.usage}')
            DebugUtils.log_on_demand('post_dialog_creation', 'Usage not supported', toggle=True)

    
        
    
    
           
    
    
        
