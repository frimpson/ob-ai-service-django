from apps.ai.api.dtos.request_data_dto import RequestDataDto
from apps.ai.utils.debug_utils import DebugUtils
from apps.ai.utils.json_sample_utils import JsonSampleUtils
from apps.ai.prompts.prompt_utils_generic import PromptUtilsGeneric


class PromptUtilsTests:

        

    
    @staticmethod
    def generate_assistant_prompt_for_placement(target_language, instructional_language, context):
        _instructions = f"\nYou are a psychometrician and assessment test developer for {target_language} language as a second language. Build a placement test to determine the students level of competence in {target_language}\n" 
        _instructions += "Definition: 'Prompt' means the multiple choice question. 'Option' means one of the possible multiple choice answers"
        _instructions += "You follow these rules: "
        _instructions += """Rule 1: Clarity in the Prompt: Ensure the question (prompt) is clear and unambiguous. The prompt should be concise.
                Rule 2: Plausible Options: Provide distractors (incorrect options) that are plausible.
                Rule 3: Options should have the same word count as the correct answer.
                Rule 4: Single Correct Answer: Each question should have one and only one correct answer.
                Rule 5: Balanced Option Lengths: Ensure that all options have equal word count."""
                
        _instructions +=  " Your assessments  divide users into 5 levels. These levels will be based on levels A1 to C1 of the CEFR scale ( A1, A2, B1, B2, C1). Do not assess level  C2 " 
        _instructions +=  " The assessment will include a series of multiple choice items, Each item has a text prompt with four multiple choice options\n" 
        _instructions += f" For CEFR B2 and above, focus on vocabulary in the following context: {context}. Syntax should be appropriate to the CEFR level\n" 
        _instructions += f" Items can test vocabulary, syntax or semantics\n" 
       

        DebugUtils.log_on_demand(" the_sys_prompt",  _instructions, toggle=False )
        return _instructions
    
    
    
    
    @staticmethod
    def build_prompt_for_reading_placement(dto: RequestDataDto, cefr_exemplars):        
        target_language = dto.course_data['courseLanguageName']
            
        prompt = f"""You are creating a {target_language} language placement test using 36 CEFR-aligned exemplar sentences.

        Reference sentences:
        {cefr_exemplars}

        Test Creation Requirements:
        1. Convert each exemplar sentence into a fill-in-the-blank multiple choice question
        2. Create exactly 4 options for each question
        3. In each exemplar sentence, a verb phrase or prepositional phrase will be removed to create a blank
        4. All content must be in {target_language}
        5. There will be exactly 36 questions in the test. 6 questions for each CEFR level.

        Option Requirements:
        1. Correct Answer (First Option):
        - Must be the exact words removed from the original sentence
        - Must be grammatically correct and meaningful in context

        2. Incorrect Answers (Other Options):
        - Must use real, correctly spelled {target_language} words
        - Must be grammatically wrong in the sentence context
        - Must represent different types of errors (e.g., tense, word order, agreement)
        - Must maintain the CEFR level of the original sentence
        - Must have roughly the same word count as the correct answer

        3. All options must be:
        - Unique within each question
        - Under 140 characters in length
        - At the same CEFR level as the question

        Output Format:
        - Return valid JSON matching this structure: {JsonSampleUtils.placement_test_sample()}
        - The correct answer must always be the first option (index 0)
        - All text fields including title and instructions must be in {target_language}
        - Include no comments or additional data outside the JSON structure

        Key JSON Requirements:
        - jsonData.answers: Array of 4 unique options
        - jsonData.correctAnswer: Must match answers[0]
        - jsonData.correctIndex: Always 0
        - Total of 36 questions in the test
        
        Validate:
        - There are 36 questions in the test
        - Each question has exactly 4 options
        - The correct option is always the first option
        - Wrong three options are all grammatically wrong.
        - The JSON output is valid and follows the specified format
        
        """

        DebugUtils.log_on_demand('build_prompt_for_reading_placement', prompt, toggle=False)
        return prompt
    
    
    
    
        
    @staticmethod
    def _placement_test_structure(dto: RequestDataDto):
        target_language = dto.course_data['courseLanguageName']

        prompt = f"""For each item in the jsonData field there is a prompt and four options. Only one option can be correct. 
        in the jsonData.answers array, each string will be fewer than 140 characters. 
        The correctAnswer field will be the correct answer and it should match the first option from the answers array. 
        hence correctAnswer == answers[0]. The correctIndex field is always 0. 
        All json values, including title and instruction must be in {target_language}"""

        
        return prompt

    

    @staticmethod
    def build_prompt_for_listening_placement(dto: RequestDataDto, cefr_exemplars: str):
        target_language = dto.course_data['courseLanguageName']


        prompt = f"""
        
        ##Context:
        This is a list of 36 statements by CEFR level: {str(cefr_exemplars.get('cefr_levels'))}. This list is called cefrSentenceList.
        
        Convert all 36 sentences into placement test items.  
        Each prompt is a statement in {target_language}.
        The student must select the only question that is answered by the prompt.
        All other prompts will not elicit the prompt statement as a response.
        
        For Example:
        I had eggs for breakfast.
        
        What did you have for breakfast?
        Where did you eat breakfast?
        What time did you eat eggs?
        How many eggs did you eat?  
        
        ##Guidelines:
        Follow these guidelines for developing a second language placement test in {target_language}.
        Rule 1: You are assessing second language ability in {target_language}.
        Rule 2: All values in the JSON output must be in {target_language}.
        Rule 3: All item options must be relevant to the item prompt.
        Rule 4: Only one option can be correct.
        Rule 5: The correct option is always the first option.
        Rule 6: Each option in the test must be unique. Do not repeat options.
        
        ##Instructions for Item Creation:
        Convert each statement of cefrSentenceList into a multiple choice item.
        - Each sentence will be a multiple choice prompt. 
        - The prompt is the statement from cefrSentenceList.
        - You will create four options. Options are at the same CEFR level as the prompt.
        - Each option must be a question that uses a question word such as how, what, when, where in {target_language}.
        - The prompt is a response to one of the options. The other options are questions that could not be answered with the prompt sentence.
        - All wrong options should include a noun and verb from the prompt sentence.
        - All wrong options must be at the same difficulty level as the prompt.
        - All options must have the same word count as the correct answer.
        - Each option will be grammatically correct.
        - The title references the theme of the test content
        
        

        
        ##Output Data:
        Generate a placement test with the following format: {JsonSampleUtils._placement_test_sample_listening()}. This format is called placementJsonFormat" 

        For each item in the jsonData field there is a prompt and four options. Only one option can be correct. 
        in the jsonData.answers array, each string will be fewer than 140 characters. 
        The correctAnswer field will be the correct answer and it should match the first option from the answers array. 
        hence correctAnswer == answers[0]. The correctIndex field is always 0. 
        All json values, including title and instruction must be in {target_language}
        
        ###Validate
        - There are 36 questions in the test.
        - The correctAnswer field  matches the first option from the answers array. correctAnswer == answers[0]
        - The correct option (i.e., correctAnswer) is a question that is answered by the prompt.
        - The wrong options are questions that cannot be answered by the prompt.
        - Wrong options include words from the prompt.
        - There are 6 items for each CEFR level.
        - Each prompt is a statement. 
        - Each prompt is the correct answer to the first option.
        - Each option is a question


        Return the multiple choice test in placementJsonFormat. Do not return any additional data.Do not include comments. Return only valid json
        
        """
        
        DebugUtils.log_on_demand('build_prompt_for_listening_placement', prompt, toggle=False)

        return prompt
    
    @staticmethod
    def build_prompt_for_grammar_multiple_choices(request_dto: RequestDataDto, target_language, instructional_language, level):
  
        cefr_map = PromptUtilsGeneric.get_cefr_map()
        level_int = int(level)
        cefr_level = cefr_map[level_int]
        format = JsonSampleUtils.multiple_choice_sample()
        item_count = request_dto.ai_task_inputs.get('item_count', 3)
        
        prompt = f"""
            ##Context:
            We are testing the grammar of second language learners of {target_language} at CEFR level {cefr_level}.
            {PromptUtilsGeneric.cefr_explanation()}
            We are creating a fill in the blanks grammar multiple choice quiz. 
            
            ##Source Content:
            - The multiple choice quiz is based on the following content: {request_dto.ai_task_inputs['dialog_lines_for_generation']}.
            

            
            ##Instructions:
            ###Step 1: Select Syntax Structures
            - Select {item_count} syntax structures from the content that represent CEFR level {level} difficulty in {target_language}.
            - Create {item_count} sentences using the syntax structures and similar vocabulary.
            
            ###Step 2: Create Questions
            - Remove a minimum of 2 consecutive words and a maximum of 3 consecutive words from each sentence you created and replace with three underscores per word ("___").
            - This will be the question/prompt of the multiple choice item.
            - The question/prompt should be in {target_language}.
            
            ###Step 3: Generate Options
            - The answers/options should be in {target_language}.
            - The four options provide four possible short phrases to fill in the blank.
            - The first option is always the correct phrase.
            - The three wrong options must be **grammatically** wrong if used to fill the blank.
            
            ###Step 4: Output Format:
            - Generate a multiple choice quiz with the following format: {str(format)}. This format is called drillJsonFormat
            - Your response is in drillJsonFormat.
            - Your response is valid JSON only.
            - There should be at least 4 options in the answers field.
            - answer[0] is the correct answer.
            - jsonData.answers[0] is the correct answer.
            - The correctAnswer field will be the correct answer and it should match the first option in the answers field.
            - The questions are about words or short phrases from VocabularySecondLanguageLearning list.
            
            ###Validation:
            - There are {item_count} items in the drillJsonFormat.
            - Each item has exactly 4 options.
            - Each item is unique.
            - Only the first option is correct.
            - The remaining options, aka distractors, must be grammatically wrong in {target_language}. That is, the sentence will be grammatically wrong if the option were used to complete the blank. Distractors must use wrong word order, word form, word verb form, etc.
            """.strip()

        DebugUtils.log_on_demand('build_prompt_for_multiple_choices', prompt, toggle=False)
        
        return prompt
    
    @staticmethod
    def calculate_test_passage_word_count(level: int, number_of_items: int, proportion_of_items: float):
        total_items_in_activity = max(1, int(number_of_items * proportion_of_items))
        if level in [1, 2]:
            return number_of_items * 20
        elif level == 3:
            return number_of_items * 35
        else:
            return number_of_items * 50
        
        
    @staticmethod
    def build_prompt_for_dialog_listening_test_multiple_choice(request_dto: RequestDataDto, target_language, instructional_language, level):
        cefr_map = PromptUtilsGeneric.get_cefr_map()
        number_of_items = request_dto.ai_task_inputs.get('number_of_items', 25)
        level = int(level)
        if level in [1, 2]:
            item_count = 3
        elif level == 3:
            item_count = 5
        else:
            item_count = 7
        
        
        prompt = f"""
            **Task Overview**
                You are testing second language learners of {target_language} at CEFR level {cefr_map[level]}.
                Generate { item_count} multiple-choice comprehension questions about the dialog provided below.


                **Source Dialog**
                Dialog: {request_dto.ai_task_inputs['dialog_lines_for_generation']}

                **Generation Rules**

                1. Pattern Selection
                - Total questions: { item_count}
                - Each question has four options
                - The first option is always the correct answer

                2. Question Generation
                - generate { item_count} comprehension questions about the dialog.
                - Questions target understanding of {target_language} at CEFR level {cefr_map[level]}


                3. Answer Options
                - 4 options per question in {target_language}
                - Options test understanding of {target_language} at CEFR level {cefr_map[level]}
                - Option 1: Correct answer
                - Options 2-4: Incorrect answers that:
                * have the same word count as the correct answer.
                * Differ by 1-2 words from correct answer
                * Remain grammatically correct

                - **Total Items:** You will create **{item_count}** multiple-choice questions

                4. **Validate:**
                - Each question has exactly 4 options.
                - Each question is unique.
                - Each option is unique and grammatically correct.
                - The first option is always a correct answer to the question about the dialog.
                - The remaining options are incorrect.
                - There is a total of {item_count} items.
                - The wrong options (i.e., distractors) are roughly the same word count as the correct answer.
                
                5. **Formatting the Output:**
                - Return the results in JSON format adhering to the `jsonMultipleChoiceSetFormat`.
                - **Structure:**
                    - `jsonData.answers`: Each string should be fewer than 180 characters.
                    - `correctAnswer`: Must match one of the options and always be the first option (index 0).
                    - `correctIndex`: Always set to 0.
                    - `instruction`: Written in {instructional_language}, guiding users to listen and select the best answer.
                    - Each multiple-choice item is a block within `jsonMultipleChoiceSetFormat.data`, following the `jsonMultipleChoiceItemFormat`.
                    - Assign an incrementing index to each multiple-choice item.

            **Example Format:**
            {JsonSampleUtils.multiple_choice_set_sample()}

            **Sample Multiple Choice Item:**
            {JsonSampleUtils.multiple_choice_item_sample()}
        """

        DebugUtils.log_on_demand('build_prompt_for_listening_multiple_choice', prompt, toggle=False)
        return prompt