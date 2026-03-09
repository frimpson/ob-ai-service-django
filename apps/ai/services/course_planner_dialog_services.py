from apps.ai.prompts.prompt_utils_course_planner_pronounciation import PromptUtilsCoursePlannerPronounciation
from apps.ai.api.ai_services.token_estimation_service import TokenEstimationPolicy
from apps.ai.prompts.prompt_utils_course_planner_reading import PromptUtilsCoursePlannerReading
from apps.ai.constants.enums import AiProvider
from apps.ai.api.ai_services.ai_management_services import AiManagementServices
from apps.ai.api.dtos.request_data_dto import RequestDataDto

from apps.ai.utils.debug_utils import DebugUtils
from apps.ai.utils.exception_utils import ExceptionUtils
from apps.ai.utils.course_usage_utils import is_conversation_course, is_pronunciation_course, is_reading_course, is_skills_course
from apps.ai.prompts.prompt_utils_course_planner_conversation import PromptUtilsCoursePlannerConversation
from apps.ai.prompts.prompt_utils_course_planner_skills import PromptUtilsCoursePlannerSkills
from utils.json_utils import JsonUtils


class CoursePlannerDialogServices:
    
    def generate_course_planner_dialogs(self, request_dto:RequestDataDto, system_prompt: str, max_attempts: int = 3):
        # Generate dialog example prompt first
        _dialog_example_prompt = None
        if is_conversation_course(request_dto.course_data['usage']):
            _dialog_example_prompt = PromptUtilsCoursePlannerConversation.build_prompt_generate_dialog_for_lesson_content(
                request_dto.course_data['courseLanguageName'], 
                request_dto.course_data['instructionalLanguageName'], 
                request_dto.course_data['level'],
                request_dto,
            )
        elif is_pronunciation_course(request_dto.course_data['usage']):
            # Reuse conversation planner prompts for pronunciation courses
            _dialog_example_prompt = PromptUtilsCoursePlannerPronounciation.build_prompt_generate_dialog_for_lesson_content(
                request_dto.course_data['courseLanguageName'], 
                request_dto.course_data['instructionalLanguageName'], 
                request_dto.course_data['level'],
                request_dto,
            )
        elif is_reading_course(request_dto.course_data['usage']):
            _dialog_example_prompt = PromptUtilsCoursePlannerReading.build_prompt_generate_readings_for_lesson_content(
                request_dto.course_data['courseLanguageName'], 
                request_dto.course_data['level'],
                request_dto,
            )
        elif is_skills_course(request_dto.course_data['usage']):
            _dialog_example_prompt = PromptUtilsCoursePlannerSkills.build_prompt_generate_skill_dialog_for_lesson_content(
                request_dto.course_data['courseLanguageName'], 
                request_dto.course_data['level'],
                request_dto,
            )
        else:
            raise ValueError("Invalid usage")
        
        DebugUtils.log_on_demand('_dialog_example_prompt', _dialog_example_prompt, toggle=False)
        
        chatService = AiManagementServices()
        lesson_title = request_dto.ai_task_inputs.get('lesson', {}).get('title', 'unknown')

        _retry_temperatures = [0.3, 0.4, 0.6]

        for attempt in range(max_attempts):
            try:
                temperature = _retry_temperatures[attempt] if attempt < len(_retry_temperatures) else 0.6
                dialog_example_result = chatService.single_exchange_auto(
                    _dialog_example_prompt,
                    system_prompt,
                    TokenEstimationPolicy.MAX,
                    temperature=temperature
                )
                DebugUtils.log_on_demand('dialog_example_result', dialog_example_result, toggle=False)
                cleaned_dialog_example_result = JsonUtils.clean_return_ai_data(dialog_example_result)
                if cleaned_dialog_example_result is not None:
                    return cleaned_dialog_example_result
            except Exception as e:
                ExceptionUtils.log_exception(e)

            if attempt < max_attempts - 1:
                DebugUtils.logger.warning(
                    f"generate_course_planner_dialogs failed, retrying attempt {attempt + 2}/{max_attempts}: lesson title: {lesson_title}"
                )

        DebugUtils.logger.error(
            f"generate_course_planner_dialogs failed after {max_attempts} attempts: lesson title: {lesson_title}"
        )
        return {'originalDialogs': ''}
