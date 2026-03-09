from queue import Queue
from apps.ai.services.course_planner_dialog_services import CoursePlannerDialogServices
from apps.ai.prompts.prompt_utils_course_planner_tests import PromptUtilsCoursePlannerTests
from apps.ai.api.dtos.request_data_dto import RequestDataDto
from apps.ai.api.dtos.generate_course_planner_classroom_test_activity_dto import ClassroomTestActivityDto
from apps.ai.constants.enums import ClassroomTestType, Usage, WebhookEvent
from apps.ai.services.ai_job_response_services import AiJobResponseServices
from apps.ai.services.webhook_services import WebhookServices
from apps.ai.utils.debug_utils import DebugUtils
from apps.ai.utils.exception_utils import ExceptionUtils
from apps.ai.utils.classroom_test_activity_validator import ClassroomTestActivityValidator
from utils.json_utils import JsonUtils
import os
from apps.ai.api.ai_services.ai_management_services import AiManagementServices
import logging
import openai
import copy
import threading
from typing import List, Dict, Any
from apps.ai.utils.course_usage_utils import is_conversation_course

class CoursePlannerClassroomTestServices: 
    logger = logging.getLogger('ai')

    def __init__(self):

        self.BE_host = os.getenv('URL_BE_NESTJS')
        self.webhook_url = f'{self.BE_host}/course-planner/ai/classroom-test/webhook'
        self.system_prompt = "You are an expert instructional designer specializing in creating fair, valid and reliable lesson tests."
        
    def response_running_status_to_webhook(self, request_dto:RequestDataDto, type = WebhookEvent):
        WebhookServices.send_running_status_response_to_course_webhook(request_dto, type = type)
  
        
    def response_course_planner_lesson_test_result_to_webhook(self, request_dto:RequestDataDto):
        try:

            self.generate_lesson_test(request_dto)
            

        except Exception as e:
            ExceptionUtils.log_exception(e)
            response = AiJobResponseServices.generate_failed_response(
                request_dto, 
                type = WebhookEvent.COURSE_PLANNER_GENERATED,
                errorMessage = str(e)
            )
            
        
            
    def _has_dialogs(self, request_dto: RequestDataDto):
        if(request_dto.ai_task_inputs.get('lesson', None) 
           and request_dto.ai_task_inputs.get('lesson', None).get('jsonData', None) is not None 
           and request_dto.ai_task_inputs.get('lesson', None).get('jsonData', None).get('originalDialogs', None) is not None 
           and len(request_dto.ai_task_inputs.get('lesson', None).get('jsonData', None).get('originalDialogs', None)) > 0):
            return True
        return False
    
    def _process_single_activity_thread(self, request_dto: RequestDataDto, activityType: dict, attempt: int = 0):
        """
        Process a single classroom test activity in a thread.
        This method handles generation, validation, and webhook notification autonomously.
        """
        try:
            self.logger.info(f'Generating Classroom Test Activity: {activityType}')
            
            # Create DTO instance from the plain Python object
            activity_dto = ClassroomTestActivityDto.from_dict(activityType)
            run_result = self._generate_lesson_test_activity(request_dto, activity_dto)
            DebugUtils.log_on_demand('run_result', run_result, toggle=False)
            
            if run_result is not None:
                cleaned_data = JsonUtils.clean_return_ai_data(run_result)
                cleaned_data['classroomTestActivityType'] = activity_dto.classroomTestActivityType.value
                is_valid = self.validity_check(request_dto, cleaned_data, activity_dto)
                request_dto_clone = copy.deepcopy(request_dto)
                request_dto_clone.metadata['classroomTestActivity'] = activityType
                
                if is_valid:
                    response = AiJobResponseServices.generate_completed_response(
                        request_dto_clone,
                        data=cleaned_data,
                        type=request_dto.type
                    )
                    WebhookServices.send_data_to_webhook(
                        request_dto=response,
                        webhook_url=self.webhook_url,
                        label='response_course_planner_lesson_test_result_to_webhook '
                    )
                    self.logger.info(f'Successfully completed activity: {activity_dto.classroomTestActivityType.value}')
                else:
                    # Retry logic for invalid results
                    if attempt < 3:
                        self.logger.warning(f'Activity validation failed, retrying (attempt {attempt + 1}/3)')
                        self._process_single_activity_thread(request_dto, activityType, attempt + 1)
                    else:
                        self.logger.error(f'Activity validation failed after 3 attempts: {activity_dto.classroomTestActivityType.value}')
            else:
                self.logger.error(f'Failed to generate activity: {activityType}')
                
        except Exception as e:
            ExceptionUtils.log_exception(e)
            # Retry logic for exceptions
            if attempt < 3:
                self.logger.warning(f'Activity processing failed with exception, retrying (attempt {attempt + 1}/3)')
                self._process_single_activity_thread(request_dto, activityType, attempt + 1)
            else:
                self.logger.error(f'Activity processing failed after 3 attempts: {str(e)}')
    
    def _generate_lesson_test_activity(self, request_dto: RequestDataDto, classroomTestActivity:ClassroomTestActivityDto):
        self.logger.info(f"Generating lesson test activity: {classroomTestActivity}")
        if is_conversation_course(request_dto.course_data['usage']):
            if classroomTestActivity.classroomTestActivityType == ClassroomTestType.VOCABULARY_MULTIPLE_CHOICES:
                ai_management_services = AiManagementServices()
                built_prompt = PromptUtilsCoursePlannerTests.build_prompt_classroom_test_vocab_multiple_choices(request_dto, classroomTestActivity)
                run_result = ai_management_services.single_exchange(built_prompt, self.system_prompt)
                return run_result
            elif classroomTestActivity.classroomTestActivityType == ClassroomTestType.READING_COMPREHENSION:
                ai_management_services = AiManagementServices()
                built_prompt = PromptUtilsCoursePlannerTests.build_prompt_classroom_test_reading_comprehension(request_dto, classroomTestActivity)
                run_result = ai_management_services.single_exchange(built_prompt, self.system_prompt)
                return run_result
            elif classroomTestActivity.classroomTestActivityType == ClassroomTestType.SENTENCE_LISTENING_COMPREHENSION:
                ai_management_services = AiManagementServices()
                built_prompt = PromptUtilsCoursePlannerTests.build_prompt_classroom_test_sentence_listening_comprehension(request_dto, classroomTestActivity)
                run_result = ai_management_services.single_exchange(built_prompt, self.system_prompt)
                return run_result
            elif classroomTestActivity.classroomTestActivityType == ClassroomTestType.GRAMMAR_MULTIPLE_CHOICE:
                ai_management_services = AiManagementServices()
                built_prompt = PromptUtilsCoursePlannerTests.build_prompt_classroom_test_grammar_multiple_choice(request_dto, classroomTestActivity)
                run_result = ai_management_services.single_exchange(built_prompt, self.system_prompt)
                return run_result
            elif classroomTestActivity.classroomTestActivityType == ClassroomTestType.WRITTEN_SHORT_ANSWER:
                ai_management_services = AiManagementServices()
                built_prompt = PromptUtilsCoursePlannerTests.build_prompt_classroom_test_written_short_answer(request_dto, classroomTestActivity)
                run_result = ai_management_services.single_exchange(built_prompt, self.system_prompt)
                return run_result
            elif classroomTestActivity.classroomTestActivityType == ClassroomTestType.MATCHING_TERMINOLOGY:
                ai_management_services = AiManagementServices()
                built_prompt = PromptUtilsCoursePlannerTests.build_prompt_classroom_test_matching_terminology(request_dto, classroomTestActivity)
                run_result = ai_management_services.single_exchange(built_prompt, self.system_prompt)
                return run_result
            else:
                self.logger.error(f"Invalid activity type: {classroomTestActivity}")
                return None
        elif request_dto.course_data['usage'] == Usage.SKILLS_COURSE.value:
            if classroomTestActivity.classroomTestActivityType == ClassroomTestType.VOCABULARY_MULTIPLE_CHOICES:
                ai_management_services = AiManagementServices()
                built_prompt = PromptUtilsCoursePlannerTests.build_prompt_classroom_test_skills_terminology_multiple_choices(request_dto, classroomTestActivity)
                run_result = ai_management_services.single_exchange(built_prompt, self.system_prompt)
                return run_result
            elif classroomTestActivity.classroomTestActivityType == ClassroomTestType.FILL_IN_THE_BLANKS_READING_COMPREHENSION:
                ai_management_services = AiManagementServices()
                built_prompt = PromptUtilsCoursePlannerTests.build_prompt_classroom_test_skills_reading_comprehension(request_dto, classroomTestActivity)
                run_result = ai_management_services.single_exchange(built_prompt, self.system_prompt)
                return run_result
            elif classroomTestActivity.classroomTestActivityType == ClassroomTestType.WRITTEN_SHORT_ANSWER:
                ai_management_services = AiManagementServices()
                built_prompt = PromptUtilsCoursePlannerTests.build_prompt_classroom_test_skills_written_short_answer(request_dto, classroomTestActivity)
                run_result = ai_management_services.single_exchange(built_prompt, self.system_prompt)
                return run_result
            elif classroomTestActivity.classroomTestActivityType == ClassroomTestType.MATCHING_TERMINOLOGY:
                ai_management_services = AiManagementServices()
                built_prompt = PromptUtilsCoursePlannerTests.build_prompt_classroom_test_skills_matching_terminology(request_dto, classroomTestActivity)
                run_result = ai_management_services.single_exchange(built_prompt, self.system_prompt)
                return run_result
            else:
                self.logger.error(f"Invalid activity type: {classroomTestActivity}")
                return None
        else:
            self.logger.error(f"Invalid usage: {request_dto.course_data['usage']}")
            return None
        

    def generate_lesson_test(self, request_dto:RequestDataDto, attempt: int = 0):
        try:
            dialog_example_result = []
            if(self._has_dialogs(request_dto)):
                dialog_example_result = request_dto.ai_task_inputs.get('lesson', None).get('jsonData', None).get('originalDialogs', None)
                request_dto.ai_task_inputs['dialog_example_result'] = dialog_example_result

            else:
                course_planner_dialog_service = CoursePlannerDialogServices()
                dialog_example_result = course_planner_dialog_service.generate_course_planner_dialogs(request_dto, self.system_prompt)
                request_dto.ai_task_inputs['dialog_example_result'] = dialog_example_result.get('originalDialogs', [])
                
            # Spawn a thread for each activity (fire-and-forget)
            threads = []
            for activityType in request_dto.ai_task_inputs.get('classroomTestActivities', []):
                thread = threading.Thread(
                    target=self._process_single_activity_thread,
                    args=(request_dto, activityType),
                    daemon=True
                )
                thread.start()
                threads.append(thread)
                self.logger.info(f'Started thread for activity: {activityType}')
            
            self.logger.info(f'Started {len(threads)} threads for classroom test activities')
            return True

        except Exception as e:
            ExceptionUtils.log_exception(e)
            self.logger.error(f'Failed to start classroom test activity threads: {str(e)}')
            return False
    
    def validity_check(self, request_dto: RequestDataDto, cleaned_data, activity_dto: ClassroomTestActivityDto):
        if activity_dto.classroomTestActivityType == ClassroomTestType.VOCABULARY_MULTIPLE_CHOICES:
            return ClassroomTestActivityValidator.is_valid_multiple_choices_activity(cleaned_data)
        elif activity_dto.classroomTestActivityType == ClassroomTestType.READING_COMPREHENSION:
            return ClassroomTestActivityValidator.is_valid_reading_comprehension_activity(cleaned_data)
        elif activity_dto.classroomTestActivityType == ClassroomTestType.FILL_IN_THE_BLANKS_READING_COMPREHENSION:
            return ClassroomTestActivityValidator.is_valid_reading_comprehension_activity(cleaned_data)
        elif activity_dto.classroomTestActivityType == ClassroomTestType.SENTENCE_LISTENING_COMPREHENSION:
            return ClassroomTestActivityValidator.is_valid_sentence_listening_comprehension_activity(cleaned_data)
        elif activity_dto.classroomTestActivityType == ClassroomTestType.GRAMMAR_MULTIPLE_CHOICE:
            return ClassroomTestActivityValidator.is_valid_multiple_choices_activity(cleaned_data)
        elif activity_dto.classroomTestActivityType == ClassroomTestType.WRITTEN_SHORT_ANSWER:
            return ClassroomTestActivityValidator.is_valid_written_short_answer_activity(cleaned_data)
        elif activity_dto.classroomTestActivityType == ClassroomTestType.MATCHING_TERMINOLOGY:
            return ClassroomTestActivityValidator.is_valid_matching_terminology_activity(cleaned_data)
        else:
            raise ValueError("Invalid activity type")
            


   
