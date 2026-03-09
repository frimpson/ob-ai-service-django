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


class ConversationActivityServices: 
    vocabulary_services: VocabularyServices
    system_prompt: str
    webhook_url: str = f'{os.getenv("URL_BE_NESTJS")}/drills/ai/webhook'


    def __init__(self):
        self.vocabulary_services = VocabularyServices()

  
            
    
    ###### LISTENING FOCUS ######
    
    def _chunk_conversation_listening_focus(self, args: _ActivityProcessingArgs):
        
        args.lesson_position = PostDialogUtils.increment_lesson_position(args.lesson_position)
        self.vocabulary_services.handle_drills_for_vocabulary(
                vocabularies = args.vocab_chunk.data, 
                request_dto = PostDialogUtils.create_request_dto_instance(args.request_dto, args.lesson_position, args.lesson_flow_group), 
                drill_type = DrillType.TRUE_FALSE,
                prompt_type= PromptType.TRUE_FALSE_READING,
                item_count = 5
            )
        matching_lines = PostDialogUtils.find_dialog_lines(args.dialog_dto, args.vocab_chunk.data)
        if args.supports_voice and matching_lines:
            args.lesson_position = PostDialogUtils.increment_lesson_position(args.lesson_position)
            self.vocabulary_services.handle_drills_for_combining_vocabulary_and_dialog(
                    vocabularies = args.vocab_chunk.data,
                    lines = matching_lines, 
                    request_dto = PostDialogUtils.create_request_dto_instance(args.request_dto, args.lesson_position, args.lesson_flow_group), 
                    drill_type = DrillType.LISTENING_MULTIPLE_CHOICES,
                    prompt_type = PromptType.MULTIPLE_CHOICES_LISTENING_VOCABULARY,
                    item_count = 3
                    )
            args.lesson_position = PostDialogUtils.increment_lesson_position(args.lesson_position)
            self.vocabulary_services.handle_drills_for_dialog(
                    lines = matching_lines, 
                    request_dto = PostDialogUtils.create_request_dto_instance(args.request_dto, args.lesson_position, args.lesson_flow_group), 
                    drill_type = DrillType.SPEAKING_ANALYZER,
                    prompt_type = PromptType.SPEAKING_ANALYZER_SENTENCE,
                    item_count = 1
                    )
            
        args.lesson_position = PostDialogUtils.increment_lesson_position(args.lesson_position)
        self.vocabulary_services.handle_drills_for_vocabulary(
                vocabularies = args.vocab_chunk.data, 
                request_dto = PostDialogUtils.create_request_dto_instance(args.request_dto, args.lesson_position, args.lesson_flow_group), 
                drill_type = DrillType.MATCHING,
                prompt_type= PromptType.MATCHING,
                item_count = 2,
                )
        if args.supports_voice and matching_lines:
            args.lesson_position = PostDialogUtils.increment_lesson_position(args.lesson_position)
            self.vocabulary_services.handle_drills_for_dialog(
                lines = matching_lines, 
                request_dto = PostDialogUtils.create_request_dto_instance(args.request_dto, args.lesson_position, args.lesson_flow_group), 
                drill_type = DrillType.SPOKEN_ANSWER,
                prompt_type = PromptType.SPOKEN_ANSWER,
                item_count = 1
                )
            
        args.lesson_position = PostDialogUtils.handle_flashcard_kanji(args, self.vocabulary_services)

        return args.lesson_position

    ###### GRAMMAR FOCUS ######
    def _chunk_conversation_grammar_focus(self, args: _ActivityProcessingArgs):
        
        args.lesson_position = PostDialogUtils.increment_lesson_position(args.lesson_position)
        self.vocabulary_services.handle_drills_for_vocabulary(
                vocabularies = args.vocab_chunk.data, 
                request_dto = PostDialogUtils.create_request_dto_instance(args.request_dto, args.lesson_position, args.lesson_flow_group), 
                drill_type = DrillType.TRUE_FALSE,
                prompt_type= PromptType.TRUE_FALSE_READING,
                item_count = 5
            )
        
        args.lesson_position = PostDialogUtils.increment_lesson_position(args.lesson_position)
        self.vocabulary_services.handle_drills_for_vocabulary(
            vocabularies = args.vocab_chunk.data, 
            request_dto = PostDialogUtils.create_request_dto_instance(args.request_dto, args.lesson_position, args.lesson_flow_group), 
            drill_type = DrillType.MULTIPLE_CHOICES,
            prompt_type = PromptType.MULTIPLE_CHOICES_READING,
            item_count = 4
            )
        
        args.lesson_position = PostDialogUtils.increment_lesson_position(args.lesson_position)
        self.vocabulary_services.handle_drills_for_vocabulary(
            vocabularies = args.vocab_chunk.data, 
            request_dto = PostDialogUtils.create_request_dto_instance(args.request_dto, args.lesson_position, args.lesson_flow_group), 
            drill_type = DrillType.MATCHING,
            prompt_type= PromptType.MATCHING,
            item_count = 2,
            )
        
        matching_lines = PostDialogUtils.find_dialog_lines(args.dialog_dto, args.vocab_chunk.data)
        if matching_lines:
            args.lesson_position = PostDialogUtils.increment_lesson_position(args.lesson_position)
            self.vocabulary_services.handle_drills_for_dialog(
            lines = args.dialog_dto.lines, 
            request_dto = PostDialogUtils.create_request_dto_instance(args.request_dto, args.lesson_position, args.lesson_flow_group), 
            drill_type = DrillType.MULTIPLE_CHOICES,
            prompt_type = PromptType.MULTIPLE_CHOICES_DIALOG_GRAMMAR,
            item_count = 4
            )
            
            args.lesson_position = PostDialogUtils.increment_lesson_position(args.lesson_position)
            PostDialogUtils.handle_syntax_drill(args.dialog_dto.lines, 
                                                         args.request_dto, 
                                                         PromptType.FLASH_CARD_SYNTAX_INVERSE, 
                                                         args.lesson_position,
                                                         args.lesson_flow_group,
                                                         self.vocabulary_services)
        if args.supports_voice and matching_lines:
            args.lesson_position = PostDialogUtils.increment_lesson_position(args.lesson_position)
            self.vocabulary_services.handle_drills_for_dialog(
                    lines = matching_lines, 
                    request_dto = PostDialogUtils.create_request_dto_instance(args.request_dto, args.lesson_position, args.lesson_flow_group), 
                    drill_type = DrillType.SPEAKING_ANALYZER,
                    prompt_type = PromptType.SPEAKING_ANALYZER_SENTENCE,
                    item_count = 1
                    )
            args.lesson_position = PostDialogUtils.increment_lesson_position(args.lesson_position)
            self.vocabulary_services.handle_drills_for_dialog(
                lines = matching_lines, 
                request_dto = PostDialogUtils.create_request_dto_instance(args.request_dto, args.lesson_position, args.lesson_flow_group), 
                drill_type = DrillType.LISTENING_MULTIPLE_CHOICES,
                prompt_type = PromptType.MULTIPLE_CHOICES_DIALOG_LISTENING,
                item_count = 3
                )  
        if matching_lines:
            PostDialogUtils.handle_syntax_drill(matching_lines, 
                                                            args.request_dto, 
                                                            PromptType.FLASH_CARD_SYNTAX, 
                                                            args.lesson_position,
                                                            args.lesson_flow_group,
                                                            self.vocabulary_services)
            
        args.lesson_position = PostDialogUtils.handle_flashcard_kanji(args, self.vocabulary_services)
        return args.lesson_position
            
    ###### SPEAKING FOCUS ######
    def _chunk_conversation_speaking_focus(self, args: _ActivityProcessingArgs):
        args.lesson_position = PostDialogUtils.increment_lesson_position(args.lesson_position)
        self.vocabulary_services.handle_drills_for_vocabulary(
            vocabularies = args.vocab_chunk.data, 
            request_dto = PostDialogUtils.create_request_dto_instance(args.request_dto, args.lesson_position, args.lesson_flow_group), 
            drill_type = DrillType.MATCHING,
            prompt_type= PromptType.MATCHING,
            item_count = 2,
            )
        if args.supports_voice: 
            args.lesson_position = PostDialogUtils.increment_lesson_position(args.lesson_position)
            self.vocabulary_services.handle_drills_for_vocabulary(
                    vocabularies = args.vocab_chunk.data, 
                    request_dto = PostDialogUtils.create_request_dto_instance(args.request_dto, args.lesson_position, args.lesson_flow_group), 
                    drill_type = DrillType.SPOKEN_ANSWER,
                    prompt_type = PromptType.SPOKEN_EXPECTED_ANSWER_WORD,
                    item_count = 5
                    )
        matching_lines = PostDialogUtils.find_dialog_lines(args.dialog_dto, args.vocab_chunk.data)
        if args.supports_voice and matching_lines:
            args.lesson_position = PostDialogUtils.increment_lesson_position(args.lesson_position)
            self.vocabulary_services.handle_drills_for_dialog(
                lines = matching_lines, 
                request_dto = PostDialogUtils.create_request_dto_instance(args.request_dto, args.lesson_position, args.lesson_flow_group), 
                drill_type = DrillType.SPEAKING_ANALYZER,
                prompt_type = PromptType.SPEAKING_ANALYZER_SENTENCE,
                item_count = 2
                )
            args.lesson_position = PostDialogUtils.increment_lesson_position(args.lesson_position)
            self.vocabulary_services.handle_drills_for_combining_vocabulary_and_dialog(
                    vocabularies = args.vocab_chunk.data,
                    lines = matching_lines, 
                    request_dto = PostDialogUtils.create_request_dto_instance(args.request_dto, args.lesson_position, args.lesson_flow_group), 
                    drill_type = DrillType.LISTENING_MULTIPLE_CHOICES,
                    prompt_type = PromptType.MULTIPLE_CHOICES_LISTENING_VOCABULARY,
                    item_count = 3
                    )
            args.lesson_position = PostDialogUtils.increment_lesson_position(args.lesson_position)
            self.vocabulary_services.handle_drills_for_dialog(
                lines = matching_lines, 
                request_dto = PostDialogUtils.create_request_dto_instance(args.request_dto, args.lesson_position, args.lesson_flow_group), 
                drill_type = DrillType.SPOKEN_ANSWER,
                prompt_type = PromptType.SPOKEN_ANSWER,
                item_count = 1
                )
            args.lesson_position = PostDialogUtils.increment_lesson_position(args.lesson_position)
            self.vocabulary_services.handle_drills_for_dialog(
                lines = matching_lines, 
                request_dto = PostDialogUtils.create_request_dto_instance(args.request_dto, args.lesson_position, args.lesson_flow_group), 
                drill_type = DrillType.LISTENING_MULTIPLE_CHOICES,
                prompt_type = PromptType.MULTIPLE_CHOICES_LISTENING,
                item_count = 2
                )  
        
        args.lesson_position = PostDialogUtils.handle_flashcard_kanji(args, self.vocabulary_services)
            
        return args.lesson_position

    
    ###### VOCABULARY FOCUS ######
    def _chunk_conversation_vocabulary_focus(self, args: _ActivityProcessingArgs):
        matching_lines = PostDialogUtils.find_dialog_lines(args.dialog_dto, args.vocab_chunk.data)
        
        args.lesson_position = PostDialogUtils.increment_lesson_position(args.lesson_position)
        self.vocabulary_services.handle_drills_for_vocabulary(
            vocabularies = args.vocab_chunk.data, 
            request_dto = PostDialogUtils.create_request_dto_instance(args.request_dto, args.lesson_position, args.lesson_flow_group), 
            drill_type = DrillType.MATCHING,
            prompt_type= PromptType.MATCHING,
            item_count = 2,
            )
        
        args.lesson_position = PostDialogUtils.increment_lesson_position(args.lesson_position)
        self.vocabulary_services.handle_drills_for_vocabulary(
            vocabularies = args.vocab_chunk.data, 
            request_dto = PostDialogUtils.create_request_dto_instance(args.request_dto, args.lesson_position, args.lesson_flow_group), 
            drill_type = DrillType.MULTIPLE_CHOICES,
            prompt_type = PromptType.MULTIPLE_CHOICES_READING,
            item_count = 4
            )
        if args.supports_voice and matching_lines:
            args.lesson_position = PostDialogUtils.increment_lesson_position(args.lesson_position)
            self.vocabulary_services.handle_drills_for_dialog(
                lines = matching_lines, 
                request_dto = PostDialogUtils.create_request_dto_instance(args.request_dto, args.lesson_position, args.lesson_flow_group), 
                drill_type = DrillType.SPEAKING_ANALYZER,
                prompt_type = PromptType.SPEAKING_ANALYZER_SENTENCE,
                item_count = 1
                )
        
        
        args.lesson_position = PostDialogUtils.increment_lesson_position(args.lesson_position)
        self.vocabulary_services.handle_drills_for_vocabulary(
            vocabularies = args.vocab_chunk.data, 
            request_dto = PostDialogUtils.create_request_dto_instance(args.request_dto, args.lesson_position, args.lesson_flow_group), 
            drill_type = DrillType.TRUE_FALSE,
            prompt_type= PromptType.TRUE_FALSE_READING,
            item_count = 4,
            )
        if args.supports_voice and matching_lines:
            args.lesson_position = PostDialogUtils.increment_lesson_position(args.lesson_position)
            self.vocabulary_services.handle_drills_for_dialog(
                lines = matching_lines, 
                request_dto = PostDialogUtils.create_request_dto_instance(args.request_dto, args.lesson_position, args.lesson_flow_group), 
                drill_type = DrillType.SPEAKING_ANALYZER,
                prompt_type = PromptType.SPEAKING_ANALYZER_SENTENCE,
                item_count = 2
                )
            args.lesson_position = PostDialogUtils.increment_lesson_position(args.lesson_position)
            self.vocabulary_services.handle_drills_for_combining_vocabulary_and_dialog(
                    vocabularies = args.vocab_chunk.data,
                    lines = matching_lines, 
                    request_dto = PostDialogUtils.create_request_dto_instance(args.request_dto, args.lesson_position, args.lesson_flow_group), 
                    drill_type = DrillType.LISTENING_MULTIPLE_CHOICES,
                    prompt_type = PromptType.MULTIPLE_CHOICES_LISTENING_VOCABULARY,
                    item_count = 3
                    )
            args.lesson_position = PostDialogUtils.increment_lesson_position(args.lesson_position)
            self.vocabulary_services.handle_drills_for_dialog(
                lines = matching_lines, 
                request_dto = PostDialogUtils.create_request_dto_instance(args.request_dto, args.lesson_position, args.lesson_flow_group), 
                drill_type = DrillType.SPOKEN_ANSWER,
                prompt_type = PromptType.SPOKEN_ANSWER,
                item_count = 1
                ) 
        args.lesson_position = PostDialogUtils.handle_flashcard_kanji(args, self.vocabulary_services)
            
        return args.lesson_position
    
    def _chunk_conversation_all_skills_practiced(self, args: _ActivityProcessingArgs):
        matching_lines = PostDialogUtils.find_dialog_lines(args.dialog_dto, args.vocab_chunk.data)
        args.lesson_position = PostDialogUtils.increment_lesson_position(args.lesson_position)
        self.vocabulary_services.handle_drills_for_vocabulary(
            vocabularies = args.vocab_chunk.data, 
            request_dto = PostDialogUtils.create_request_dto_instance(args.request_dto, args.lesson_position, args.lesson_flow_group), 
            drill_type = DrillType.MATCHING,
            prompt_type= PromptType.MATCHING,
            item_count = 2,
            )
        args.lesson_position = PostDialogUtils.increment_lesson_position(args.lesson_position)
        self.vocabulary_services.handle_drills_for_vocabulary(
            vocabularies = args.vocab_chunk.data, 
            request_dto = PostDialogUtils.create_request_dto_instance(args.request_dto, args.lesson_position, args.lesson_flow_group), 
            drill_type = DrillType.MULTIPLE_CHOICES,
            prompt_type = PromptType.MULTIPLE_CHOICES_READING,
            item_count = 4
            )
        
        if matching_lines:
            args.lesson_position = PostDialogUtils.increment_lesson_position(args.lesson_position)
            self.vocabulary_services.handle_drills_for_dialog(
                lines = args.dialog_dto.lines, 
                request_dto = PostDialogUtils.create_request_dto_instance(args.request_dto, args.lesson_position, args.lesson_flow_group), 
                drill_type = DrillType.MULTIPLE_CHOICES,
                prompt_type = PromptType.MULTIPLE_CHOICES_DIALOG_GRAMMAR,
                item_count = 2
                )
        if args.supports_voice: 
            args.lesson_position = PostDialogUtils.increment_lesson_position(args.lesson_position)
            self.vocabulary_services.handle_drills_for_vocabulary(
                    vocabularies = args.vocab_chunk.data, 
                    request_dto = PostDialogUtils.create_request_dto_instance(args.request_dto, args.lesson_position, args.lesson_flow_group), 
                    drill_type = DrillType.SPOKEN_ANSWER,
                    prompt_type = PromptType.SPOKEN_EXPECTED_ANSWER_WORD,
                    item_count = 5
                    )
        if args.supports_voice and matching_lines:
            args.lesson_position = PostDialogUtils.increment_lesson_position(args.lesson_position)
            self.vocabulary_services.handle_drills_for_dialog(
                lines = matching_lines, 
                request_dto = PostDialogUtils.create_request_dto_instance(args.request_dto, args.lesson_position, args.lesson_flow_group), 
                drill_type = DrillType.SPEAKING_ANALYZER,
                prompt_type = PromptType.SPEAKING_ANALYZER_SENTENCE,
                item_count = 2
                )
            args.lesson_position = PostDialogUtils.increment_lesson_position(args.lesson_position)
            self.vocabulary_services.handle_drills_for_combining_vocabulary_and_dialog(
                vocabularies = args.vocab_chunk.data,
                lines = matching_lines, 
                request_dto = PostDialogUtils.create_request_dto_instance(args.request_dto, args.lesson_position, args.lesson_flow_group), 
                drill_type = DrillType.LISTENING_MULTIPLE_CHOICES,
                prompt_type = PromptType.MULTIPLE_CHOICES_LISTENING_VOCABULARY,
                item_count = 2
                )
            args.lesson_position = PostDialogUtils.increment_lesson_position(args.lesson_position)
            self.vocabulary_services.handle_drills_for_dialog(
                lines = matching_lines, 
                request_dto = PostDialogUtils.create_request_dto_instance(args.request_dto, args.lesson_position, args.lesson_flow_group), 
                drill_type = DrillType.SPOKEN_ANSWER,
                prompt_type = PromptType.SPOKEN_ANSWER,
                item_count = 1
                )
            args.lesson_position = PostDialogUtils.increment_lesson_position(args.lesson_position)
            self.vocabulary_services.handle_drills_for_dialog(
                lines = matching_lines, 
                request_dto = PostDialogUtils.create_request_dto_instance(args.request_dto, args.lesson_position, args.lesson_flow_group), 
                drill_type = DrillType.LISTENING_MULTIPLE_CHOICES,
                prompt_type = PromptType.MULTIPLE_CHOICES_LISTENING,
                item_count = 2
                )

        
        args.lesson_position = PostDialogUtils.handle_flashcard_kanji(args, self.vocabulary_services)

        return args.lesson_position

    def _activity_creation_for_conversation_course(self, dialog_dto: DialogDto, request_dto:RequestDataDto, dialog_data: any = None):
        try:
            voice_provider_services = VoiceProviderServices()
            available_voices = voice_provider_services.get_available_voices(request_dto.course_data['courseLanguageCode'])
            supports_voice = available_voices and len(available_voices) > 0
            
            level = request_dto.course_data['level']
            
            dialog_content_config = FileReaderUtils.read_dialog_content_config()
            vocab_max_count = dialog_content_config['vocabulary']['newVocabularyCount'][str(level)]

            PostDialogUtils.sync_syllabus_vocabularies_to_dialog(dialog_dto, request_dto, vocab_max_count)
            request_dto.ai_task_inputs['dialog_data'] = dialog_data
            
            
            
            if level < 3:
                chunk_size = 6
            elif level < 5:
                chunk_size = 7
            else:
                chunk_size = 8
                
                
            DebugUtils.log_on_demand(f'===_activity_creation_for_converation_course chunk_size {chunk_size}', chunk_size, toggle=False)
            vocab_chunks = PostDialogUtils.split_vocabularies(chunk_size=chunk_size, dialog_dto=dialog_dto)
            DebugUtils.log_on_demand(f'===_activity_creation_for_converation_course vocab_chunks {len(vocab_chunks)}', len(vocab_chunks), toggle=False)
            lesson_position = 1
            lesson_flow_group = 1000
            request_dto.type = WebhookEvent.UNDEFINED
            learning_focus = request_dto.ai_task_inputs.get('learning_focus')
            
            for index, vocab_chunk in enumerate(vocab_chunks):
                args = _ActivityProcessingArgs(
                    vocab_chunk=vocab_chunk,
                    request_dto=request_dto,
                    supports_voice=supports_voice,
                    lesson_position=lesson_position,
                    dialog_dto=dialog_dto,
                    lesson_flow_group=lesson_flow_group
                )
                
                
                DebugUtils.logger.info(f'_activity_creation_for_converation_course lesson position {lesson_position}')
                DebugUtils.logger.info(f'++=== index {index} ===++')
                
                PostDialogUtils.generate_lesson_inputs_response(
                    PostDialogUtils.create_request_dto_instance(request_dto, lesson_position, lesson_flow_group), 
                    lesson_position, 
                    lesson_flow_group, 
                    vocab_chunk, 
                    self.webhook_url)


                
                if learning_focus == LessonStyle.LISTENING_FOCUSED.value :
                    lesson_position = self._chunk_conversation_listening_focus(args)
                elif learning_focus == LessonStyle.GRAMMAR_FOCUSED.value:
                    lesson_position = self._chunk_conversation_grammar_focus(args)
                elif learning_focus == LessonStyle.SPEAKING_FOCUSED.value:
                    lesson_position = self._chunk_conversation_speaking_focus(args)
                elif learning_focus == LessonStyle.VOCABULARY_FOCUSED.value:
                    lesson_position = self._chunk_conversation_vocabulary_focus(args)
                elif learning_focus == LessonStyle.ALL_SKILLS_PRACTICED.value:
                    lesson_position = self._chunk_conversation_all_skills_practiced(args)
                else:
                    lesson_position = self._chunk_conversation_listening_focus(args)
                
                DebugUtils.logger.info(f'+++>> _activity_creation_for_converation_course lesson position {lesson_position}')
                DebugUtils.logger.info(f'+++>> _activity_creation_for_converation_course lesson_flow_group {lesson_flow_group}')  
                lesson_flow_data = PostDialogUtils.new_lesson_flow_group(lesson_flow_group, lesson_position)
                lesson_flow_group = lesson_flow_data['lesson_flow_group']
                lesson_position = lesson_flow_data['lesson_position']


                time.sleep(2)
            
            DebugUtils.logger.info(f'===_activity_creation_for_converation_course lesson position {lesson_position}')
            DebugUtils.logger.info(f'===_activity_creation_for_converation_course lesson_flow_group {lesson_flow_group}')
            
            lesson_position = PostDialogUtils.increment_lesson_position(lesson_position)
            self.vocabulary_services.handle_drills_for_dialog(
                lines = dialog_dto.lines, 
                request_dto = PostDialogUtils.create_request_dto_instance(request_dto, lesson_position, lesson_flow_group), 
                drill_type = DrillType.LISTENING_MULTIPLE_CHOICES,
                prompt_type = PromptType.MULTIPLE_CHOICES_LISTENING_GRAMMAR,
                item_count = 4
                ) 
             
            #### CREATE DIALOG 
            lesson_flow_data = PostDialogUtils.new_lesson_flow_group(lesson_flow_group, lesson_position)
            lesson_flow_group = lesson_flow_data['lesson_flow_group']
            lesson_position = lesson_flow_data['lesson_position']
            
            PostDialogUtils.response_dialog_lines_to_webhook(lines = dialog_dto.lines, 
                                                generated_dialog = dialog_dto.to_dict(), 
                                                request_dto = PostDialogUtils.create_request_dto_instance(request_dto, lesson_position, lesson_flow_group))
            
            
            
            
            
            #### AFTER DIALOG  
            lesson_flow_data = PostDialogUtils.new_lesson_flow_group(lesson_flow_group, lesson_position)
            lesson_flow_group = lesson_flow_data['lesson_flow_group']
            lesson_position = lesson_flow_data['lesson_position']
            lesson_position = PostDialogUtils.increment_lesson_position(lesson_position)
            
            DebugUtils.logger.info(f'===++_activity_creation_for_converation_course lesson position {lesson_position}')
            DebugUtils.logger.info(f'===++_activity_creation_for_converation_course lesson_flow_group {lesson_flow_group}')
            
            self.vocabulary_services.handle_drills_for_dialog(
                lines = dialog_dto.lines, 
                request_dto = PostDialogUtils.create_request_dto_instance(request_dto, lesson_position, lesson_flow_group), 
                drill_type = DrillType.TRUE_FALSE,
                prompt_type = PromptType.TRUE_FALSE_DIALOG,
                item_count = 3
            )
            
            lesson_position = PostDialogUtils.increment_lesson_position(lesson_position)
            self.vocabulary_services.handle_drills_for_combining_vocabulary_and_dialog(
                vocabularies = dialog_dto.vocabularies.data,
                lines = dialog_dto.lines, 
                request_dto = PostDialogUtils.create_request_dto_instance(request_dto, lesson_position, lesson_flow_group), 
                drill_type = DrillType.LISTENING_MULTIPLE_CHOICES,
                prompt_type = PromptType.MULTIPLE_CHOICES_DIALOG_LISTENING,
                item_count = 2
            )

            if supports_voice: 
                lesson_position = PostDialogUtils.increment_lesson_position(lesson_position)
                self.vocabulary_services.handle_drills_for_dialog(
                        lines = dialog_dto.lines, 
                        request_dto = PostDialogUtils.create_request_dto_instance(request_dto, lesson_position, lesson_flow_group), 
                        drill_type = DrillType.SPOKEN_ANSWER,
                        prompt_type = PromptType.SPOKEN_EXPECTED_ANSWER,
                        item_count = 2
                        )

            lesson_position = PostDialogUtils.increment_lesson_position(lesson_position)
            invert_req_dto = PostDialogUtils.create_request_dto_instance(request_dto, lesson_position, lesson_flow_group)    
            filtered_lines = PostDialogUtils.filter_dialog_lines_for_syntax_drill(dialog_dto, 2)
            for filtered_line in filtered_lines:
                PostDialogUtils.handle_syntax_drill([filtered_line], 
                                                    invert_req_dto, 
                                                    PromptType.FLASH_CARD_SYNTAX_INVERSE, 
                                                    lesson_position,
                                                    lesson_flow_group,
                                                    self.vocabulary_services,
                                                    item_count=4)
                
                lesson_position = PostDialogUtils.increment_lesson_position(lesson_position)
                req_dto = PostDialogUtils.create_request_dto_instance(invert_req_dto, lesson_position, lesson_flow_group)
                PostDialogUtils.handle_syntax_drill([filtered_line], 
                                                    req_dto, 
                                                    PromptType.FLASH_CARD_SYNTAX, 
                                                    lesson_position,
                                                    lesson_flow_group,
                                                    self.vocabulary_services,
                                                    item_count=4)

                
            lesson_position = PostDialogUtils.increment_lesson_position(lesson_position)
            self.vocabulary_services.handle_drills_for_dialog(
                lines = dialog_dto.lines, 
                request_dto = PostDialogUtils.create_request_dto_instance(req_dto, lesson_position, lesson_flow_group), 
                drill_type = DrillType.MULTIPLE_CHOICES,
                prompt_type = PromptType.MULTIPLE_CHOICES_DIALOG_GRAMMAR,
                item_count = 4
                )
            
            if supports_voice:
                lesson_position = PostDialogUtils.increment_lesson_position(lesson_position)
                self.vocabulary_services.handle_drills_for_dialog(
                    lines = dialog_dto.lines, 
                    request_dto = PostDialogUtils.create_request_dto_instance(request_dto, lesson_position, lesson_flow_group), 
                    drill_type = DrillType.PRACTICE_WHAT_YOU_KNOW,
                    prompt_type = PromptType.PRACTICE_WHAT_YOU_KNOW,
                    item_count = 2
                )

            if supports_voice:
                DebugUtils.logger.info(f'_activity_creation_for_converation_course lesson position {lesson_position}')
                lesson_position = PostDialogUtils.increment_lesson_position(lesson_position)
                self.vocabulary_services.handle_drills_for_dialog(
                        lines = dialog_dto.lines, 
                        request_dto = PostDialogUtils.create_request_dto_instance(request_dto, lesson_position, lesson_flow_group ), 
                        drill_type = DrillType.SPEAKING_ANALYZER,
                        prompt_type = PromptType.SPEAKING_ANALYZER_SENTENCE,
                        item_count = 3
                )
            
            request_dto.event_history[AIJobEvent.START_DRILL_GENERATION.value] = AIJobEventStatus.COMPLETE.value
        except Exception as e:
            DebugUtils.logger.error(f'===_activity_creation_for_converation_course error {e}')
            


