from apps.ai.api.dtos.request_data_dto import RequestDataDto
from apps.ai.utils.debug_utils import DebugUtils
from apps.ai.utils.json_sample_utils import JsonSampleUtils

from apps.ai.prompts.prompt_utils_generic import PromptUtilsGeneric

class PromptUtilsSyllabus:
    
    @staticmethod
    def build_prompt_generate_syllabus(prompt: str, lessonCount, target_language, instructional_language, level):
        _section_count = 1
        level_int = int(level)
        cefr_map= PromptUtilsGeneric.get_cefr_map()
        cefrLevel = cefr_map[level_int] 
        if isinstance(lessonCount, (int, float)) and lessonCount > 0:           
            _section_count = lessonCount / 4
        if level_int > 3:
            instructional_language = target_language

        _syllabus_format = {"title":"Course Title","description":"Course description","learningOutcome":"Learning Outcome","sections":[{"title":"Section 1","lessons":[{"index":0,"title":"Lesson 1 Title"},{"index":1,"title":"Lesson 2 Title"}]}]}
        _prompt = f"""
            Generate a language syllabus for teaching {target_language} as a second language.
            Respond using this json structure {_syllabus_format}. This json format is called courseJsonFormat.
            Two json fields, description and learning outcome should use {instructional_language}.
            All other json content should be in {target_language}.
            
            The syllabus should focus on {cefrLevel}. {cefrLevel} is one of six CEFR levels of language proficiency (A1, A2, B1, B2, C1, C2).
            The syllabus theme is as follows: {prompt}.
            The course will have {_section_count} sections. Each section has four lessons. The four lessons in a section should have very similar content so the learner repeatedly learns similar contexts.
            Return only the JSON response in courseJsonFormat. Do not return any data outside the json. Please ensure your json response is valid json.
            Only use fields provided in courseJsonFormat.
            """
        
        DebugUtils.log_on_demand('build_prompt_generate_syllabus', _prompt, toggle=False)

        return _prompt
    
    @staticmethod
    def build_prompt_generate_reading_syllabus(prompt: str, lessonCount, target_language, instructional_language, level):
        _section_count = 1
        level_int = int(level)
        cefr_map= PromptUtilsGeneric.get_cefr_map()
        cefrLevel = cefr_map[level_int] 
        if isinstance(lessonCount, (int, float)) and lessonCount > 0:           
            _section_count = lessonCount / 4
        if level_int > 3:
            instructional_language = target_language

        _syllabus_format = {"title":"Course Title","description":"Course description","learningOutcome":"Learning Outcome","sections":[{"title":"Section 1","lessons":[{"index":0,"title":"Lesson 1 Title"},{"index":1,"title":"Lesson 2 Title"}]}]}
        _prompt = f"""
            Generate a reading skills syllabus for teaching {target_language} as a second language.
            Respond using this json structure {_syllabus_format}. This json format is called courseJsonFormat.
            Two json fields, description and learning outcome should use {instructional_language}.
            Bpth description and learning outcome will focus on reading skills that the students will learn.
            All other json content should be in {target_language}.
            
            The syllabus should focus on {cefrLevel}. {cefrLevel} is one of six CEFR levels of language proficiency (A1, A2, B1, B2, C1, C2).
            The syllabus theme is as follows: {prompt}.
            The course will have {_section_count} sections. Each section has four lessons. The four lessons in a section should have very similar content so the learner repeatedly learns similar contexts.
            Return only the JSON response in courseJsonFormat. Do not return any data outside the json. Please ensure your json response is valid json.
            Only use fields provided in courseJsonFormat.
            """
        
        DebugUtils.log_on_demand('build_prompt_generate_syllabus', _prompt, toggle=False)

        return _prompt
    
    @staticmethod
    def build_prompt_generate_skill_syllabus(prompt: str, lessonCount, target_language, instructional_language, level):

        _section_count = 1
        level_int = int(level)
        level_map= PromptUtilsGeneric.get_skills_level_map()
        skill_level = level_map[level_int] 
        if isinstance(lessonCount, (int, float)) and lessonCount > 0:           
            _section_count = lessonCount / 4

        _syllabus_format = {"title":"Course Title","description":"Course description","learningOutcome":"Learning Outcome","sections":[{"title":"Section 1","lessons":[{"index":0,"title":"Lesson 1 Title"},{"index":1,"title":"Lesson 2 Title"}]}]}
        _prompt = f"""
            You are a specialist tasked with teaching adults about your specialist knowledge.
            You are an expert in this topic: {prompt}
            Generate a  syllabus for teaching this topic in {target_language} to adults who are at {skill_level} in this topic and native speakers of {target_language}.
            Respond using this json structure {_syllabus_format}. This json format is called courseJsonFormat.
            Description field describes the content of the course in three or four sentences.
            Learning outcome field describes the learning outcome of the course in three or four bullet points formatted as a single string (use standard markup for bullets) .
            Learning outcome is a string field. it is NOT an array.
            The syllabus should focus on learning content at {skill_level} on this topic.
            The syllabus theme is as follows: {prompt}.
            The course will have {_section_count} sections. Each section has four lessons.
            The four lessons in a section should have very similar content so the learner repeatedly learns similar contexts.
            Return only the JSON response in courseJsonFormat. Do not return any data outside the json.
            Please ensure your json response is valid json.
            Only use fields provided in courseJsonFormat.
            """



        
        DebugUtils.log_on_demand('build_prompt_generate_syllabus', _prompt, toggle=False)

        return _prompt
    

