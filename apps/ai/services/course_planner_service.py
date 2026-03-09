from lzma import is_check_supported
from queue import Queue
from apps.ai.api.ai_services.token_estimation_service import TokenEstimationPolicy
from apps.ai.prompts.prompt_utils_course_planner_pronounciation import PromptUtilsCoursePlannerPronounciation
from apps.ai.prompts.prompt_utils_course_planner_reading import PromptUtilsCoursePlannerReading
from apps.ai.prompts.prompt_utils_course_planner_skills import PromptUtilsCoursePlannerSkills
from apps.ai.prompts.prompt_utils_course_planner_conversation import PromptUtilsCoursePlannerConversation
from apps.ai.api.ai_services.anthropic_chat_services import AnthropicChatService
from apps.ai.services.course_planner_dialog_services import CoursePlannerDialogServices
from apps.ai.api.dtos.request_data_dto import RequestDataDto
from apps.ai.assistants import OpenAIAssistants
from jsonschema import validate
from apps.ai.constants.enums import AiProvider, Usage, WebhookEvent
from apps.ai.services.ai_job_response_services import AiJobResponseServices
from apps.ai.api.ai_services.openai_chat_services import OpenAIChatService
from apps.ai.services.webhook_services import WebhookServices
from apps.ai.utils.course_usage_utils import is_conversation_course, is_language_course, is_pronunciation_course, is_reading_course, is_skills_course
from apps.ai.utils.course_planner_validator import CoursePlannerValidator
from apps.ai.utils.debug_utils import DebugUtils
from apps.ai.utils.exception_utils import ExceptionUtils
from apps.ai.api.ai_services.gemini_chat_services import GeminiChatService
from utils.json_utils import JsonUtils
import os
import base64
from apps.ai.api.ai_services.ai_management_services import AiManagementServices
import logging
from typing import List, Dict, Any
import json
import copy
from concurrent.futures import ThreadPoolExecutor, as_completed

# Optional NumPy import with graceful fallback
try:
    import numpy as np
    _NUMPY_AVAILABLE = True
except Exception:
    np = None  # type: ignore
    _NUMPY_AVAILABLE = False

# Optional sklearn imports with graceful fallback
try:
    from sklearn.cluster import KMeans
    from sklearn.metrics.pairwise import cosine_similarity
    _SKLEARN_AVAILABLE = True
except Exception:
    _SKLEARN_AVAILABLE = False





class CoursePlannerServices:
    _RETRY_TEMPERATURES = [0.3, 0.4, 0.6]
    _PARALLEL_LESSON_DETAILS_MAX_WORKERS = 3
    _assistant: OpenAIAssistants
    uuid_queue: Queue
    logger = logging.getLogger('ai')

    def __init__(self, 
                 assistant_data: dict, 
                 target_language: str,  
                 instructional_language: str , 
                 lesson_count: int, 
                 level: str = "1", 
                 prompt: str = None,
                 usage: Usage = Usage.COURSE):

        self.uuid_queue = Queue()

        if target_language.strip() == "":
            raise ValueError("Target language cannot be empty")
        
        if instructional_language.strip() == "":
            raise ValueError("Instructional language cannot be empty")
        
        self._target_language = target_language
        self._instructional_language = instructional_language
        self._level = level
        self._lesson_count = lesson_count
        self.system_prompt = "You are an expert instructional designer specializing in creating engaging content for learning."
        
        self._assistant = OpenAIAssistants(assistant_data = assistant_data, instructions = "")
        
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
        
    def get_vocabulary_for_lesson_index(self, vocabulary_lists, lesson: dict) -> list | None:
        """Return a list of terms from the vocabulary lesson matching the lesson by ID."""
        if vocabulary_lists is None or lesson is None:
            return None
        if isinstance(vocabulary_lists, str):
            try:
                vocabulary_lists = json.loads(vocabulary_lists) if vocabulary_lists else None
            except json.JSONDecodeError:
                return None
        if not isinstance(vocabulary_lists, dict):
            return None
        
        lesson_id = lesson.get("id")
        if not lesson_id:
            return None
        
        sections = vocabulary_lists.get("sections") or []
        for section in sections:
            lessons = section.get("lessons") or []
            for vocab_lesson in lessons:
                if vocab_lesson.get("id") == lesson_id:
                    key_terms = vocab_lesson.get("keyTerms") or []
                    return [kt.get("term") for kt in key_terms]
        
        return None
        
    def response_running_status_to_webhook(self, request_dto:RequestDataDto, type = WebhookEvent):
        WebhookServices.send_running_status_response_to_course_webhook(request_dto, type = type)
        self.uuid_queue.put(request_dto.assistant_data["currentUuid"])
        
    def response_course_planner_result_to_webhook(self, request_dto:RequestDataDto):
        BE_host = os.getenv('URL_BE_NESTJS')
        webhook_url = f'{BE_host}/course-planner/ai/webhook'
        try:
            uuid = self.uuid_queue.get()
            while uuid == None:
                return
            
            data = self.generate_course_planner_start(request_dto, WebhookEvent.COURSE_PLANNER_GENERATED)
            
            request_dto.assistant_data["assistantUuid"] = uuid
            request_dto.assistant_data["assistantId"] = self._assistant.assistant.id
            request_dto.assistant_data["threadId"] = data['thread_id']
            
                
            response = AiJobResponseServices.generate_completed_response(
                request_dto,
                data = data,
                type = WebhookEvent.COURSE_PLANNER_GENERATED
            )
        except Exception as e:
            ExceptionUtils.log_exception(e)
            response = AiJobResponseServices.generate_failed_response(
                request_dto, 
                type = WebhookEvent.COURSE_PLANNER_GENERATED,
                errorMessage = str(e)
            )
            
        WebhookServices.send_data_to_webhook(request_dto = response, webhook_url = webhook_url, label = 'response_course_planner_result_to_webhook ')
        
    def generate_course_planner_start(self, request_dto:RequestDataDto, type = WebhookEvent):
        if type == WebhookEvent.COURSE_PLANNER_GENERATED:
            content_with_thread = self.generate_course_planner_all(request_dto)
        elif type == WebhookEvent.COURSE_PLANNER_LESSON_CONTENT_GENERATED:
            content_with_thread = self.generate_course_planner_lesson_content(request_dto)
        else:
            raise ValueError("Invalid type")
                    
        return {
            "assistant_id": request_dto.assistant_data.get('assistantId', ''),
            "prompt": '',
            **content_with_thread,
        }
        
    def generate_prompt_for_course_planner_details(self, request_dto:RequestDataDto, json_base_response: dict, syllabus_structure:dict):
        if is_conversation_course(request_dto.course_data['usage']):
            return PromptUtilsCoursePlannerConversation.build_prompt_generate_course_planner_details(
                request_dto,
                json_base_response,
                self.target_language,
                self.instructional_language,
                self.level,
                syllabus_structure)
        elif is_pronunciation_course(request_dto.course_data['usage']):
            return PromptUtilsCoursePlannerPronounciation.build_prompt_generate_course_planner_details(
                request_dto,
                json_base_response,
                self.target_language,
                self.instructional_language,
                self.level,
                syllabus_structure)
        elif is_reading_course(request_dto.course_data['usage']):
            return PromptUtilsCoursePlannerReading.build_prompt_generate_course_planner_details(
                request_dto,
                json_base_response,
                self.target_language,
                self.instructional_language,
                self.level)
        elif is_skills_course(request_dto.course_data['usage']):
            return PromptUtilsCoursePlannerSkills.build_prompt_generate_course_planner_details(
                request_dto,
                json_base_response,
                self.target_language,
                self.instructional_language,
                self.level)
        else:
            raise ValueError("Invalid usage")

    def generate_prompt_for_single_lesson_details(
        self,
        request_dto: RequestDataDto,
        syllabus_structure,
        section: dict,
        lesson: dict,
        section_index: int,
        lesson_index: int,
        lesson_vocabulary: dict | None = None,
    ) -> str:
        """
        Build a prompt that asks the model to return ONLY the lesson's jsonData enrichment,
        not a full course planner structure.
        """
        if is_conversation_course(request_dto.course_data['usage']):
            return PromptUtilsCoursePlannerConversation.build_prompt_generate_single_lesson_details(
                request_dto,
                section,
                lesson,
                section_index,
                lesson_index,
                syllabus_structure,
                self.target_language,
                self.instructional_language,
                self.level,
                lesson_vocabulary=lesson_vocabulary,
            )
        elif is_pronunciation_course(request_dto.course_data['usage']):
            return PromptUtilsCoursePlannerPronounciation.build_prompt_generate_single_lesson_details(
                request_dto,
                section,
                lesson,
                section_index,
                lesson_index,
                syllabus_structure,
                self.target_language,
                self.instructional_language,
                self.level,
                lesson_vocabulary=lesson_vocabulary,
            )
        elif is_reading_course(request_dto.course_data['usage']):
            return PromptUtilsCoursePlannerReading.build_prompt_generate_single_lesson_details(
                request_dto,
                section,
                lesson,
                section_index,
                lesson_index,
                syllabus_structure,
                self.target_language,
                self.instructional_language,
                self.level,
                lesson_vocabulary=lesson_vocabulary,
            )
        elif is_skills_course(request_dto.course_data['usage']):
            return PromptUtilsCoursePlannerSkills.build_prompt_generate_single_lesson_details(
                request_dto,
                section,
                lesson,
                section_index,
                lesson_index,
                syllabus_structure,
                self.target_language,
                self.instructional_language,
                self.level,
                lesson_vocabulary=lesson_vocabulary,
            )
        else:
            raise ValueError("Invalid usage")
        
    def generate_prompt_for_course_planner(self, request_dto:RequestDataDto, structured_prompt: str):
        if is_conversation_course(request_dto.course_data['usage']):
            return PromptUtilsCoursePlannerConversation.build_prompt_generate_course_planner(
                request_dto,
                structured_prompt,
                self._lesson_count,
                self.target_language,
                self.instructional_language,
                self.level) 
        elif is_pronunciation_course(request_dto.course_data['usage']):
            return PromptUtilsCoursePlannerPronounciation.build_prompt_generate_course_planner(
                request_dto,
                structured_prompt,
                self.target_language,
                self.instructional_language,
                self.level)
        elif is_reading_course(request_dto.course_data['usage']):
            return PromptUtilsCoursePlannerReading.build_prompt_generate_course_planner(
                request_dto,
                structured_prompt,
                self._lesson_count,
                self.target_language,
                self.instructional_language,
                self.level)
        elif is_skills_course(request_dto.course_data['usage']):
            return PromptUtilsCoursePlannerSkills.build_prompt_generate_skill_course_planner(
                request_dto,
                structured_prompt,
                self._lesson_count,
                self.target_language,
                self.instructional_language,
                self.level)
        else:
            raise ValueError("Invalid usage")
            
            
    def _retry_course_generation(self, request_dto: RequestDataDto, attempt: int, final_exception: Exception = None):
        if attempt < 3:
            self.logger.warning('Retrying course generation')
            return self.generate_course_planner_all(request_dto, attempt + 1)
        else:
            if final_exception is not None:
                raise final_exception
            raise ValueError("Failed to generate course planner")

    def _generate_base_plan(self, request_dto: RequestDataDto, structured_prompt: str, attempt: int = 0) -> dict:
        try:
            if attempt > 0:
                self.logger.warning(f"Retrying base plan: {request_dto.ai_task_inputs.get('title')} attempt: {attempt}")
            
            self.logger.info(f"=== Generating base plan: {request_dto.ai_task_inputs.get('title')} attempt: {attempt}")
            _built_prompt = self.generate_prompt_for_course_planner(request_dto, structured_prompt)
            chatService = AiManagementServices()
            temperature = self._RETRY_TEMPERATURES[attempt] if attempt < len(self._RETRY_TEMPERATURES) else 0.6
            run_result = chatService.single_exchange_auto(_built_prompt, self.system_prompt, token_estimation_policy=TokenEstimationPolicy.GENEROUS, temperature=temperature)
            if run_result is None:
                raise ValueError("Failed to process document")
            DebugUtils.log_on_demand('run_result', run_result, toggle=False)
            DebugUtils.logger.info(f'>> Run_result received for base plan')
            
            cleaned_data = JsonUtils.replace_llm_response_keys(run_result, [{'pinyin_sample': 'word'}, {'character_equivalent': 'definition'}])
            DebugUtils.log_on_demand('1 cleaned_data len', len(cleaned_data), toggle=False)
            cleaned_data = JsonUtils.clean_return_ai_data(cleaned_data)
            DebugUtils.log_on_demand('2 cleaned_data len', len(cleaned_data), toggle=False)
            if not self._is_valid_base_plan(request_dto, cleaned_data):
                if attempt < 3:
                    return self._generate_base_plan(request_dto, structured_prompt, attempt + 1)
                else:
                    raise ValueError("Failed to generate base plan")
            return cleaned_data
        except Exception as e:
            ExceptionUtils.log_exception(e)
            if attempt < 3:
                return self._generate_base_plan(request_dto, structured_prompt, attempt + 1)
            else:
                raise e

    def _is_valid_base_plan(self, request_dto: RequestDataDto, base_plan: dict) -> bool:
        return self.validity_check_base(request_dto, base_plan)

    def _generate_single_lesson_detail(
        self,
        request_dto: RequestDataDto,
        syllabus_structure,
        section: dict,
        lesson: dict,
        section_index: int,
        lesson_index: int,
        lesson_vocabulary: dict | None = None,
        attempt: int = 0,
    ) -> dict:
        """
        Generate jsonData enrichment for a single lesson with per-lesson retries.
        Always preserves base lessonObjectives and setting.
        """
        try:
            temperature = self._RETRY_TEMPERATURES[attempt] if attempt < len(self._RETRY_TEMPERATURES) else 0.3
            DebugUtils.log_on_demand("=== _generate_single_lesson_detail", lesson.get('title','unknown title'), toggle=False)
            DebugUtils.log_on_demand('=== _generate_single_lesson_detail lesson', lesson, toggle=False)
            built_prompt = self.generate_prompt_for_single_lesson_details(
                request_dto=request_dto,
                syllabus_structure=syllabus_structure,
                section=section,
                lesson=lesson,
                section_index=section_index,
                lesson_index=lesson_index,
                lesson_vocabulary=lesson_vocabulary,
            )
            

            run_result = AiManagementServices().single_exchange_auto(
                built_prompt,
                self.system_prompt,
                token_estimation_policy=TokenEstimationPolicy.GENEROUS,
                temperature=temperature,
            )
            DebugUtils.log_on_demand('=== _generate_single_lesson_detail run_result', run_result, toggle=False)
            if run_result is None:
                raise ValueError("Failed to process lesson detail")

            cleaned = JsonUtils.replace_llm_response_keys(
                run_result,
                [{'pinyin_sample': 'definition'}, {'character_equivalent': 'word'}, {'character_meaning': 'example'}],
            )
            lesson_patch = JsonUtils.clean_return_ai_data(cleaned)
            DebugUtils.log_on_demand('=== _generate_single_lesson_detail lesson_patch', lesson_patch, toggle=False)
            if not isinstance(lesson_patch, dict):
                raise ValueError("Single-lesson detail response is not a JSON object")

            base_json_data = lesson.get("jsonData") or {}
            DebugUtils.log_on_demand('=== _generate_single_lesson_detail base_json_data', base_json_data, toggle=False)
            merged_json_data = dict(base_json_data)
            merged_json_data.update(lesson_patch)

            # Preserve required base keys regardless of model output.
            merged_json_data["lessonObjectives"] = base_json_data.get("lessonObjectives", merged_json_data.get("lessonObjectives"))
            merged_json_data["setting"] = base_json_data.get("setting", merged_json_data.get("setting"))
            merged_json_data["id"] = lesson.get("id","")
            merged_json_data["title"] = lesson.get("title","")

            

            is_skills = is_skills_course(request_dto.course_data['usage'])
            if not CoursePlannerValidator.is_valid_lesson_json_data(
                merged_json_data,
                section_index=section_index,
                lesson_index=lesson_index,
                is_skills=is_skills,
                is_base=False,
            ):
                if attempt < 2:
                    self.logger.warning(
                        f"Lesson jsonData invalid, retrying section={section_index} lesson={lesson_index} attempt={attempt + 1}"
                    )
                    return self._generate_single_lesson_detail(
                        request_dto=request_dto,
                        syllabus_structure=syllabus_structure,
                        section=section,
                        lesson=lesson,
                        section_index=section_index,
                        lesson_index=lesson_index,
                        lesson_vocabulary=lesson_vocabulary,
                        attempt=attempt + 1,
                    )
                raise ValueError("Lesson jsonData invalid after retries")

            return merged_json_data
        except Exception as e:
            ExceptionUtils.log_exception(e)
            if attempt < 2:
                return self._generate_single_lesson_detail(
                    request_dto=request_dto,
                    syllabus_structure=syllabus_structure,
                    section=section,
                    lesson=lesson,
                    section_index=section_index,
                    lesson_index=lesson_index,
                    lesson_vocabulary=lesson_vocabulary,
                    attempt=attempt + 1,
                )
            raise e

    def _generate_detailed_plan_parallel(
        self,
        request_dto: RequestDataDto,
        base_plan: dict,
        syllabus_structure,
    ) -> dict:
        """
        Generate detailed lesson jsonData by calling the AI once per lesson in parallel.
        Falls back to base_plan if any lesson fails or the merged plan is invalid.
        """
        detailed_plan = copy.deepcopy(base_plan)

        vocabulary_lists = request_dto.ai_task_inputs.get("vocabularyLists")
        lesson_tuples = []
        DebugUtils.log_on_demand('_generate_detailed_plan_parallel', request_dto.ai_task_inputs, toggle=False)
        DebugUtils.log_on_demand('vocabulary_lists', vocabulary_lists, toggle=False)
        for s_idx, section in enumerate(base_plan.get("sections", []) or []):
            for l_idx, lesson in enumerate(section.get("lessons", []) or []):
                lesson_vocabulary = self.get_vocabulary_for_lesson_index(vocabulary_lists, lesson) if vocabulary_lists is not None else None
                lesson_tuples.append((s_idx, l_idx, section, lesson, lesson_vocabulary))

        if len(lesson_tuples) == 0:
            return detailed_plan

        max_workers = self._PARALLEL_LESSON_DETAILS_MAX_WORKERS
        try:
            max_workers = int(os.getenv("COURSE_PLANNER_PARALLEL_DETAILS_MAX_WORKERS", str(max_workers)))
        except Exception:
            max_workers = self._PARALLEL_LESSON_DETAILS_MAX_WORKERS
        results = {}
        failures = []

        self.logger.info(f"=== Generating detailed plan (parallel per-lesson): lessons={len(lesson_tuples)} workers={max_workers}")

        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = {
                executor.submit(
                    self._generate_single_lesson_detail,
                    request_dto,
                    syllabus_structure,
                    section,
                    lesson,
                    s_idx,
                    l_idx,
                    lesson_vocabulary,
                ): (s_idx, l_idx)
                for (s_idx, l_idx, section, lesson, lesson_vocabulary) in lesson_tuples
            }

            for fut in as_completed(futures):
                s_idx, l_idx = futures[fut]
                try:
                    results[(s_idx, l_idx)] = fut.result()
                except Exception as e:
                    failures.append(((s_idx, l_idx), e))

        if len(failures) > 0:
            self.logger.error(
                f"Parallel detailed generation failed; falling back to base_plan. failures={[(idx, str(err)) for idx, err in failures]}"
            )
            return base_plan

        for (s_idx, l_idx), json_data in results.items():
            detailed_plan["sections"][s_idx]["lessons"][l_idx]["jsonData"] = json_data

        if not self._is_valid_detailed_plan(request_dto, detailed_plan):
            self.logger.error("Merged detailed plan invalid; falling back to base_plan")
            return base_plan

        return detailed_plan

    def _is_valid_detailed_plan(self, request_dto: RequestDataDto, detailed_plan: dict) -> bool:
        return self.validity_check(request_dto, detailed_plan)

    def generate_course_planner_all(self, request_dto:RequestDataDto, attempt: int = 0):
        try:
            
            # TODO: find thread_id based on course_id and user_id => if dont exist, create one

            DebugUtils.log_on_demand('Summary structure', request_dto.ai_task_inputs.get('structuredSummary'), toggle=False)
            number_of_lessons = request_dto.ai_task_inputs.get('lessonCount', 0)
            
            structured_prompt = ""
            if request_dto.ai_task_inputs.get('structuredSummary') is not None:
                syllabus_structure = json.loads(request_dto.ai_task_inputs.get('structuredSummary'))
                structured_prompt = f"""
                    - The syllabus structure will be largely based on the structure below.
                    - There will be {len(syllabus_structure['sections'])} sections in the syllabus.
                    - Keep the same number of lessons in each section.
                    - Keep the lesson titles. NEVER change the lesson title.
                    - List of lessons:
                """
                for section in syllabus_structure['sections']:
                    content = section.get('content_summary') or section.get('content', '')
                    structured_prompt += f"- Lesson {section['title']} has content: {content}\n"
            elif number_of_lessons is not None and number_of_lessons > 0:
                syllabus_structure = f"Structure the course into {number_of_lessons} lessons"
            else:
                syllabus_structure = "Structure the course into between 6 and 12 lessons at your discretion"
            
            DebugUtils.log_on_demand(structured_prompt, structured_prompt, toggle=False)
            base_plan = self._generate_base_plan(request_dto, structured_prompt)
            detailed_plan = self._generate_detailed_plan_parallel(request_dto, base_plan, syllabus_structure)
            DebugUtils.log_on_demand('detailed_plan', detailed_plan, toggle=False)

            return {
                "thread_id": "",
                "course_planner": detailed_plan
            }
        except Exception as e:
            ExceptionUtils.log_exception(e)
            return self._retry_course_generation(request_dto, attempt, final_exception=e)
    
    def validity_check(self, request_dto: RequestDataDto, cleaned_data):
        if is_language_course(request_dto.course_data['usage']):
            return self.is_course_planner_valid(cleaned_data)
        elif is_skills_course(request_dto.course_data['usage']):
            return self.is_skills_course_planner_valid(cleaned_data)
        else:
            raise ValueError("Invalid usage")
        
    def validity_check_base(self, request_dto: RequestDataDto, cleaned_data):
        if is_language_course(request_dto.course_data['usage']):
            return self.is_course_planner_base_valid(cleaned_data)
        elif is_skills_course(request_dto.course_data['usage']):
            return self.is_skills_course_planner_base_valid(cleaned_data)
        else:
            raise ValueError("Invalid usage")
        
    def is_skills_course_planner_base_valid(self, course_planner: dict) -> bool:
        """
        Validates the skills course planner structure using the CoursePlannerValidator.
        This validator follows the same pattern as ClassroomTestActivityValidator
        and provides detailed logging for validation failures.
        Skills courses have simplified lesson data (no setting or grammarFocus).
        """
        errors = CoursePlannerValidator.is_valid_skills_course_planner(course_planner, is_base=True)
        if len(errors) > 0:
            self.logger.error(f"Skills course planner base is invalid: {errors}")
        return len(errors) == 0
    
    def is_skills_course_planner_valid(self, course_planner: dict) -> bool:
        """
        Validates the skills course planner structure using the CoursePlannerValidator.
        This validator follows the same pattern as ClassroomTestActivityValidator
        and provides detailed logging for validation failures.
        Skills courses have simplified lesson data (no setting or grammarFocus).
        """
        errors = CoursePlannerValidator.is_valid_skills_course_planner(course_planner)
        if len(errors) > 0:
            self.logger.error(f"Skills course planner is invalid: {errors}")
        return len(errors) == 0
            
    def is_course_planner_valid(self, course_planner: dict) -> bool:
        """
        Validates the course planner structure using the CoursePlannerValidator.
        This validator follows the same pattern as ClassroomTestActivityValidator
        and provides detailed logging for validation failures.
        """
        errors = CoursePlannerValidator.is_valid_course_planner(course_planner)
        if len(errors) > 0:
            self.logger.error(f"Course planner is invalid: {errors}")
            DebugUtils.log_on_demand('is_course_planner_valid errors', course_planner, toggle=True)
        return len(errors) == 0
    
    def is_course_planner_base_valid(self, course_planner: dict) -> bool:
        """
        Validates the course planner base structure using the CoursePlannerValidator.
        This validator follows the same pattern as ClassroomTestActivityValidator
        and provides detailed logging for validation failures.
        """
        errors = CoursePlannerValidator.is_course_planner_base_valid(course_planner)
        if len(errors) > 0:
            self.logger.error(f"Course planner base is invalid: {errors}")
        return len(errors) == 0
    
    def is_course_planner_lesson_content_valid(self, course_planner_lesson_content: dict) -> bool:
        """
        Validates the course planner lesson content structure using the CoursePlannerValidator.
        This validator follows the same pattern as ClassroomTestActivityValidator
        and provides detailed logging for validation failures.
        """
        errors = CoursePlannerValidator.is_valid_course_planner_lesson_content(course_planner_lesson_content)
        if len(errors) > 0:
            self.logger.error(f"Course planner lesson content is invalid: {errors}")
        return len(errors) == 0
    
    def response_course_planner_lesson_content_result_to_webhook(self, request_dto:RequestDataDto):
        BE_host = os.getenv('URL_BE_NESTJS')
        webhook_url = f'{BE_host}/course-planner/ai/webhook'
        try:
            uuid = self.uuid_queue.get()
            while uuid == None:
                return
            
            data = self.generate_course_planner_start(request_dto, WebhookEvent.COURSE_PLANNER_LESSON_CONTENT_GENERATED)
            
            request_dto.assistant_data["assistantUuid"] = uuid
            request_dto.assistant_data["assistantId"] = self._assistant.assistant.id
            request_dto.assistant_data["threadId"] = data['thread_id']
            
                
            response = AiJobResponseServices.generate_completed_response(
                request_dto,
                data = data,
                type = WebhookEvent.COURSE_PLANNER_LESSON_CONTENT_GENERATED
            )
        except Exception as e:
            ExceptionUtils.log_exception(e)
            response = AiJobResponseServices.generate_failed_response(
                request_dto, 
                type = WebhookEvent.COURSE_PLANNER_LESSON_CONTENT_GENERATED,
                errorMessage = str(e)
            )
            
        WebhookServices.send_data_to_webhook(request_dto = response, webhook_url = webhook_url, label = 'response_course_planner_lesson_content_result_to_webhook ')
    
    def generate_prompt_for_course_planner_lesson_content(self, request_dto:RequestDataDto, dialog_example_result):
        if is_conversation_course(request_dto.course_data['usage']):
            return PromptUtilsCoursePlannerConversation.build_prompt_generate_course_planner_lesson_content(
                self.target_language, 
                self.instructional_language, 
                self.level,
                request_dto,
                dialog_example_result
            ) 
        elif is_pronunciation_course(request_dto.course_data['usage']):
            return PromptUtilsCoursePlannerPronounciation.build_prompt_generate_course_planner_lesson_content(
                self.target_language,
                self.instructional_language,
                self.level,
                request_dto,
                dialog_example_result
            )
        elif is_reading_course(request_dto.course_data['usage']):
            return PromptUtilsCoursePlannerReading.build_prompt_generate_course_planner_lesson_content(
                self.target_language,
                self.instructional_language, 
                self.level,
                request_dto,
                dialog_example_result
            )
        elif is_skills_course(request_dto.course_data['usage']):
            return PromptUtilsCoursePlannerSkills.build_prompt_generate_skill_course_planner_lesson_content(
                self.target_language,
                self.level,
                request_dto,
                dialog_example_result)
        else:
            raise ValueError("Invalid usage")
        
    def retry_generate_course_planner_lesson_content(self, request_dto: RequestDataDto, cleaned_dialog_example_result: dict, attempts: int = 0):
        """Retry course planner lesson content generation on failure"""
        if attempts < 4:
            attempts = attempts + 1
            
            lessonId = request_dto.ai_task_inputs.get('lessonId', 'unknown')
            DebugUtils.logger.warning(f"generate_course_planner_lesson_content retry attempt {attempts} lessonId {lessonId} {request_dto.ai_task_inputs.get('lesson', {}).get('title', 'unknown')}")
            return self.call_ai_for_lesson_content(request_dto, cleaned_dialog_example_result, attempts=attempts)
        else:
            lesson_title = request_dto.ai_task_inputs.get('lesson', {}).get('title', 'unknown')

            self.logger.error(f"FAILED to generate course planner lesson content after {attempts} attempts: lesson title: {lesson_title}")
            return None
    
    def call_ai_for_lesson_content(self, request_dto: RequestDataDto, cleaned_dialog_example_result: dict, attempts: int = 0):
        """Call AI service to generate course planner lesson content with retry support"""
        try:
            lesson_title = request_dto.ai_task_inputs.get('lesson', {}).get('title', 'unknown')
            self.logger.info(f"=== Generating course planner lesson content: {request_dto.ai_task_inputs.get('lesson', {}).get('title', 'unknown')} attempt: {attempts}")
            if attempts > 0:
                self.logger.warning(f"!!!!!! Retrying course planner lesson content: {request_dto.ai_task_inputs.get('title')} attempt: {attempts}")
            _built_prompt = self.generate_prompt_for_course_planner_lesson_content(request_dto, cleaned_dialog_example_result)
            
            DebugUtils.log_on_demand('_built_prompt', _built_prompt, toggle=False)
            
            ai_management_services = AiManagementServices()
            temperature = self._RETRY_TEMPERATURES[attempts] if attempts < len(self._RETRY_TEMPERATURES) else 0.6
            run_result = ai_management_services.single_exchange_auto(_built_prompt, self.system_prompt, token_estimation_policy=TokenEstimationPolicy.MAX, temperature=temperature)
            
            if run_result is None or len(run_result) == 0:
                
                self.logger.error(f"generate_course_planner_lesson_content empty run_result: lessonId {lesson_title}")
                return self.retry_generate_course_planner_lesson_content(request_dto, cleaned_dialog_example_result, attempts + 1)

            text = run_result.get("message") if isinstance(run_result, dict) else run_result
            cleaned_data = JsonUtils.clean_return_ai_data(text)
            DebugUtils.log_on_demand('cleaned_data', cleaned_data, toggle=False)

            cleaned_data['originalDialogs'] = (cleaned_dialog_example_result or {}).get('originalDialogs', '')
            cleaned_data['keyVocabulary'] = request_dto.ai_task_inputs.get('keyVocabulary' ) or cleaned_data.get('keyVocabulary', [])
            is_valid = self.is_course_planner_lesson_content_valid(cleaned_data)

            
            if is_valid:
                DebugUtils.log_on_demand('generate_course_planner_lesson_content', 'confirmed valid', toggle=False)
                cleaned_data['coursePlannerId'] = request_dto.ai_task_inputs.get('coursePlannerId', '')
                cleaned_data['coursePlannerLessonId'] = request_dto.ai_task_inputs.get('coursePlannerLessonId', '')
                self.logger.info(f"SUCCESS: Lesson Content Complete. Lesson title: {lesson_title} attempts: {attempts}")
                DebugUtils.log_on_demand('generate_course_planner_lesson_content', cleaned_data, toggle=False)

                return {
                    "thread_id": request_dto.assistant_data.get('threadId', ''),
                    "course_planner_lesson_content": cleaned_data
                }
            else:
                self.logger.error(f"INVALID DATA: lesson title: {lesson_title} attempts: {attempts}")
                return self.retry_generate_course_planner_lesson_content(request_dto, cleaned_dialog_example_result, attempts + 1)
                
        except Exception as err:
            ExceptionUtils.log_exception(err)
            lesson_title = request_dto.ai_task_inputs.get('lesson', {}).get('title', 'unknown')
            self.logger.info(f"FATAL ERROR: lesson title: {lesson_title} attempts: {attempts} {err}")

            return self.retry_generate_course_planner_lesson_content(request_dto, cleaned_dialog_example_result, attempts + 1)
    
    def generate_course_planner_lesson_content(self, request_dto:RequestDataDto):
        """Generate course planner lesson content with dialog examples and retry support"""
        try:
            
            # Generate dialog example first
            course_planner_dialog_service = CoursePlannerDialogServices()
            cleaned_dialog_example_result = course_planner_dialog_service.generate_course_planner_dialogs(
                request_dto,
                self.system_prompt,
                max_attempts=3
            )
            
            # Call AI with retry support
            return self.call_ai_for_lesson_content(request_dto, cleaned_dialog_example_result, attempts=0)
            
        except Exception as e:
            ExceptionUtils.log_exception(e)
            return None
       
    def response_embedding_result_with_retry(self, request_dto: RequestDataDto, max_attempts: int = 3):
        """
        Wrapper around response_embedding_result that retries up to max_attempts times
        if chunks_data is empty.
        
        Args:
            request_dto: The request data transfer object
            max_attempts: Maximum number of attempts (default: 3)
            
        Returns:
            Dictionary with 'summary' and 'chunks' keys
        """
        for attempt in range(max_attempts):
            result = self.response_embedding_result(request_dto)
            
            # Check if we got valid chunks_data
            if result.get('chunks') and len(result.get('chunks', [])) > 0:
                if attempt > 0:
                    DebugUtils.logger.info(f'response_embedding_result succeeded on attempt {attempt + 1}/{max_attempts}')
                return result
            
            # Log warning if not the last attempt
            if attempt < max_attempts - 1:
                DebugUtils.logger.warning(f'response_embedding_result returned empty chunks_data, retrying (attempt {attempt + 1}/{max_attempts})')
        
        # All retries failed
        DebugUtils.logger.error(f'response_embedding_result failed after {max_attempts} attempts')
        return {"summary": "", "chunks": []}
       
    def response_embedding_result(self, request_dto:RequestDataDto):
        try:
            chunks: List[str] = request_dto.ai_task_inputs.get('chunks', []) or []
            include_summary: bool = bool(request_dto.ai_task_inputs.get('include_summary', True))

            if not isinstance(chunks, list) or len(chunks) == 0:
                raise ValueError("ai_task_inputs.chunks must be a non-empty array of strings")

            #### DO NOT CHANGE PROVIDER!!!!!!! It will corrupt the search
            chat_service = OpenAIChatService()
            # Batch embed all chunks in a single call for efficiency
            embeddings = chat_service.embed_texts(
                texts=chunks,
                model="text-embedding-3-small",
            )

            chunks_data = []
            for i, chunk in enumerate(chunks):
                chunks_data.append({
                    "chunk_index": i,
                    "text": chunk,
                    "embedding": embeddings[i]
                })

            summary_payload = {"text": "", "embedding": []}

            if include_summary:
                # Determine target sentence count dynamically (based on number of chunks)
                n_chunks = len(chunks)
                if n_chunks < 250:
                    target_sentences = max(3, int(round(n_chunks * 0.10)))
                elif n_chunks < 500:
                    target_sentences = max(3, int(round(n_chunks * 0.05)))
                else:
                    target_sentences = max(3, int(round(n_chunks * 0.02)))

                # Prefer embedding-aware summary selection; gracefully fallback if unavailable
                if _NUMPY_AVAILABLE:
                    if _SKLEARN_AVAILABLE:
                        DebugUtils.logger.info('generate_summary_from_embeddings with sklearn')
                        summary_text = self.generate_summary_from_embeddings(chunks_data, target_sentences=target_sentences)
                    else:
                        DebugUtils.logger.info('generate_summary_from_embeddings without sklearn')
                        summary_text = self._generate_summary_without_sklearn(chunks_data, target_sentences=target_sentences)
                else:
                    # Fallback to existing summarization strategy when NumPy is not available
                    summary_text = self._generate_document_summary(chunks)

                if summary_text:
                    DebugUtils.log_on_demand('got this: generate_summary_from_embeddings with summary_text', summary_text, toggle=False)
                    DebugUtils.logger.info(f'>> Summary text received')
                    summary_embedding = chat_service.embed_text(
                        text=summary_text,
                        model="text-embedding-3-small",
                    )
                    summary_payload = {
                        "text": summary_text,
                        "embedding": summary_embedding
                    } 
                else:
                    DebugUtils.logger.warning('generate_summary_from_embeddings no summary_text ')
                    return {
                            "summary": "",
                            "chunks": []
                        }

            return {
                "summary": summary_payload,
                "chunks": chunks_data
            }
        except Exception as e:
            ExceptionUtils.log_error_message(f"Error in response_embedding_result: {str(e)}")
            ExceptionUtils.log_exception(e)
            return {
                "summary": "",
                "chunks": []
            }

    def _generate_document_summary(self, chunks: List[str]) -> str:
        try:
            # Decide strategy based on total size
            total_chars = sum(len(c) for c in chunks)
            many_chunks = len(chunks) > 10

            # Determine target sentence count dynamically
            n_chunks = len(chunks)
            if n_chunks < 250:
                target_sentences = max(3, int(round(n_chunks * 0.10)))
            elif n_chunks < 500:
                target_sentences = max(3, int(round(n_chunks * 0.05)))
            else:
                target_sentences = max(3, int(round(n_chunks * 0.02)))

            if total_chars < 20000 and not many_chunks:
                # Single-pass summarization
                return self._summarize_single_pass("\n\n".join(chunks), target_sentences)
            else:
                # Map-reduce summarization for long inputs
                return self._summarize_map_reduce(chunks, target_sentences)
        except Exception as e:
            ExceptionUtils.log_exception(e)
            # Fallback: safest minimal summary
            return ""

    def _summarize_single_pass(self, document_text: str, target_sentences: int) -> str:
        sys_prompt = (
            "You are a careful, extractive summarizer for technical and educational documents. "
            "Write a faithful, concise summary that preserves key entities, facts, and numbers. "
            "Do not introduce new information."
        )
        user_prompt = (
            f"Summarize the following document in exactly {target_sentences} sentences, "
            "self-contained and factual. If you cannot cover everything, prioritize core points.\n\n"
            f"{document_text}"
        )
        chat_service = OpenAIChatService()
        summary = chat_service.single_exchange(user_prompt, sys_prompt, best=True)
        return summary

    def _summarize_map_reduce(self, chunks: List[str], target_sentences: int) -> str:
        chat_service = OpenAIChatService()
        sys_prompt_map = (
            "You are a careful, extractive summarizer. Keep summaries short (1-2 sentences), "
            "faithful, and avoid adding facts."
        )
        notes: List[str] = []
        # Dynamically adjust per-chunk note length based on number of chunks
        note_sentences = 2 if len(chunks) <= 8 else 1
        for chunk in chunks:
            note_prompt = (
                f"Summarize this section in {note_sentences} sentence"
                f"{'s' if note_sentences != 1 else ''}, preserving key facts and terminology.\n\n"
                f"{chunk}"
            )
            note = chat_service.single_exchange(note_prompt, sys_prompt_map, best=True)
            if note:
                notes.append(note.strip())

        sys_prompt_reduce = (
            f"You are a careful, extractive summarizer. Combine the notes into a single summary of exactly "
            f"{target_sentences} sentences that is faithful to the notes and avoids adding information."
        )
        reduce_prompt = (
            f"Combine the following notes into a concise, self-contained summary of exactly {target_sentences} sentences. "
            "Be faithful to the notes and avoid adding information.\n\nNotes:\n- "
            + "\n- ".join(notes)
        )
        combined = chat_service.single_exchange(reduce_prompt, sys_prompt_reduce, best=True)
        return combined


    # =========================
    # Embedding-aware summarization (cluster/diversity selection)
    # =========================

    def _prepare_embeddings_array(self, raw_embeddings: Any) -> Any:
        """Sanitize and normalize embedding matrix to avoid numeric issues.
        - Replace NaN/Inf with 0
        - Cast to float32
        - L2-normalize rows; keep zero rows as zero
        """
        try:
            embeddings = raw_embeddings.astype(np.float32, copy=False)
            # Replace non-finite values
            embeddings = np.where(np.isfinite(embeddings), embeddings, 0.0).astype(np.float32, copy=False)
            # L2 normalize rows
            norms = np.linalg.norm(embeddings, axis=1, keepdims=True)
            # Avoid divide-by-zero
            nonzero_mask = norms > 0
            embeddings[nonzero_mask[:, 0]] = embeddings[nonzero_mask[:, 0]] / norms[nonzero_mask]
            return embeddings
        except Exception:
            # Best-effort fallback: return original
            return raw_embeddings

    def _is_content_homogeneous(self, embeddings: Any, threshold: float = 0.95) -> bool:
        """
        Detect if embeddings are too similar (e.g., A1/A2 text) for effective clustering.
        
        Returns True if content is homogeneous and should use simple sequential fallback.
        
        Args:
            embeddings: Normalized embedding matrix (n_samples x n_features)
            threshold: Similarity threshold (default 0.95 for highly similar content)
            
        Returns:
            bool: True if content is homogeneous (high similarity or low variance)
        """
        if len(embeddings) < 2:
            return True
        
        try:
            # Calculate all pairwise similarities
            similarities = cosine_similarity(embeddings)
            
            # Get mean similarity (excluding diagonal)
            n = len(embeddings)
            off_diagonal_sum = similarities.sum() - n  # Subtract diagonal (self-similarity = 1)
            avg_similarity = off_diagonal_sum / (n * (n - 1))
            
            # Calculate embedding variance
            variance = np.var(embeddings)
            
            # Content is homogeneous if:
            # - Average similarity is very high (> threshold)
            # - OR variance is very low (< 0.001)
            is_homogeneous = avg_similarity > threshold or variance < 0.001
            
            if is_homogeneous:
                DebugUtils.logger.info(
                    f"Content detected as homogeneous: avg_similarity={avg_similarity:.4f}, variance={variance:.6f}"
                )
            
            return is_homogeneous
            
        except Exception as e:
            # If check fails, assume not homogeneous (will try diversity selection)
            DebugUtils.logger.warning(f"Homogeneity check failed: {e}, assuming non-homogeneous")
            return False

    def generate_summary_from_embeddings(self, chunks_data: List[Dict[str, Any]], target_sentences: int = 5) -> str:
        try:
            DebugUtils.log_on_demand('generate_summary_from_embeddings', len(chunks_data), toggle=False)
            if not chunks_data or len(chunks_data) == 0:
                DebugUtils.logger.warning('no chunks_data no chunks_data')
                return ""

            if len(chunks_data) == 1:
                DebugUtils.log_on_demand('len(chunks_data) == 1', len(chunks_data), toggle=False)

                return self._summarize_single_chunk(chunks_data[0]['text'], target_sentences)

            if not _NUMPY_AVAILABLE:
                # As a minimal fallback, summarize the concatenated text in one pass
                DebugUtils.log_on_demand('not _NUMPY_AVAILABLE', len(chunks_data), toggle=False)
                return self._summarize_single_pass("\n\n".join([c['text'] for c in chunks_data]), target_sentences)

            # If sklearn not available, fallback
            if not _SKLEARN_AVAILABLE:
                DebugUtils.log_on_demand('not _SKLEARN_AVAILABLE', len(chunks_data), toggle=False)
                return self._generate_summary_without_sklearn(chunks_data, target_sentences)

            # For small documents, use simpler diversity-based selection
            if len(chunks_data) <= 8:
                DebugUtils.log_on_demand('len(chunks_data) <= 8', len(chunks_data), chunks_data, toggle=False)
                
                # Prepare embeddings and check if content is homogeneous
                embeddings = np.array([chunk['embedding'] for chunk in chunks_data])
                embeddings = self._prepare_embeddings_array(embeddings)
                
                # Check if content is too homogeneous for diversity selection
                if self._is_content_homogeneous(embeddings, threshold=0.95):
                    DebugUtils.logger.info("Content is homogeneous, using sequential summary")
                    return self._simple_sequential_summary(chunks_data, target_sentences)
                
                # Try diversity selection with fallback for edge cases
                try:
                    return self._generate_summary_with_diversity_selection(chunks_data, target_sentences)
                except (RuntimeWarning, ValueError, FloatingPointError) as e:
                    DebugUtils.logger.warning(f"Diversity selection failed: {e}, using sequential fallback")
                    return self._simple_sequential_summary(chunks_data, target_sentences)

            # For larger documents, use clustering to identify topics
            DebugUtils.log_on_demand('len(chunks_data) > 8', len(chunks_data), toggle=False)
            return self._generate_summary_with_clustering(chunks_data, target_sentences)

        except Exception as e:
            DebugUtils.logger.error(f"All summarization methods failed in generate_summary_from_embeddings: {e}")
            ExceptionUtils.log_exception(e)
            
            # Last resort: return concatenated input text
            try:
                DebugUtils.logger.warning("Using last resort: returning concatenated input text")
                concatenated = "\n\n".join([chunk.get('text', '') for chunk in chunks_data])
                if concatenated:
                    return concatenated
                else:
                    DebugUtils.logger.error("Even concatenation failed - no text in chunks")
                    return ""
            except Exception as concat_error:
                DebugUtils.logger.error(f"Last resort concatenation also failed: {concat_error}")
                ExceptionUtils.log_exception(concat_error)
                return ""

    def _generate_summary_with_diversity_selection(self, chunks_data: List[Dict[str, Any]], target_sentences: int) -> str:
        embeddings = self._prepare_embeddings_array(np.array([chunk['embedding'] for chunk in chunks_data]))
        texts = [chunk['text'] for chunk in chunks_data]

        centroid = np.mean(embeddings, axis=0)
        similarities_to_centroid = cosine_similarity([centroid], embeddings)[0]

        selected_indices = [int(np.argmax(similarities_to_centroid))]
        remaining_indices = list(range(len(chunks_data)))
        remaining_indices.remove(selected_indices[0])

        num_to_select = min(len(chunks_data), max(3, len(chunks_data) // 2))

        for _ in range(num_to_select - 1):
            if not remaining_indices:
                break

            best_score = -1.0
            best_idx = None

            for idx in remaining_indices:
                relevance = float(similarities_to_centroid[idx])
                selected_embeddings = embeddings[selected_indices]
                diversity = 1.0 - float(np.max(cosine_similarity([embeddings[idx]], selected_embeddings)[0]))
                mmr_score = 0.6 * relevance + 0.4 * diversity
                if mmr_score > best_score:
                    best_score = mmr_score
                    best_idx = idx

            if best_idx is not None:
                selected_indices.append(best_idx)
                remaining_indices.remove(best_idx)

        selected_indices.sort()
        representative_text = "\n\n".join([texts[idx] for idx in selected_indices])
        return self._summarize_representative_chunks(representative_text, target_sentences, len(selected_indices))

    def _simple_sequential_summary(self, chunks_data: List[Dict[str, Any]], target_sentences: int) -> str:
        """
        Simple sequential selection for homogeneous text (e.g., A1/A2 language learning content).
        No clustering or complex similarity calculations - just evenly distributed chunks.
        
        This method preserves document flow which is important for pedagogical materials.
        
        Args:
            chunks_data: List of chunks with 'text' and 'chunk_index' keys
            target_sentences: Target number of sentences for the summary
            
        Returns:
            str: Summary text
        """
        try:
            # Sort by chunk index to maintain document flow
            sorted_chunks = sorted(chunks_data, key=lambda x: x.get('chunk_index', 0))
            
            DebugUtils.logger.info(f"_simple_sequential_summary: Processing {len(sorted_chunks)} chunks")
            
            # For very few chunks, use all
            if len(sorted_chunks) <= 3:
                combined_text = "\n\n".join([chunk['text'] for chunk in sorted_chunks])
                DebugUtils.logger.info(f"Using _summarize_single_pass for {len(sorted_chunks)} chunks")
                summary = self._summarize_single_pass(combined_text, target_sentences)
                DebugUtils.logger.info(f"_summarize_single_pass returned summary of length: {len(summary) if summary else 0}")
                return summary
            
            # Otherwise, select evenly distributed chunks
            # For 4 chunks: take all
            # For 10 chunks: take every 2nd or 3rd to get ~4-5 chunks
            num_to_select = min(len(sorted_chunks), max(3, len(sorted_chunks) // 2))
            step = max(1, len(sorted_chunks) // num_to_select)
            
            selected_chunks = sorted_chunks[::step][:num_to_select]
            combined_text = "\n\n".join([chunk['text'] for chunk in selected_chunks])
            
            DebugUtils.logger.info(f"Using _summarize_representative_chunks for {len(selected_chunks)} selected chunks")
            summary = self._summarize_representative_chunks(combined_text, target_sentences, len(selected_chunks))
            DebugUtils.logger.info(f"_summarize_representative_chunks returned summary of length: {len(summary) if summary else 0}")
            return summary
            
        except Exception as e:
            DebugUtils.logger.error(f"Error in _simple_sequential_summary: {e}")
            ExceptionUtils.log_exception(e)
            # Fallback 1: Try single pass summarization
            try:
                DebugUtils.logger.warning("Fallback: trying _summarize_single_pass with all chunks")
                combined_text = "\n\n".join([chunk['text'] for chunk in chunks_data])
                summary = self._summarize_single_pass(combined_text, target_sentences)
                if summary:
                    return summary
                # If summary is empty, fall through to last resort
                DebugUtils.logger.warning("_summarize_single_pass returned empty, using last resort")
            except Exception as fallback_e:
                DebugUtils.logger.error(f"_summarize_single_pass fallback failed: {fallback_e}")
                ExceptionUtils.log_exception(fallback_e)
            
            # Last resort: return concatenated input text
            try:
                DebugUtils.logger.warning("Last resort in _simple_sequential_summary: returning concatenated input text")
                concatenated = "\n\n".join([chunk.get('text', '') for chunk in chunks_data])
                return concatenated if concatenated else ""
            except Exception as concat_error:
                DebugUtils.logger.error(f"Even concatenation failed: {concat_error}")
                ExceptionUtils.log_exception(concat_error)
                return ""

    def _generate_summary_with_clustering(self, chunks_data: List[Dict[str, Any]], target_sentences: int) -> str:
        embeddings = self._prepare_embeddings_array(np.array([chunk['embedding'] for chunk in chunks_data]))
        texts = [chunk['text'] for chunk in chunks_data]
        num_chunks = len(chunks_data)

        optimal_clusters = max(2, min(12, int(np.sqrt(num_chunks / 2))))

        kmeans = KMeans(n_clusters=optimal_clusters, random_state=42, n_init=10)
        cluster_labels = kmeans.fit_predict(embeddings)

        selected_chunks = []

        for cluster_id in range(optimal_clusters):
            cluster_indices = np.where(cluster_labels == cluster_id)[0]
            if len(cluster_indices) == 0:
                continue

            cluster_embeddings = embeddings[cluster_indices]
            cluster_centroid = np.mean(cluster_embeddings, axis=0)
            similarities = cosine_similarity([cluster_centroid], cluster_embeddings)[0]
            best_chunk_idx = int(cluster_indices[np.argmax(similarities)])
            selected_chunks.append((best_chunk_idx, texts[best_chunk_idx]))

            cluster_size = len(cluster_indices)
            if cluster_size > max(3, num_chunks // optimal_clusters):
                remaining_indices = cluster_indices[cluster_indices != best_chunk_idx]
                if len(remaining_indices) > 0:
                    remaining_embeddings = embeddings[remaining_indices]
                    remaining_similarities = cosine_similarity([cluster_centroid], remaining_embeddings)[0]
                    second_best_idx = int(remaining_indices[np.argmax(remaining_similarities)])
                    selected_chunks.append((second_best_idx, texts[second_best_idx]))

        selected_chunks.sort(key=lambda x: x[0])
        representative_text = "\n\n".join([chunk[1] for chunk in selected_chunks])
        return self._summarize_representative_chunks(
            representative_text,
            target_sentences,
            len(selected_chunks),
            is_multi_topic=True
        )

    def _summarize_representative_chunks(self, text: str, target_sentences: int, num_chunks_used: int, is_multi_topic: bool = False) -> str:
        topic_instruction = ""
        if is_multi_topic:
            topic_instruction = (
                "This document covers multiple topics. Ensure your summary represents "
                "all major topics proportionally. "
            )

        sys_prompt = (
            "You are a careful, extractive summarizer for technical and educational documents. "
            "Write a faithful, concise summary that preserves key entities, facts, and numbers. "
            "Do not introduce new information. " + topic_instruction
        )

        user_prompt = (
            f"The following text contains {num_chunks_used} representative sections from a larger document. "
            f"Create a comprehensive summary in exactly {target_sentences} sentences that captures "
            f"the main points and important details from all sections. Be factual and preserve specific information.\n\n"
            f"{text}"
        )

        chat_service = OpenAIChatService()
        summary = chat_service.single_exchange(user_prompt, sys_prompt, best=True)
        return summary

    def _summarize_single_chunk(self, text: str, target_sentences: int) -> str:
        if len(text.split('.')) <= target_sentences:
            return text.strip()

        sys_prompt = (
            "You are a careful, extractive summarizer. Write a faithful, concise summary "
            "that preserves key facts and does not add new information."
        )
        user_prompt = f"Summarize this text in exactly {target_sentences} sentences:\n\n{text}"
        chat_service = OpenAIChatService()
        summary = chat_service.single_exchange(user_prompt, sys_prompt, best=True)
        return summary

    def _generate_summary_without_sklearn(self, chunks_data: List[Dict[str, Any]], target_sentences: int) -> str:
        embeddings = self._prepare_embeddings_array(np.array([chunk['embedding'] for chunk in chunks_data]))
        texts = [chunk['text'] for chunk in chunks_data]

        def cosine_distance(a, b):
            return 1 - float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))

        selected_indices = [0]
        remaining_indices = list(range(1, len(chunks_data)))
        num_to_select = min(len(chunks_data), max(3, len(chunks_data) // 3))

        for _ in range(num_to_select - 1):
            if not remaining_indices:
                break
            best_distance = -1.0
            best_idx = None
            for idx in remaining_indices:
                min_distance = min(
                    cosine_distance(embeddings[idx], embeddings[selected_idx])
                    for selected_idx in selected_indices
                )
                if min_distance > best_distance:
                    best_distance = min_distance
                    best_idx = idx
            if best_idx is not None:
                selected_indices.append(best_idx)
                remaining_indices.remove(best_idx)

        selected_indices.sort()
        representative_text = "\n\n".join([texts[idx] for idx in selected_indices])
        return self._summarize_representative_chunks(representative_text, target_sentences, len(selected_indices))

    def generate_course_planner_dialogs_result(self, request_dto: RequestDataDto):
        try:
            data = self.generate_course_planner_dialogs(request_dto)
            if data is None:
                raise ValueError("Failed to generate course planner dialogs")
            
            return data.to_dict()
        
        except Exception as e:
            ExceptionUtils.log_exception(e)
            raise e

    def generate_course_planner_dialogs(self, request_dto:RequestDataDto, attempt: int = 0):
        if attempt > 0:
            self.logger.warning(f"!!!!!! Retrying course planner dialogs: {request_dto.ai_task_inputs.get('title')} attempt: {attempt}")
        try:
            system_prompt = self.generate_system_prompt_for_course_planner_dialogs(request_dto)
            
            # Use OpenAI Chat Service directly without creating threads
            aiChat = AnthropicChatService()
            updated_conversation = request_dto.ai_task_inputs.get('updated_conversation')
            if not updated_conversation or len(updated_conversation) == 0:
                raise ValueError("ai_task_inputs.updated_conversation must be provided and non-empty")
            run_result = None
            # Always include the system prompt every turn
            run_result = aiChat.chat(updated_conversation, system_prompt)
            DebugUtils.log_on_demand('generate_course_planner_dialogs run_result', run_result, toggle=False)
            DebugUtils.logger.info(f'>> Run_result received for course planner dialogs')
            if run_result is not None and run_result.response:
                # is_valid = self.is_course_planner_dialogs_valid(cleaned_data)
                return run_result
            
            # If we get here, generation failed
            if attempt < 2:
                self.logger.warning(f"Retrying course planner dialogs: Failed result:{run_result} attempt: {attempt + 1}")
                return self.generate_course_planner_dialogs(request_dto, attempt + 1)
            else:
                ExceptionUtils.log_exception(e)
                return None
        
        except Exception as e:
            if attempt < 2:
                return self.generate_course_planner_dialogs(request_dto, attempt + 1)
            else:
                ExceptionUtils.log_exception(e)
            return None
        
    def generate_system_prompt_for_course_planner_dialogs(self, request_dto:RequestDataDto):
        
        return PromptUtilsCoursePlannerConversation.build_system_prompt_update_course_planner_dialogs(
            self.target_language, 
            self.level,
            request_dto.ai_task_inputs.get('targetProfile', 'unknown'),
            request_dto.ai_task_inputs.get('learningGoal'),
            request_dto.ai_task_inputs.get('lesson'),
            request_dto.ai_task_inputs.get('userPrompt'),
            request_dto.ai_task_inputs.get('dialogContent'),
            request_dto.ai_task_inputs.get('keyVocabulary'),
            request_dto.ai_task_inputs.get('grammarFocus')
            
        )
        
    def process_document_from_text(self, request_dto:RequestDataDto, prompt: str, attempt: int = 0):
        try:
            self.logger.info(f"=== Processing document from text: {request_dto.ai_task_inputs.get('title')} attempt: {attempt}")
            gemini = GeminiChatService()
            DebugUtils.log_on_demand("process_document_from_text prompt", prompt, toggle=False)
            run_result = gemini.single_exchange(prompt, "You are an expert educator. You summarize documents into an outline curriculem.", best=True )
            DebugUtils.log_on_demand("process_document_from_text run_result", run_result, toggle=False)

            if not CoursePlannerValidator.is_valid_summarize_structure_of_document(run_result) and attempt < 3:
                return self.process_document_from_text(request_dto, prompt, attempt + 1)
            return run_result
        except Exception as e:
            ExceptionUtils.log_exception(e)
            return None
   
    def process_document(self, request_dto:RequestDataDto, attempt: int = 0):
        try:

            self.logger.info(f"=== Processing document: {request_dto.ai_task_inputs.get('title')}")
            prompt = PromptUtilsCoursePlannerConversation.build_prompt_generate_summary_structure_of_the_document(
                request_dto.ai_task_inputs['courseLanguageName'],
                request_dto.ai_task_inputs['instructionalLanguageName'],
                request_dto.ai_task_inputs['level'],
                request_dto.ai_task_inputs['targetProfile'],
                request_dto.ai_task_inputs.get('rawText','')
            )
            
            result = self.process_document_from_text(request_dto, prompt)
            if result is None:
                return self.process_document(request_dto, attempt + 1)
            else:
                self.logger.info(f"=== Processed structure document: {request_dto.ai_task_inputs.get('title')}")
                return json.loads(result)
            

        
        except Exception as e:
            ExceptionUtils.log_exception(e)
            if attempt < 3:
                return self.process_document(request_dto, attempt + 1)
            else:
                ExceptionUtils.log_exception(e)
                return None