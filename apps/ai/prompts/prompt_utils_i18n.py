from apps.ai.api.dtos.request_data_dto import RequestDataDto
from apps.ai.utils.debug_utils import DebugUtils
from apps.ai.utils.json_sample_utils import JsonSampleUtils
from apps.ai.prompts.prompt_utils_generic import PromptUtilsGeneric


class PromptUtilsI18n:

    @staticmethod
    def generate_translation_prompt(request_dto: RequestDataDto):
        
        format = JsonSampleUtils.translate_inputs_sample()
        _prompt = f"""
        Context:
        You are an expert translator of all languages in the world.
        Below is a list of vocabulary in {request_dto.course_data.get('courseLanguageName','')} with language code {request_dto.course_data.get('courseLanguageCode','')}:
        {request_dto.ai_task_inputs.get('inputs_for_translation')}
        
        This vocabulary is in the context of the following lesson:
        {request_dto.ai_task_inputs.get('context','')} {request_dto.ai_task_inputs.get('dialog_data','')}
        
        You will translate the vocabulary to the following language:
        {request_dto.ai_task_inputs.get('instructionalLanguageName','')} with language code {request_dto.ai_task_inputs.get('instructionalLanguageCode','')}
        You can provide two translations, comma delineated as a single string if the contextual explanation you provide differs from the standard definition
        Expanation is always a single string.
        The activityId is {request_dto.metadata.get('activityId','unknown ')}
        
        You will return the translations strictly in the following json format:
        {format}
        """
        DebugUtils.log_on_demand('generate_translation_prompt', _prompt, toggle=False)
        return _prompt
    
    @staticmethod
    def generate_instructional_language_change_prompt(request_dto: RequestDataDto):
        i18n_file = request_dto.ai_task_inputs.get('i18nFile', None)
        new_language = request_dto.ai_task_inputs.get('newInstructionalLanguageCode', None)
        original_language = request_dto.ai_task_inputs.get('currentInstructionalLanguageCode', None)
        if i18n_file is None:
            return None
        _prompt = f"""
        Context:
        You are an expert translator of all languages in the world.
        Below is an i18n file in JSON format.
        
        Instruction:
        - You will translate the values from the original language to the new language.
        - The original language is: {original_language}
        - The new language is: {new_language}
        - The i18n file is: {i18n_file}

        Output:
        - You will output the i18n file in JSON format.
        - You will output all the keys.
        - You will output all the values translated to the new language.
        - The length of the i18n file provided and the length of the output i18n file must be the same.
        - return only the json i18n file.


        """
        DebugUtils.log_on_demand('generate_instructional_language_change_prompt', _prompt, toggle=False)
        return _prompt
        