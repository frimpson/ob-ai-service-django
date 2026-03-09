from apps.ai.api.dtos.request_data_dto import RequestDataDto
from apps.ai.constants.enums import Usage
from apps.ai.utils.debug_utils import DebugUtils
from apps.ai.utils.json_sample_utils import JsonSampleUtils
from apps.ai.utils.course_usage_utils import is_pronunciation_course, is_skills_course, is_language_course_or_eval_or_placement, is_reading_course

class PromptUtilsGeneric:
    
    @staticmethod
    def return_json_no_wrap(desired_format):
        return f"""Return the results exactly in this format: {desired_format}
        This is the json object you will return. Do NOT wrap the results in an extra json object
        The results MUST be valid json. 
    
        """

    

    @staticmethod
    def generate_simplicity_statement(level):
        simplicity_instruction = ''
        if level == 1:
            simplicity_instruction = 'Keep the vocabulary basic for beginner learners. Syntax must be basic'
        elif level < 3:
            simplicity_instruction = 'Keep the vocabulary very common and simple. Syntax must be simple'
        elif level < 5:
            simplicity_instruction = 'The vocabulary should be appropriate to intermediate learners. Do not include very common words. Choose the less common words from the text'
        return simplicity_instruction
    
    @staticmethod
    def get_word_frequency_statement(frequency, target_language):
         return f" First, find a list of the {frequency} most common, frequently used words in {target_language}. Only use  words in this list to make a dialog " 

    @staticmethod
    def get_cefr_map():
        cefr = {
            1 : 'A1',
            2 : 'A2',
            3 : 'B1',
            4 : 'B2',
            5 : 'C1',
            6 : 'C2',
        }
        return cefr
    
    @staticmethod
    def get_skills_level_map():
        cefr = {
            1 : 'Beginner Level',
            2 : 'Lower Intermediate Level',
            3 : 'Intermediate Level',
            4 : 'Upper Intermediate Level',
            5 : 'Advanced Level',
            6 : 'Expert Level',
        }
        return cefr
    
    @staticmethod  
    def verify_vocab_language(target_language):
        return f""" 
        (a) Identify the language of each word you selected and provide a confidence score between 0 and 10 that the word is in {target_language}.
        (b) Remove values from your selection that have a confidence score less than 7."""
        
    @staticmethod  
    def verify_explanation_language(instructional_language):
        return f""" 
        (a) Identify the language of each explanation you created and provide a confidence score between 0 and 10 that the explanation is in {instructional_language}.
        (b) If the confidence score is less than 7, remwrite the explanation in {instructional_language}."""
    
    @staticmethod
    def cefr_explanation():
        return """CEFR has six levels: A1, A2, B1, B2, C1, C2.
        A1 is the lowest level and C2 is the most advanced level."""
        
    @staticmethod
    def build_level_guidance(studentLevel):
        if not studentLevel: return ''

        levelInstructions = {
            'A1': 'Basic vocabulary (100-700 words), simple sentence structures, and familiar everyday topics',
            'A2': 'Basic vocabulary (700-1000 words), simple compound sentences, and topics about immediate needs',
            'B1': 'Intermediate vocabulary (1000-1500 words), complex sentences, and topics about work, school, and leisure',
            'B2': 'Intermediate vocabulary (1500-2000 words), complex grammatical structures, and abstract topics',
            'C1': 'Use sophisticated language, extensive vocabulary (2000-2500 words), complex discourse markers, and nuanced topics',
            'C2': 'Use native-like fluency, comprehensive vocabulary, complex idiomatic expressions, and sophisticated academic/professional topics'
        }

        return f"""
        **{studentLevel} LEVEL-SPECIFIC REQUIREMENTS:**
        {levelInstructions[studentLevel] if studentLevel in levelInstructions else 'Adapt content to the specified level'}
        - Ensure all content is appropriate for {studentLevel} level learners
        - Use vocabulary and grammar structures suitable for this level
        - Design activities that challenge but don't overwhelm {studentLevel} students"""
        
    @staticmethod
    def vocab_guidance_for_dialog(level_int, cefr_map):
        prompt= f"""Students are LEARNING at {cefr_map[level_int]}  CEFR level. 
            Do not include too much {cefr_map[level_int]} CEFR level vocabulary.
            Limit the {cefr_map[level_int]} CEFR level vocabulary to no more that 15 words so student cognitive load is not too high."""
        if level_int > 1:
            prompt += f"""Students are comfortable at {cefr_map[level_int - 1]} CEFR level."""    
        return prompt
    
    
    @staticmethod
    def min_avg_word_by_level(level: str):
        map = { 'A1': 5, 'A2': 8, 'B1': 12, 'B2': 16, 'C1': 20, 'C2': 22 }
        return map[level] if level in map else 12
    
    @staticmethod
    def generate_assistant_prompt(target_language: str, instructional_language: str, level: str, prompt: str, usage: Usage):
        if is_skills_course(usage):
            if level:
                return PromptUtilsGeneric.generate_skills_assistant_prompt_for_skills_course(level, prompt)
            else:
                return PromptUtilsGeneric.generate_assistant_prompt_without_level_for_skills_course( prompt)
        elif is_language_course_or_eval_or_placement(usage) or is_reading_course(usage):
            if level:
                return PromptUtilsGeneric.generate_assistant_prompt_with_level(target_language, instructional_language, level, prompt)
            else:
                return PromptUtilsGeneric.generate_assistant_prompt_without_level(target_language, instructional_language, prompt)
        elif is_pronunciation_course(usage):
            return PromptUtilsGeneric.generate_assistant_prompt_for_pronunciation_course(target_language, instructional_language, level, prompt)
        else:
            raise Exception(f"Usage {usage} not supported")
    
         
    @staticmethod
    def generate_assistant_prompt_with_level(target_language, instructional_language, level, prompt):
        level_int = int(level)
        cefr_map= PromptUtilsGeneric.get_cefr_map()
        cefrLevel = cefr_map[level_int] 

        if level_int > 3:
            instructional_language = target_language

        _instructions = f"You are an expert in teaching {target_language} language as a second language. You can build a complete course content to study {target_language} language."
        _instructions += f"So you're target language to teach is: {target_language} and your instructional language is: {instructional_language}."
        _instructions += f"Your content should focus on level {level}. This is {cefrLevel} of the CEFR scale (A1, A2, B1, B2, C1, C2) "
        if prompt and len(prompt) > 0:
            _instructions += f"The topic for the course is this: {prompt}"
        _instructions += PromptUtilsGeneric.generate_simplicity_statement(level_int)

        DebugUtils.log_on_demand(" the_sys_prompt",  _instructions, toggle=False )
        return _instructions
    
    @staticmethod
    def generate_skills_assistant_prompt_for_skills_course(level, prompt):
        level_int = int(level)
        level_map= PromptUtilsGeneric.get_skills_level_map()
        skill_level = level_map[level_int] 

        _instructions = f"You are training adults students in a specialist course. "
        if prompt and len(prompt) > 0:
            _instructions += f"The topic for the course is this: {prompt}. "
        _instructions += f"Your content should focus on knowledge content at  {skill_level}. "

        DebugUtils.log_on_demand(" the_sys_prompt",  _instructions, toggle=False )
        return _instructions
    
    @staticmethod
    def generate_assistant_prompt_without_level(target_language, instructional_language, prompt):

        _instructions = f"You are an expert in teaching {target_language} language as a second language. You can build a complete course content to study {target_language} language. "
        _instructions += f"So you're target language to teach is: {target_language} and your instructional language is: {instructional_language}. "
        if prompt and len(prompt) > 0:
            _instructions += f"The topic for the course is this: {prompt} "

        DebugUtils.log_on_demand(" generate_assistant_prompt_without_level",  _instructions, toggle=False )
        return _instructions
    
    @staticmethod
    def generate_assistant_prompt_for_pronunciation_course(target_language, instructional_language, level, prompt):
        _instructions = f"You are an expert in teaching pronunciation of {target_language} language as a second language. You can build a complete course content to study pronunciation and script of {target_language} language. "
        _instructions += f"So you're target language to teach is: {target_language} and your instructional language is: {instructional_language}. "
        if prompt and len(prompt) > 0:
            _instructions += f"The topic for the course is this: {prompt} "
        DebugUtils.log_on_demand(" generate_assistant_prompt_for_pronunciation_course",  _instructions, toggle=False )
        return _instructions
    
    @staticmethod
    def generate_assistant_prompt_without_level_for_skills_course( prompt):

        _instructions = f"You are training adults students in a specialist course "
        if prompt and len(prompt) > 0:
            _instructions += f"The topic for the course is this: {prompt} "

        DebugUtils.log_on_demand(" the_sys_prompt",  _instructions, toggle=False )
        return _instructions
        

    
    @staticmethod
    def _vocab_explanation(instructional_language, target_language):
        if instructional_language == target_language:
            return f"Provide a brief simple language detail explanation for the instruction in {instructional_language}. Maximum 100 characters. {PromptUtilsGeneric.verify_explanation_language(target_language)}"
        return f"Provide a translation in {instructional_language} for the instruction in {target_language}. Maximum 100 characters. {PromptUtilsGeneric.verify_explanation_language(target_language)}"
    
    @staticmethod
    def build_prompt_for_cefr_exemplars(dto: RequestDataDto):
        target_language = dto.course_data['courseLanguageName']
        prompt = f"""
        ##Context
        You are an expert is CEFR and teaching {target_language} as a second language.
        You will create exemplar statements for each CEFR level in {target_language}.
        
        ##Instructions
        Create 36 {target_language} sentences. 
        This will be divided into 6 complete, well formed exemplar sentences for each CEFR level in {target_language}.
        Hence six CEFR levels. Each level has six exemplar statements.
        Each sentence must use syntax and vocabulary appropriate to the cefr level.
        Each sentence must be a statement.

        ##Output Data
        The sentences should be relevant to this context: {dto.ai_task_inputs['context']}.
        return results in this json format {JsonSampleUtils._cefr_sample_format()}. Results must be valid json
        
        ##Validate
        There are 36  sentences in the output.
        All sentences are statements.
        The json format is valid and matches the sample format.
        
        
        """

        DebugUtils.log_on_demand('build_prompt_for_cefr_exemplars', prompt, toggle=False)
        return prompt
