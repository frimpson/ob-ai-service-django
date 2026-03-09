from apps.ai.api.dtos.generate_course_planner_classroom_test_activity_dto import ClassroomTestActivityDto
from apps.ai.utils.json_sample_classroom_test_utils import JsonSampleClassroomTestUtils
from apps.ai.utils.debug_utils import DebugUtils
from apps.ai.utils.file_reader_utils import FileReaderUtils
from apps.ai.utils.json_sample_utils import JsonSampleUtils
from apps.ai.prompts.prompt_utils_generic import PromptUtilsGeneric
import logging

class PromptUtilsCoursePlannerTests:
    
    logger = logging.getLogger('prompt_utils_course_planner_tests')
    
    @staticmethod
    def build_prompt_classroom_test_skills_terminology_multiple_choices(request_dto, activityType:ClassroomTestActivityDto):
        targetProfile = request_dto.ai_task_inputs['targetProfile']
        learningGoal = request_dto.ai_task_inputs['learningGoal']
        instructional_language = request_dto.course_data['instructionalLanguageName']
        target_language = request_dto.course_data['courseLanguageName']
        level = request_dto.course_data['level']
        prompt = '',
        setting = request_dto.ai_task_inputs['setting']
        keyVocabulary = request_dto.ai_task_inputs['keyVocabulary']
        essentialPhrases = request_dto.ai_task_inputs['essentialPhrases']
        grammarFocus = request_dto.ai_task_inputs['grammarFocus']
        lesson = request_dto.ai_task_inputs['lesson']
        lessonObjectives = request_dto.ai_task_inputs['lessonObjectives']
        sourceMaterial = request_dto.ai_task_inputs.get('sourceMaterial', lesson['context'])
        dialog_examples = request_dto.ai_task_inputs.get('dialog_example_result', [])
        
        level_int = int(level)
        level_map= PromptUtilsGeneric.get_skills_level_map()
        skill_level = level_map[level_int]
        
        lesson_prompt = f""" 
            LessonId: {lesson['id']}
            Title: {lesson['title']}
            Context: {lesson['context']}
            Lesson Objectives: {lessonObjectives}
            Setting: {setting}
            Key Terminology: {keyVocabulary}
            Essential Phrases: {essentialPhrases}
            Grammar Focus: {grammarFocus}
            Dialog Examples: {[dialog['content'] for dialog in dialog_examples]}
            Source Material: {sourceMaterial}
        """
        
        format = JsonSampleClassroomTestUtils.vocab_multiple_choice_sample()
        prompt = f"""
            Context:
            You are an expert instructional designer specializing in creating reliable, fair and valid evaluations for skills courses.
            We are generating a test for a {target_language}  course lesson designed for {targetProfile} with ability at {skill_level}. 
            The course focuses on the learning goal: {learningGoal}.
            
            The lesson details are as follows:
                {lesson_prompt}
                
            Instructions:
            - Create a terminology multiple choice items in the following JSON format: {str(format)}. This format is called multipleChoiceItemsJsonFormat.
            - Create exactly {activityType.count} items.
            - There will be four options for each item.
            - Prioritize terminology in Key Terminology and Essential Phrases.
            - You can also extract other terminology from Source Material if more items are needed.
            - The item prompt is always a specialist term or phrase in {target_language}.
            - The item options are always plausible meanings in {target_language}.
            - The item options have similar length in characters.
            - The first option is always the correct meaning.
            - The remaining options are always incorrect meanings.
                    
            Validate:
            - The response must be valid JSON matching the specified format: multipleChoiceItemsJsonFormat.
            - The first option is always the correct meaning.
            - The remaining options are always incorrect meanings.
            - The item prompt is always a word or phrase in {target_language}.
            - The item options are always plausible meanings in {instructional_language}.
            - The item options are always in {instructional_language}.
            """.strip()
            
        DebugUtils.log_on_demand('build_prompt_classroom_test_skills_terminology_multiple_choices', prompt, toggle=False)

        return prompt
    
    @staticmethod
    def build_prompt_classroom_test_skills_written_short_answer(request_dto, activityType:ClassroomTestActivityDto):
        targetProfile = request_dto.ai_task_inputs['targetProfile']
        learningGoal = request_dto.ai_task_inputs['learningGoal']
        instructional_language = request_dto.course_data['instructionalLanguageName']
        target_language = request_dto.course_data['courseLanguageName']
        level = request_dto.course_data['level']
        prompt = '',
        setting = request_dto.ai_task_inputs['setting']
        keyVocabulary = request_dto.ai_task_inputs['keyVocabulary']
        essentialPhrases = request_dto.ai_task_inputs['essentialPhrases']
        grammarFocus = request_dto.ai_task_inputs['grammarFocus']
        lesson = request_dto.ai_task_inputs['lesson']
        lessonObjectives = request_dto.ai_task_inputs['lessonObjectives']
        sourceMaterial = request_dto.ai_task_inputs.get('sourceMaterial', lesson['context'])
        dialog_examples = request_dto.ai_task_inputs.get('dialog_example_result', [])
        
        level_int = int(level)
        level_map= PromptUtilsGeneric.get_skills_level_map()
        skill_level = level_map[level_int]
        
        lesson_prompt = f""" 
            LessonId: {lesson['id']}
            Title: {lesson['title']}
            Context: {lesson['context']}
            Lesson Objectives: {lessonObjectives}
            Setting: {setting}
            Key Vocabulary: {keyVocabulary}
            Essential Phrases: {essentialPhrases}
            Grammar Focus: {grammarFocus}
            Sample Passages: {[dialog['content'] for dialog in dialog_examples]}
            Source Material: {sourceMaterial}
        """
        
        format = JsonSampleClassroomTestUtils.written_short_answer_sample()
        prompt = f"""
            Context:
            You are an expert instructional designer specializing in creating reliable, fair and valid skills course evaluations.
            We are generating a test for a {target_language}  lesson designed for {targetProfile} with ability at {skill_level} . 
            The course focuses on the learning goal: {learningGoal}.
            
            The lesson details are as follows:
                {lesson_prompt}
                
            Instructions:
            - Create a written short answer test following JSON format: {str(format)}. This format is called shortAnswerJsonFormat.
            - Create exactly {activityType.count} items.
            - Each prompt is a question in {target_language} .
            - Your selected prompt should elicit a one or two sentence answer that captures a key idea from the lesson.
                    
            Validate:
            - Your response must be valid JSON matching the specified format: shortAnswerJsonFormat.
            - There are exactly {activityType.count} items.
            - The item prompt is always a question in {target_language}.
            """.strip()
            
        DebugUtils.log_on_demand('build_prompt_generate_course_planner', prompt, toggle=False)

        return prompt
    
    @staticmethod
    def build_prompt_classroom_test_skills_reading_comprehension(request_dto, activityType:ClassroomTestActivityDto):
        targetProfile = request_dto.ai_task_inputs['targetProfile']
        learningGoal = request_dto.ai_task_inputs['learningGoal']
        instructional_language = request_dto.course_data['instructionalLanguageName']
        target_language = request_dto.course_data['courseLanguageName']
        level = request_dto.course_data['level']
        prompt = '',
        setting = request_dto.ai_task_inputs['setting']
        keyVocabulary = request_dto.ai_task_inputs['keyVocabulary']
        essentialPhrases = request_dto.ai_task_inputs['essentialPhrases']
        grammarFocus = request_dto.ai_task_inputs['grammarFocus']
        lesson = request_dto.ai_task_inputs['lesson']
        lessonObjectives = request_dto.ai_task_inputs['lessonObjectives']
        sourceMaterial = request_dto.ai_task_inputs.get('sourceMaterial', lesson['context'])
        dialog_examples = request_dto.ai_task_inputs.get('dialog_example_result', [])
        
        level_int = int(level)
        skill_map= PromptUtilsGeneric.get_skills_level_map()
        skill_level = skill_map[level_int]
        
        item_count = 3
        if level_int > 4:
            item_count = 8
        elif level_int > 2:
            item_count = 6
        
        lesson_prompt = f""" 
            LessonId: {lesson['id']}
            Title: {lesson['title']}
            Context: {lesson['context']}
            Lesson Objectives: {lessonObjectives}
            Setting: {setting}
            Key Vocabulary: {keyVocabulary}
            Essential Phrases: {essentialPhrases}
            Grammar Focus: {grammarFocus}
            Reading Passages: {[dialog['content'] for dialog in dialog_examples]}
            Source Material: {sourceMaterial}
        """
        format = JsonSampleClassroomTestUtils.reading_comprehension_blank_sample()
        prompt = f"""
            Context:
            You are an expert instructional designer specializing in creating reliable, fair and valid skills course evaluations.
            We are generating a test for a {target_language}  lesson designed for {targetProfile} with ability at {skill_level} . 
            The course focuses on the learning goal: {learningGoal}.
            Students are native speakers of {instructional_language}.
            
            The lesson details are as follows:
                {lesson_prompt}
                
            Reading Passage Instructions:
            - Create a reading comprehension test in the following JSON format: {str(format)}. This format is called readingComprehensionTestJsonFormat.
            - The test will include one reading passage you selected and copied verbatim from Reading Passages above. 
            _ Remove {item_count} phrases from the reading passage.
            _ Replace each of the {item_count} removed phrases with underscores ("__________").
            _ Each of the {item_count} underscores represent a blank to be filled in by the correct option.
            
            Item Instructions:
            _ The item prompt (aka question) simply states "Blank 1, Blank 2, etc."
            _ The first option is always the correct answer. This will be the phrase you removed from the reading passage.
            _ The remaining options (aka distractors) are always wrong. It would be factually incorrect in the context of the reading passage.
            _ The remaining options (aka distractors) should nonetheless seem like plausible answers to a learner..
            - Create exactly {item_count} multiple choice items. One item for each of the {item_count} blanks.
            - Use plain text. No markdown formatting.
                    
            Validate:
            - The response must be valid JSON matching the specified format: readingComprehensionTestJsonFormat.
            - There are exactly {item_count} items in the test.
            - There are exactly {item_count} blanks in the reading passage.
            - Each correct answer is always the text you replaced with underscores.
            - The first option is always the correct test, i.e., the text you replaced with underscores.
            - The remaining options are always incorrect.
            - All item options are always plausible answers .
            - The wrong options (aka distractors) are definitely wrong answers but plausible .
            - The item options are always in {target_language}.
            """.strip()
            
        DebugUtils.log_on_demand('build_prompt_generate_course_planner', prompt, toggle=False)

        return prompt
    
    
    @staticmethod
    def build_prompt_classroom_test_vocab_multiple_choices(request_dto, activityType:ClassroomTestActivityDto):
        targetProfile = request_dto.ai_task_inputs['targetProfile']
        learningGoal = request_dto.ai_task_inputs['learningGoal']
        instructional_language = request_dto.course_data['instructionalLanguageName']
        target_language = request_dto.course_data['courseLanguageName']
        level = request_dto.course_data['level']
        prompt = '',
        setting = request_dto.ai_task_inputs['setting']
        keyVocabulary = request_dto.ai_task_inputs['keyVocabulary']
        essentialPhrases = request_dto.ai_task_inputs['essentialPhrases']
        grammarFocus = request_dto.ai_task_inputs['grammarFocus']
        lesson = request_dto.ai_task_inputs['lesson']
        lessonObjectives = request_dto.ai_task_inputs['lessonObjectives']
        sourceMaterial = request_dto.ai_task_inputs.get('sourceMaterial', lesson['context'])
        dialog_examples = request_dto.ai_task_inputs.get('dialog_example_result', [])
        
        level_int = int(level)
        cefr_map= PromptUtilsGeneric.get_cefr_map()
        cefrLevel = cefr_map[level_int]
        
        lesson_prompt = f""" 
            LessonId: {lesson['id']}
            Title: {lesson['title']}
            Context: {lesson['context']}
            Lesson Objectives: {lessonObjectives}
            Setting: {setting}
            Key Vocabulary: {keyVocabulary}
            Essential Phrases: {essentialPhrases}
            Grammar Focus: {grammarFocus}
            Dialog Examples: {[dialog['content'] for dialog in dialog_examples]}
            Source Material: {sourceMaterial}
        """
        
        format = JsonSampleClassroomTestUtils.vocab_multiple_choice_sample()
        prompt = f"""
            Context:
            You are an expert instructional designer specializing in creating reliable, fair and valid second language evaluations.
            We are generating a test for a {target_language} language course lesson designed for {targetProfile} at {cefrLevel} CEFR level. 
            {PromptUtilsGeneric.cefr_explanation()}
            The course focuses on the learning goal: {learningGoal}.
            Students are native speakers of {instructional_language}.
            
            The lesson details are as follows:
                {lesson_prompt}
                
            Instructions:
            - Create vocabulary multiple choice items in the following JSON format: {str(format)}. This format is called multipleChoiceItemsJsonFormat.
            
            - Create exactly {activityType.count} items.
            - Prioritize vocabulary in Key Vocabulary and Essential Phrases.
            - You can also extract other vocabulary from Source Material if more items are needed.
            - The item prompt is always a word or phrase in {target_language}.
            - There will be four options for each item.
            - The item options have similar length in characters.
            - The item options are always plausible meanings in {instructional_language}.
            - The first option is always the correct meaning.
            - The remaining options are always incorrect meanings.
                    
            Validate:
            - The response must be valid JSON matching the specified format: multipleChoiceItemsJsonFormat.
            - The first option is always the correct meaning.
            - The remaining options are always incorrect meanings.
            - The item prompt is always a word or phrase in {target_language}.
            - The item options are always plausible meanings in {instructional_language}.
            - There are exactly 4 options for each item.
            - There are exactly {activityType.count} items.
            - The item options are always in {instructional_language}.
            """.strip()
            
        DebugUtils.log_on_demand('build_prompt_generate_course_planner', prompt, toggle=False)

        return prompt
    
    @staticmethod
    def build_prompt_classroom_test_reading_comprehension(request_dto, activityType:ClassroomTestActivityDto):
        targetProfile = request_dto.ai_task_inputs['targetProfile']
        learningGoal = request_dto.ai_task_inputs['learningGoal']
        instructional_language = request_dto.course_data['instructionalLanguageName']
        target_language = request_dto.course_data['courseLanguageName']
        level = request_dto.course_data['level']
        prompt = '',
        setting = request_dto.ai_task_inputs['setting']
        keyVocabulary = request_dto.ai_task_inputs['keyVocabulary']
        essentialPhrases = request_dto.ai_task_inputs['essentialPhrases']
        grammarFocus = request_dto.ai_task_inputs['grammarFocus']
        lesson = request_dto.ai_task_inputs['lesson']
        lessonObjectives = request_dto.ai_task_inputs['lessonObjectives']
        sourceMaterial = request_dto.ai_task_inputs.get('sourceMaterial', lesson['context'])
        dialog_examples = request_dto.ai_task_inputs.get('dialog_example_result', [])
        
        level_int = int(level)
        cefr_map= PromptUtilsGeneric.get_cefr_map()
        cefrLevel = cefr_map[level_int]
        
        item_count = 3
        if level_int > 4:
            item_count = 6
        elif level_int > 2:
            item_count = 4
        
        lesson_prompt = f""" 
            LessonId: {lesson['id']}
            Title: {lesson['title']}
            Context: {lesson['context']}
            Lesson Objectives: {lessonObjectives}
            Setting: {setting}
            Key Vocabulary: {keyVocabulary}
            Essential Phrases: {essentialPhrases}
            Grammar Focus: {grammarFocus}
            Reading Passages: {[dialog['content'] for dialog in dialog_examples]}
            Source Material: {sourceMaterial}
        """
        
        format = JsonSampleClassroomTestUtils.reading_comprehension_sample()
        prompt = f"""
            Context:
            You are an expert instructional designer specializing in creating reliable, fair and valid second language evaluations.
            We are generating a test for a {target_language} language course lesson designed for {targetProfile} at {cefrLevel} CEFR level. 
            {PromptUtilsGeneric.cefr_explanation()}
            The course focuses on the learning goal: {learningGoal}.
            Students are native speakers of {instructional_language}.
            
            The lesson details are as follows:
                {lesson_prompt}
                
            Instructions:
            - Create a reading comprehension test in the following JSON format: {str(format)}. This format is called readingComprehensionTestJsonFormat.
            - The test will include one reading passage you selected and copied verbatim from Reading Passages above. 
            - Create exactly {item_count} multiple choice items.
            - Each multiple choice item asks a question about the meaning of the reading passage.
            - The question focuses on main ideas and may include low level inference.
            - The item options are always plausible answers in {target_language}.
            - The first option is always the correct answer.
            - The remaining options (aka distractors) are always incorrect but plausible answers..
                    
            Validate:
            - The response must be valid JSON matching the specified format: readingComprehensionTestJsonFormat.
            - There are exactly {item_count} items in the response.
            - The first option is always the correct meaning.
            - The remaining options are always incorrect meanings.
            - All item options are always plausible answers in {target_language}.
            - The wrong options (aka distractors) are definitely wrong answers but plausible in {target_language}.
            - The item options are always in {target_language}.
            """.strip()
            
        DebugUtils.log_on_demand('build_prompt_generate_course_planner', prompt, toggle=False)

        return prompt
    
    @staticmethod
    def build_prompt_classroom_test_sentence_listening_comprehension(request_dto, activityType:ClassroomTestActivityDto):
        targetProfile = request_dto.ai_task_inputs['targetProfile']
        learningGoal = request_dto.ai_task_inputs['learningGoal']
        instructional_language = request_dto.course_data['instructionalLanguageName']
        target_language = request_dto.course_data['courseLanguageName']
        level = request_dto.course_data['level']
        prompt = '',
        setting = request_dto.ai_task_inputs['setting']
        keyVocabulary = request_dto.ai_task_inputs['keyVocabulary']
        essentialPhrases = request_dto.ai_task_inputs['essentialPhrases']
        grammarFocus = request_dto.ai_task_inputs['grammarFocus']
        lesson = request_dto.ai_task_inputs['lesson']
        lessonObjectives = request_dto.ai_task_inputs['lessonObjectives']
        sourceMaterial = request_dto.ai_task_inputs.get('sourceMaterial', lesson['context'])
        dialog_examples = request_dto.ai_task_inputs.get('dialog_example_result', [])
        
        level_int = int(level)
        cefr_map= PromptUtilsGeneric.get_cefr_map()
        cefrLevel = cefr_map[level_int]
        
        lesson_prompt = f""" 
            LessonId: {lesson['id']}
            Title: {lesson['title']}
            Context: {lesson['context']}
            Lesson Objectives: {lessonObjectives}
            Setting: {setting}
            Key Vocabulary: {keyVocabulary}
            Essential Phrases: {essentialPhrases}
            Grammar Focus: {grammarFocus}
            Listening Passages: {[dialog['content'] for dialog in dialog_examples]}
            Source Material: {sourceMaterial}
        """
        
        format = JsonSampleClassroomTestUtils.sentence_listening_comprehension_sample()
        prompt = f"""
            Context:
            You are an expert instructional designer specializing in creating reliable, fair and valid second language evaluations.
            We are generating a test for a {target_language} language course lesson designed for {targetProfile} at {cefrLevel} CEFR level. 
            {PromptUtilsGeneric.cefr_explanation()}
            The course focuses on the learning goal: {learningGoal}.
            Students are native speakers of {instructional_language}.
            
            The lesson details are as follows:
                {lesson_prompt}
                
            Instructions:
            - Create a listening comprehension test in the following JSON format: {str(format)}. This format is called listeningComprehensionTestJsonFormat.
            - Create exactly {activityType.count} multiple choice items.
            - Each multiple choice item is a sentence in {target_language} that you selected and copied verbatim from Listening Passages above.
            - Your selected sentence should include a grammar structure  from the grammar focua
            - Your selected sentence should include at least one vocabulary from key vocabulary..
            - The item options are always plausible meanings of that sentence in {instructional_language}.
            - The first option is always the correct answer.
            - The remaining options (aka distractors) are always incorrect but plausible meanings of that sentence in {instructional_language}.
                    
            Validate:
            - The response must be valid JSON matching the specified format: listeningComprehensionTestJsonFormat.
            - There are exactly {activityType.count} items.
            - The item prompt is always a sentence in {target_language}.
            - The first option is always the correct meaning.
            - The remaining options are always incorrect meanings.
            - All item options are always plausible answers in {instructional_language}.
            - The wrong options (aka distractors) are definitely wrong answers but plausible in {instructional_language}.
            - The item options are always in {instructional_language}.
            """.strip()
            
        DebugUtils.log_on_demand('build_prompt_generate_course_planner', prompt, toggle=False)

        return prompt
    
    @staticmethod
    def build_prompt_classroom_test_grammar_multiple_choice(request_dto, activityType:ClassroomTestActivityDto):
        targetProfile = request_dto.ai_task_inputs['targetProfile']
        learningGoal = request_dto.ai_task_inputs['learningGoal']
        instructional_language = request_dto.course_data['instructionalLanguageName']
        target_language = request_dto.course_data['courseLanguageName']
        level = request_dto.course_data['level']
        prompt = '',
        setting = request_dto.ai_task_inputs['setting']
        keyVocabulary = request_dto.ai_task_inputs['keyVocabulary']
        essentialPhrases = request_dto.ai_task_inputs['essentialPhrases']
        grammarFocus = request_dto.ai_task_inputs['grammarFocus']
        lesson = request_dto.ai_task_inputs['lesson']
        lessonObjectives = request_dto.ai_task_inputs['lessonObjectives']
        sourceMaterial = request_dto.ai_task_inputs.get('sourceMaterial', lesson['context'])
        dialog_examples = request_dto.ai_task_inputs.get('dialog_example_result', [])
        
        level_int = int(level)
        cefr_map= PromptUtilsGeneric.get_cefr_map()
        cefrLevel = cefr_map[level_int]
        
        lesson_prompt = f""" 
            LessonId: {lesson['id']}
            Title: {lesson['title']}
            Context: {lesson['context']}
            Lesson Objectives: {lessonObjectives}
            Setting: {setting}
            Key Vocabulary: {keyVocabulary}
            Essential Phrases: {essentialPhrases}
            Grammar Focus: {grammarFocus}
            Sample Passages: {[dialog['content'] for dialog in dialog_examples]}
            Source Material: {sourceMaterial}
        """
        
        format = JsonSampleClassroomTestUtils.grammar_multiple_choice_sample()
        prompt = f"""
            Context:
            You are an expert instructional designer specializing in creating reliable, fair and valid second language evaluations.
            We are generating a test for a {target_language} language course lesson designed for {targetProfile} at {cefrLevel} CEFR level. 
            {PromptUtilsGeneric.cefr_explanation()}
            The course focuses on the learning goal: {learningGoal}.
            Students are native speakers of {instructional_language}.
            
            The lesson details are as follows:
                {lesson_prompt}
                
            Instructions:
            - Create a grammar multiple choice fill in the blanks test in the following JSON format: {str(format)}. This format is called grammarTestJsonFormat.
            - Create exactly {activityType.count} multiple choice items.
            - Each multiple choice prompt is a sentence in {target_language} that you selected from Sample Passages above.
            - Your selected prompt should include a grammar structure  from the grammar focus.
            - Your selected prompt should include at least one vocabulary from key vocabulary.
            - Your selected prompt will have one or two words removed and replaced with 7 underscores ("_____").
            - The removed words will may be a verb, a noun phrase, or a prepositional phrase.
            - The underscores represent the blank to be filled in by the correct option.
            - The first option is always the correct answer. It completes the blank in the sentence correctly.
            - The remaining options (aka distractors) are always grammatically wrong.
            - The remaining options (aka distractors) may be wrong part of speech, wrong word form, wrong word order etc.
                    
            Validate:
            - The response must be valid JSON matching the specified format: grammarTestJsonFormat.
            - There are exactly {activityType.count} items.
            - The item prompt is always a sentence in {target_language}.
            - The first option is always the correct meaning.
            - The remaining options are always incorrect meanings.
            - All item options are always plausible answers in {instructional_language}.
            - The wrong options (aka distractors) are definitely wrong answers but plausible in {instructional_language}.
            - The item options are always in {instructional_language}.
            """.strip()
            
        DebugUtils.log_on_demand('build_prompt_generate_course_planner', prompt, toggle=False)

        return prompt
    
    @staticmethod
    def build_prompt_classroom_test_skills_matching_terminology(request_dto, activityType:ClassroomTestActivityDto):
        targetProfile = request_dto.ai_task_inputs['targetProfile']
        learningGoal = request_dto.ai_task_inputs['learningGoal']
        instructional_language = request_dto.course_data['instructionalLanguageName']
        target_language = request_dto.course_data['courseLanguageName']
        level = request_dto.course_data['level']
        prompt = '',
        setting = request_dto.ai_task_inputs['setting']
        keyVocabulary = request_dto.ai_task_inputs['keyVocabulary']
        essentialPhrases = request_dto.ai_task_inputs['essentialPhrases']
        grammarFocus = request_dto.ai_task_inputs['grammarFocus']
        lesson = request_dto.ai_task_inputs['lesson']
        lessonObjectives = request_dto.ai_task_inputs['lessonObjectives']
        sourceMaterial = request_dto.ai_task_inputs.get('sourceMaterial', lesson['context'])
        dialog_examples = request_dto.ai_task_inputs.get('dialog_example_result', [])
        
        level_int = int(level)
        skill_map= PromptUtilsGeneric.get_skills_level_map()
        skill_level = skill_map[level_int]
        
        lesson_prompt = f""" 
            LessonId: {lesson['id']}
            Title: {lesson['title']}
            Context: {lesson['context']}
            Lesson Objectives: {lessonObjectives}
            Setting: {setting}
            Key Vocabulary: {keyVocabulary}
            Essential Phrases: {essentialPhrases}
            Grammar Focus: {grammarFocus}
            Sample Passages: {[dialog['content'] for dialog in dialog_examples]}
            Source Material: {sourceMaterial}
        """
        
        format = JsonSampleClassroomTestUtils.matching_terminology_sample()
        prompt = f"""
            Context:
            You are an expert instructional designer specializing in creating reliable, fair and valid skills course evaluations.
            We are generating a test for a {target_language} language course lesson designed for {targetProfile} at {skill_level} skill level. 
            The course focuses on the learning goal: {learningGoal}.
            Students are native speakers of {instructional_language}.
            
            The lesson details are as follows:
                {lesson_prompt}
                
            Instructions:
            - Create a matching vocabulary and/phrase test in the following JSON format: {str(format)}. This format is called matchingTerminologyTestJsonFormat.
            - Prioritize specialist terminology and phrases in Key Vocabulary and Essential Phrases.
            - Create exactly {activityType.count} items.
            - Each item contains 4 prompts in {target_language} and 4 corresponding option in {instructional_language}.
            - Maximum characters for prompt is 22
            - Maximum characters for option is 22
            - The prompt is always a word or phrase in {target_language}.
            - The option is always a word or phrase in {instructional_language}.
            - The prompt and option are always a matching pair.
            - The match is specified by the code in the prompt and option.
            """.strip()
            
        DebugUtils.log_on_demand('build_prompt_classroom_test_skills_matching_terminology', prompt, toggle=False)

        return prompt
    
    @staticmethod
    def build_prompt_classroom_test_matching_terminology(request_dto, activityType:ClassroomTestActivityDto):
        targetProfile = request_dto.ai_task_inputs['targetProfile']
        learningGoal = request_dto.ai_task_inputs['learningGoal']
        instructional_language = request_dto.course_data['instructionalLanguageName']
        target_language = request_dto.course_data['courseLanguageName']
        level = request_dto.course_data['level']
        prompt = '',
        setting = request_dto.ai_task_inputs['setting']
        keyVocabulary = request_dto.ai_task_inputs['keyVocabulary']
        essentialPhrases = request_dto.ai_task_inputs['essentialPhrases']
        grammarFocus = request_dto.ai_task_inputs['grammarFocus']
        lesson = request_dto.ai_task_inputs['lesson']
        lessonObjectives = request_dto.ai_task_inputs['lessonObjectives']
        sourceMaterial = request_dto.ai_task_inputs.get('sourceMaterial', lesson['context'])
        dialog_examples = request_dto.ai_task_inputs.get('dialog_example_result', [])
        
        level_int = int(level)
        cefr_map= PromptUtilsGeneric.get_cefr_map()
        cefrLevel = cefr_map[level_int]
        
        lesson_prompt = f""" 
            LessonId: {lesson['id']}
            Title: {lesson['title']}
            Context: {lesson['context']}
            Lesson Objectives: {lessonObjectives}
            Setting: {setting}
            Key Vocabulary: {keyVocabulary}
            Essential Phrases: {essentialPhrases}
            Grammar Focus: {grammarFocus}
            Sample Passages: {[dialog['content'] for dialog in dialog_examples]}
            Source Material: {sourceMaterial}
        """
        
        format = JsonSampleClassroomTestUtils.matching_terminology_sample()
        prompt = f"""
            Context:
            You are an expert instructional designer specializing in creating reliable, fair and valid second language evaluations.
            We are generating a test for a {target_language} language course lesson designed for {targetProfile} at {cefrLevel} CEFR level. 
            {PromptUtilsGeneric.cefr_explanation()}
            The course focuses on the learning goal: {learningGoal}.
            Students are native speakers of {instructional_language}.
            
            The lesson details are as follows:
                {lesson_prompt}
                
            Instructions:
            - Create a matching vocabulary and/phrase test in the following JSON format: {str(format)}. This format is called matchingTerminologyTestJsonFormat.
            - Prioritize vocabulary and phrases in Key Vocabulary and Essential Phrases.
            - Create exactly {activityType.count} items.
            - Each item contains 4 prompts in {target_language} and 4 corresponding option in {instructional_language}.
            - The prompt is always a word or phrase in {target_language}.
            - The option is always a word or phrase in {instructional_language}.
            - The prompt and option are always a matching pair.
            - Maximum characters for prompt is 22
            - Maximum characters for option is 22
            - The match is specified by the code in the prompt and option.
            """.strip()
            
        DebugUtils.log_on_demand('build_prompt_classroom_test_skills_matching_terminology', prompt, toggle=False)

        return prompt
    
    @staticmethod
    def build_prompt_classroom_test_written_short_answer(request_dto, activityType:ClassroomTestActivityDto):
        targetProfile = request_dto.ai_task_inputs['targetProfile']
        learningGoal = request_dto.ai_task_inputs['learningGoal']
        instructional_language = request_dto.course_data['instructionalLanguageName']
        target_language = request_dto.course_data['courseLanguageName']
        level = request_dto.course_data['level']
        prompt = '',
        setting = request_dto.ai_task_inputs['setting']
        keyVocabulary = request_dto.ai_task_inputs['keyVocabulary']
        essentialPhrases = request_dto.ai_task_inputs['essentialPhrases']
        grammarFocus = request_dto.ai_task_inputs['grammarFocus']
        lesson = request_dto.ai_task_inputs['lesson']
        lessonObjectives = request_dto.ai_task_inputs['lessonObjectives']
        sourceMaterial = request_dto.ai_task_inputs.get('sourceMaterial', lesson['context'])
        dialog_examples = request_dto.ai_task_inputs.get('dialog_example_result', [])
        
        level_int = int(level)
        cefr_map= PromptUtilsGeneric.get_cefr_map()
        cefrLevel = cefr_map[level_int]
        
        lesson_prompt = f""" 
            LessonId: {lesson['id']}
            Title: {lesson['title']}
            Context: {lesson['context']}
            Lesson Objectives: {lessonObjectives}
            Setting: {setting}
            Key Vocabulary: {keyVocabulary}
            Essential Phrases: {essentialPhrases}
            Grammar Focus: {grammarFocus}
            Sample Passages: {[dialog['content'] for dialog in dialog_examples]}
            Source Material: {sourceMaterial}
        """
        
        format = JsonSampleClassroomTestUtils.written_short_answer_sample()
        prompt = f"""
            Context:
            You are an expert instructional designer specializing in creating reliable, fair and valid second language evaluations.
            We are generating a test for a {target_language} language course lesson designed for {targetProfile} at {cefrLevel} CEFR level. 
            {PromptUtilsGeneric.cefr_explanation()}
            The course focuses on the learning goal: {learningGoal}.
            Students are native speakers of {instructional_language}.
            
            The lesson details are as follows:
                {lesson_prompt}
                
            Instructions:
            - Create a written short answer test following JSON format: {str(format)}. This format is called shortAnswerJsonFormat.
            - Create exactly {activityType.count} items.
            - Each prompt is a question in {target_language} .
            - Your selected prompt should elicit a one or two sentence answer that uses a grammar structure from the grammar focus of the lesson..
            - Your selected prompt should include at least one vocabulary from key vocabulary.
                    
            Validate:
            - Your response must be valid JSON matching the specified format: shortAnswerJsonFormat.
            - There are exactly {activityType.count} items.
            - The item prompt is always a question in {target_language}.
            """.strip()
            
        DebugUtils.log_on_demand('build_prompt_generate_course_planner', prompt, toggle=False)

        return prompt
    
    