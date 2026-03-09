from apps.ai.api.dtos.request_data_dto import RequestDataDto
from apps.ai.utils.debug_utils import DebugUtils
from apps.ai.utils.json_sample_utils import JsonSampleUtils

from apps.ai.prompts.prompt_utils_generic import PromptUtilsGeneric

class PromptUtilsSkillsDrills:

        
    @staticmethod
    def generate_assistant_prompt(target_language, instructional_language, level, prompt):
        if level:
            return PromptUtilsGeneric.generate_assistant_prompt_with_level(target_language, instructional_language, level, prompt)
        else:
            return PromptUtilsGeneric.generate_assistant_prompt_without_level(target_language, instructional_language, prompt)
    
    @staticmethod
    def build_prompt_generate_vocab(request_dto: RequestDataDto):

        level = int(request_dto.course_data['level'])
        level_map = PromptUtilsGeneric.get_skills_level_map()
        skill_level = level_map[level]
        
        target_language = request_dto.course_data['courseLanguageName']
        
        word_count = 1
        
        _prompt = f"""
             Context:
             You are an expert who is training adult students about {request_dto.course_data.get('courseDescription', 'a specialist subject')} 
             The students are at level {skill_level} in this topic.
             Studentsare native speakers of {target_language}.
             You will identify specialist terminology that is seldom used outside this topic.
        
             Source Material:
             Here is a collection of text from the lesson content: {request_dto.ai_task_inputs['raw_text']}
             We will call it TerminologyForLearning. 
             
             Response Format:
             Here is the example response format you will use is : {JsonSampleUtils.vocab_format_sample()}. 
             We will call this format TerminologyResponseFormat. It provides the format for the response but NOT the values.
             TerminologyResponseFormat has one key named 'vocabulary'. The value for 'vocabulary' is a list
             The 'value' field represents a specialist term in {target_language}.
             The value field must be a verbatim word found in TextForLearning. 
             The 'explanation' explains the meaning of the term in 150 characters or fewer.

             Instructions:
             Step 1: Select up to {word_count}   specialist term or short phrase from TextForLearning. 
             Then create a set()  of these  {target_language} specialist terms. We will call this set() TerminologyForLearning.
             Step 2: The term will be the `value` field in TerminologyResponseFormat.
             Step 2: Provide an explanation for each term in {target_language}.
             Step 3: Return a list in TerminologyResponseFormat. TerminologyResponseFormat includes explanation, value, index, and frequency fields
             Only return the list in  TerminologyResponseFormat . Do not include any additional  data. It must be json format.
             
             Verification: Before submitting your response, verify that:
             - All  `value` fields of TerminologyResponseFormat are in {target_language} 
             - All terminology `value` fields must be words found in TextForLearning.
             - All terminology values are from TextForLearning.
             - The output is json format and follows the TerminologyResponseFormat specified here.
             - The terminology value is seldom used outside this topic. It is a specialist term.
             - the terminology value is NOT copied from TerminologyResponseFormat
        """

        DebugUtils.log_on_demand('prompt_generate_vocab', _prompt, toggle=False)
        return _prompt
    
   
        
    

    
        
    # PromptUtilsDrills.build_prompt_for_true_false
    # From PromptUtils
    def build_prompt_for_true_false(request_dto, target_language, instructional_language, level):
        
        item_count = request_dto.ai_task_inputs.get('item_count', 3)
        
        level_map = PromptUtilsGeneric.get_skills_level_map()
        skill_level = level_map[level]

        format = JsonSampleUtils.true_false_sample()
        
        prompt = f""" 
            Context:
            You are an expert who is training adult students on this topic: {request_dto.course_data.get('courseDescription', 'a specialist subject')} 
            The students are at level {skill_level} in this topic.
            Students are native speakers of {target_language}.
            You will generate a set of true false questions based on the lesson content.
            
            Source Material:
            The True False questions' content will be based on a random selection of these specialist words and phrases: {request_dto.ai_task_inputs['vocabularies_for_generation']}. 

            Instructions:
            Generate {item_count} true false items with the following format: {str(format)}. This format is called drillJsonFormat
            The question provides a definition of a word or phrase in {target_language} given in LessonContent or provides an incorrect wrong defeinition that is nonetheless similar in meaning and plausible. 
            The question is no more than 120 characters long.
            
            Response Format:
            In the data field, it contains drill's items following the given drillJsonFormat.
            The correctIndex of each item will be the correct answer. 0 is false and 1 is true. It's outside the jsonData field.
            For each item in data, the jsonData.explanation field will be the explanation of the correct answer. The explanation is in {target_language}
            Each item in data also has a data field. This field is the question. The data field should be no more than 120 characters long
            The explanation field will be the explanation of the correct answer. The explanation is in {target_language}
            The correct field will be the correct answer, and it should be 'true' or 'false' as boolean."""
        
        return prompt
    
    # PromptUtilsDrills.build_prompt_for_true_false_dialog
    # From PromptUtils
    def build_prompt_for_true_false_dialog(request_dto, target_language, instructional_language, level):
        
        item_count = request_dto.ai_task_inputs.get('item_count', 3)
        
        level_map = PromptUtilsGeneric.get_skills_level_map()
        skill_level = level_map[level]

        format = JsonSampleUtils.true_false_dialog_sample()
        
        prompt = f""" 
            Context:
            You are an expert who is training adult students on this topic: {request_dto.course_data.get('courseDescription', 'a specialist subject')} 
            The students are at level {skill_level} in this topic.
            Students are native speakers of {target_language}.
            You will generate a set of true false questions based on the lesson content.
            
            Source Material:
            The True False questions' content will be based core concepts in this transcript: {request_dto.ai_task_inputs['dialog_lines_for_generation']}. 

            Instructions:
            Generate {item_count} true false items with the following format: {str(format)}. This format is called drillJsonFormat
            The question either states a fact in {target_language} given in LessonContent or provides an incorrect statement that is nonetheless similar to a fact in LessonContent. 
            The question is no more than 120 characters long.
            
            Response Format:
            In the data field, it contains drill's items following the given drillJsonFormat.
            The correctIndex of each item will be the correct answer. 0 is false and 1 is true. It's outside the jsonData field.
            For each item in data, the jsonData.explanation field will be the explanation of the correct answer. The explanation is in {target_language}
            Each item in data also has a data field. This field is the question. The data field should be no more than 120 characters long
            The explanation field will be the explanation of the correct answer. The explanation is in {target_language}
            The correct field will be the correct answer, and it should be 'true' or 'false' as boolean."""
        
        return prompt
            
        
    def build_prompt_for_flashcard_knowledge(request_dto, target_language, instructional_language, level):

        # Determine set and item counts based on level
        item_count = request_dto.ai_task_inputs.get('item_count', 3)
        level_map = PromptUtilsGeneric.get_skills_level_map()
        skill_level = level_map[level]

        prompt = f"""
        ### Context
            You are an expert who is training adult students on this topic:  {request_dto.course_data.get('courseDescription', 'a specialist subject')} 
            The students are at level {skill_level} in this topic.
            Students are native speakers of {target_language}.
            You will create a series of syntax flashcards . 
            These flashcards will help learners learn new facts from a skills lesson**.

            ### Steps

            #### Step 1: Select Facts
            - Base the flashcards on the following LessonContent: {request_dto.ai_task_inputs['dialog_lines_for_generation']}
            - Choose {item_count} relevant facts given in the LessonContent. We will call this list FactsForLearning.
            - These are facts that {skill_level} level students should learn.

            #### Step 2: Generate Question Answer pairs
            For the chosen FactsForLearning:
            - Create **{item_count} Question Answer pairs**.
            - The question should be no more than 120 characters long.
            - The answer should be no more than 120 characters long.
            - The question and answer should be in {target_language}.
            - The question is about a fact given in FactsForLearning.
            - The answer is a correct response to the question.
            
            """
            


        prompt +=    f"""
            Provide your response in the following format: {JsonSampleUtils.flashcard_item_sample()}
    \
            #### Step 3: Format the Output
            - Combine all flashcards into a JSON object:  
            `{JsonSampleUtils.flashcard_set_sample()}`

            - **jsonFlashcardSetFormat** includes:
            - An instruction in **{instructional_language}** . Maximum 100 characters.
            - The questionis in data[0]
            - The answer is in data[1]

            ### Expected JSON Output Example
            ```json
            {{
            "instruction": "Instruction in {target_language}.",
            "data": [
                {{
                "index": 0,
                "data": ["question1", "answer1"],
                "jsonData": {{"mediaData": {{}}}}
                }},
                {{
                "index": 1,
                "data": ["question2", "answer2"],
                "jsonData": {{"mediaData": {{}}}}
                }}
                // ... Additional blocks for other flashcards ...
            ]
            }}
            
            """
        
        return prompt
    
    def build_prompt_for_spoken_expected_answer(request_dto, target_language, instructional_language, level):
        level_map = PromptUtilsGeneric.get_skills_level_map()
        skill_level = level_map[level]
        item_count = request_dto.ai_task_inputs.get('item_count', 3)

        prompt = f"""
        You are an expert who is training adult students on this topic:  {request_dto.course_data.get('courseDescription', 'a specialist subject')} 
        The students are at  {skill_level} in this topic.
        Students are native speakers of {target_language}.
        You will create a series of {item_count} questions.
        
        Source Material:
        You will create questions about the knowledge presented in the following LessonContent: {request_dto.ai_task_inputs['dialog_lines_for_generation']}
        
        Instructions:
        
        The question should be in {target_language}. Every item must be a question in {target_language} using where, what, why, how, or when question forms.
        
        The instruction field must be in {target_language}. Instruction should tell users to listen and then use their microphone to answer. Maximum 100 characters.
        
        Response Format:
        Return the results in json format: {JsonSampleUtils.spoken_expected_answer_set_sample()}. This format is called jsonSpokenAnswerSetFormat.
        Each question is stored as a block in jsonSpokenAnswerSetFormat.data
        Each block of jsonSpokenAnswerSetFormat.data is in this format: {JsonSampleUtils.spoken_expected_answer_set_sample()}. This format is called jsonSpokenAnswerItemFormat.
        jsonSpokenAnswerItemFormat represents one question item. 
        The answer is in the jsonData.answer field. The answer can be a few acceptable key words representing possible correct answers to the question
        
        There is a single 1 jsonSpokenAnswerSetFormat. All jsonSpokenAnswerItemFormat blocks are in one jsonSpokenAnswerSetFormat.data array
        Each question item of jsonSpokenAnswerItemFormat has an incrementing index
        
        ***Verify your response before returning***
        The question must be in {target_language}. Every question uses third person pronouns or nouns (i.e., NOT you, or we or I).
        The answer must be in {target_language}. The answer can be one or two key words. It is not a sentence.
        The instruction field should be in {target_language}. Instruction should tell users to answer questions about the visual story using their microphone. Maximum 100 characters.
        Each question is stored as a block in jsonSpokenAnswerSetFormat.data
        Each block of jsonSpokenAnswerSetFormat.data is in this format: {JsonSampleUtils.spoken_expected_answer_set_sample()}. This format is called jsonSpokenAnswerItemFormat.
        jsonSpokenAnswerItemFormat represents one question item
        There is a single 1 jsonSpokenAnswerSetFormat. All jsonSpokenAnswerItemFormat blocks are in one jsonSpokenAnswerSetFormat.data array
        Each question item of jsonSpokenAnswerItemFormat has an incrementing index
        """
        
        return prompt
    
    def build_prompt_for_spoken_answer_warmup(request_dto, target_language, instructional_language, level):
        level_map = PromptUtilsGeneric.get_skills_level_map()
        skill_level = level_map[level]
        item_count = request_dto.ai_task_inputs.get('item_count', 3)

        prompt = f""" 
        You are an expert who is training adult students on this topic:  {request_dto.course_data.get('courseDescription', 'a specialist subject')} 
        We want to warm up the students with a few questions to get them ready a reading passage.
        The students are at  {skill_level} in this topic.
        Students are native speakers of {target_language}.
        You will create a series of {item_count} questions.
        
        Source Material:
        You will create easy questions about opinions and beliefs related to the following LessonContent: {request_dto.ai_task_inputs['dialog_lines_for_generation']}
        
        Instructions:
        
        The question should be in {target_language}. 
        Every item must be a question in {target_language} using where, what, why, how, or when question forms.
        
        The instruction field must be in {target_language}. 
        Instruction should tell users to listen and then use their microphone to answer. Maximum 100 characters.
        
        Response Format:
        Return the results in json format: {JsonSampleUtils.spoken_answer_set_sample()}. This format is called jsonSpokenAnswerSetFormat.
        Each question is stored as a block in jsonSpokenAnswerSetFormat.data
        Each block of jsonSpokenAnswerSetFormat.data is in this format: {JsonSampleUtils.spoken_answer_item_sample()}. This format is called jsonSpokenAnswerItemFormat.
        jsonSpokenAnswerItemFormat represents one question item
        There is a single 1 jsonSpokenAnswerSetFormat. All jsonSpokenAnswerItemFormat blocks are in one jsonSpokenAnswerSetFormat.data array
        Each question item of jsonSpokenAnswerItemFormat has an incrementing index"""

        
        return prompt
    
    
    
    @staticmethod
    def build_prompt_for_multiple_choices(request_dto: RequestDataDto, target_language, instructional_language, level):


        format = JsonSampleUtils.multiple_choice_sample()
        item_count = request_dto.ai_task_inputs.get('item_count', 6)
        level_map = PromptUtilsGeneric.get_skills_level_map()
        skill_level = level_map[level]
        
        prompt = f"""
            Context:

            You are an expert who is training adult students on this topic:  {request_dto.course_data.get('courseDescription', 'a specialist subject')} 
            The students are at {skill_level} in this topic.
            Students are native speakers of {target_language}.
            We are creating  multiple choice quiz for a skills lesson. 
            
            Source Material:
            The multiple choice quiz is based on the following LessonContent: {request_dto.ai_task_inputs['vocabularies_for_generation']}.
            This list is called LessonContent.

            
            Instructions:
            - Generate a multiple choice quiz with the following format: {str(format)}. This format is called drillJsonFormat
            - The quiz has {item_count} questions.
            - The question field must be in {target_language}.
            - The answers field must be in {target_language}.
            - The question field asks a question about a term in LessonContent.
            - The four options in the answers fieldprovide four possible short phrases in {target_language} that answer the question.
            - The first option is always the correct explanation of the question.
            - The remaining options are incorrect explanations of the question.
            - The remaining options have roughly the same word count as the corect answer.
            - In the jsonData.answers array, each string will be fewer than 140 characters.

            Validate:
            - Your response is in drillJsonFormat.
            - Your response is valid JSON only.
            - There should be at least 4 options in the answers field.
            - answer[0] is the correct answer.
            - in the jsonData.answers[0] is the correct answer.
            - The correctAnswer field will be the correct answer and it should match the first option in the answers field.
            - The question field must be in {target_language}.
            - The answers field must be in {target_language}.
            
            - The questions are about terms or short phrases from LessonContent list.
            """.strip()

        DebugUtils.log_on_demand('build_prompt_for_multiple_choices', prompt, toggle=False)
        
        return prompt
    
    
    @staticmethod
    def build_prompt_for_multiple_choices_dialog(request_dto: RequestDataDto, target_language, instructional_language, level):


        format = JsonSampleUtils.multiple_choice_sample()
        item_count = request_dto.ai_task_inputs.get('item_count', 3)
        level_map = PromptUtilsGeneric.get_skills_level_map()
        skill_level = level_map[level]
        
        content = request_dto.ai_task_inputs['dialog_lines_for_generation']
        content = content.replace('MALE_1', 'the man').replace('FEMALE_1', 'the woman')
        prompt = f"""
            Context:

            You are an expert who is training adult students on this topic:  {request_dto.course_data.get('courseDescription', 'a specialist subject')} 
            The students are at {skill_level} in this topic.
            Students are native speakers of {target_language}.
            We are creating  multiple choice quiz for a skills lesson. 
            
            Source Material:
            The multiple choice quiz is based on the following LessonContent: {content}.
            This list is called LessonContent.

            
            Instructions:
            - Generate a multiple choice quiz with the following format: {str(format)}. This format is called drillJsonFormat
            - The quiz has {item_count} questions.
            - The question field must be in {target_language}.
            - The answers field must be in {target_language}.
            - The question field asks a question about a fact or concept in LessonContent.
            - The four options in the answers field provide four possible and plausible answers in {target_language} that answer the question.
            - The first option is always the correct explanation of the question.
            - The remaining options are incorrect explanations of the question.
            - The incorrect options are wrong, but plausible. They use related words and phrases from the content.
            - The question field should be no more than 120 characters.
            - In the jsonData.answers array, each string will be fewer than 140 characters.

            Validate:
            - Your response is in drillJsonFormat.
            - Your response is valid JSON only.
            - There should be at least 4 options in the answers field.
            - answer[0] is the correct answer.
            - in the jsonData.answers[0] is the correct answer.
            - The correctAnswer field will be the correct answer and it should match the first option in the answers field.
            - The question field must be in {target_language}.
            - The answers field must be in {target_language}.
            - The answers are plausible. They use related words and phrases from the content.
            - The questions are about facts or concepts from LessonContent list.
            - The question field should be no more than 120 characters and answers no more than 140 characters.

            """.strip()

        DebugUtils.log_on_demand('build_prompt_for_multiple_choices', prompt, toggle=False)
        
        return prompt
    
    
    

    
    @staticmethod
    def build_prompt_for_practice_what_you_know(request_dto: RequestDataDto, target_language, instructional_language, level):


        format = JsonSampleUtils.practice_what_you_know_sample()
        item_count = request_dto.ai_task_inputs.get('item_count', 3)
        level_map = PromptUtilsGeneric.get_skills_level_map()
        skill_level = level_map[level]
        timing = 60000
        if int(level) > 3:
            timing = 120000
        elif int(level) > 4:
            timing = 180000
        content = request_dto.ai_task_inputs['dialog_lines_for_generation']
        content = content.replace('MALE_1', 'the man').replace('FEMALE_1', 'the woman')
        prompt = f"""
            Context:

            You are an expert who is training adult students on this topic:  {request_dto.course_data.get('courseDescription', 'a specialist subject')} 
            The students are at {skill_level} in this topic.
            Students are native speakers of {target_language}.
            We are creating questions that require an in depth spoken answer.
            
            Source Material:
            The questions are based on the following LessonContent: {content}.
            
            Instructions:
            - Generate items with the following format: {str(format)}. This format is called practiceWhatYouKnowFormat
            - You will create {item_count} questions.
            - The jsonData.question field must be in {target_language}.
            - The jsonData.suggestions array must be in {target_language}. The suggestions are a list of 2 or 3 prompts to help the student provide relevant answers.
            - The question field asks a question about a concept or principle in LessonContent.
            - The instruction and jsonData.instruction fields must be in {target_language}. The instruction tells the student to answer the question using their microphone. Maximum 100 characters.
            - The jsonData.suggestionTitle simply says "You may talk about:" in {target_language}.
            - The jsonData.timing field is always {timing} milliseconds.

            Validate:
            - Your response is in drillJsonFormat.
            - Your response is valid JSON only.
            - All fields are in {target_language}.
            """.strip()

        DebugUtils.log_on_demand('build_prompt_for_practice_what_you_know', prompt, toggle=False)
        
        return prompt  
    

