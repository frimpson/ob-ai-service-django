from apps.ai.api.dtos.request_data_dto import RequestDataDto
from apps.ai.utils.debug_utils import DebugUtils
from apps.ai.utils.json_sample_utils import JsonSampleUtils

from apps.ai.prompts.prompt_utils_generic import PromptUtilsGeneric

class PromptUtilsDrills:
    
    @staticmethod
    def get_expected_frequency(level: int, target_language: str):
        if level< 3:
            return f'one of the most commonly used 1000 words in a list of word frequency usage in  {target_language}'
        elif level < 5:
            return f"above 1000 and below 2000 in a list of word frequency usage in {target_language}"
        else:
            return f"above 2000 in a list of word frequency usage in {target_language} "

        
    @staticmethod
    def build_prompt_generate_vocab(request_dto: RequestDataDto):

        level = request_dto.course_data['level']

        cefr_map= PromptUtilsGeneric.get_cefr_map()
        level_int = int(level)
        cefrLevel = cefr_map[level_int] 
        raw_text = request_dto.ai_task_inputs['raw_text']
        DebugUtils.log_on_demand('prompt_generate_vocab raw text', raw_text, toggle=False)
            
        instructional_language = request_dto.course_data['instructionalLanguageName']
        
        target_language = request_dto.course_data['courseLanguageName']
        
        expected_frequency = PromptUtilsDrills.get_expected_frequency(level_int, target_language)
        
        word_count = 2
        
        if int(level) > 4:
            instructional_language = target_language
        
        _prompt = f"""
             Context: 
             Here is a collection of text from a {target_language} as second language lesson: {request_dto.ai_task_inputs['raw_text']} 
             We will call this text TextForSecondLanguageLearning.
             We will select {word_count} {target_language} words or short phrases from TextForSecondLanguageLearning that are at CEFR level {cefrLevel} or above.
             {PromptUtilsGeneric.cefr_explanation()}
             We will call it VocabularySecondLanguageLearning. 
             Here is the example response format you will use : {JsonSampleUtils.vocab_format_sample()}. 
             We will call this format VocabularyResponseFormat. VocabularyResponseFormat has one key named 'vocabulary'. The value for 'vocabulary' is a list. 
             VocabularyResponseFormat provides the format for the response but NOT the values. You select the values from TextForSecondLanguageLearning.

             The 'value' field represents a word in {target_language} from TextForSecondLanguageLearning.
             The 'value' field must be a verbatim {target_language} word found in TextForSecondLanguageLearning..
             if the target language = {target_language} and instructional language = {instructional_language} are not the same, then the 'explanation' field must be a translation in {instructional_language}, otherwise it must be in {instructional_language} presents the meaning of the value field.

             Instructions:
             Step 1: Select up to {word_count}  verbatim words or short phrases at CEFR level {cefrLevel} or above in {target_language}  from TextForSecondLanguageLearning.
             Then create a set()  of these {cefrLevel} level  {target_language} words. 
             Hence, you will mostly select words that are {expected_frequency}
             We will call this set() VocabularySecondLanguageLearning.
             Step 2: {PromptUtilsGeneric.verify_vocab_language(target_language)}
`            Step 3: For each value in VocabularySecondLanguageLearning identify the usage frequency of that  {target_language} word. Is it one of the 1000 most frequent, 2000 most frequent etc
             Step 4: if the target language = {target_language} and instructional language = {instructional_language} are not the same, then the 'explanation' field must be a translation in {instructional_language}, otherwise it must be in {instructional_language} presents the meaning of the value field.             
             Step 5: Return a list of values using  VocabularyResponseFormat. VocabularyResponseFormat includes explanation, value, index, and frequency fields
             Only return the list in  VocabularyResponseFormat . Do not include any additional  data. It must be json format.
             
             Verification: Before submitting your response, verify that:
             - The words are at CEFR level {cefrLevel} or above. 
             - The words are not too easy for a second language learner of {target_language} at CEFR level {cefrLevel}
             - All  value  fields of VocabularyResponseFormat are in {target_language} 
             - if the target language = {target_language} and instructional language = {instructional_language} are not the same, then the explanation fields of VocabularyResponseFormat are a translation in {instructional_language}, otherwise it must be in {instructional_language} presenting the meaning of the value field.
             - All vocabulary value fields must be words found in TextForSecondLanguageLearning.
             - All vocabulary values are are verbatim from TextForSecondLanguageLearning.
             - The output is json format and follows the VocabularyResponseFormat specified here.
             - The vocabulary value is NOT copied from VocabularyResponseFormat.
        """

        DebugUtils.log_on_demand('prompt_generate_vocab', _prompt, toggle=False)
        return _prompt
    
        
    # PromptUtilsDrills.build_prompt_for_true_false
    # From PromptUtils
    @staticmethod
    def build_prompt_for_true_false(request_dto, target_language, instructional_language, level):
        if int(level) > 4:
            instructional_language = target_language
        
        prompt = " " 
        item_count = request_dto.ai_task_inputs.get('item_count', 3)

        format = JsonSampleUtils.true_false_sample()
        
        prompt += f" Generate {item_count} true false items with the following format: {str(format)}. This format is called drillJsonFormat"  
        prompt += f" The True False questions' content test a random selection of the following words and phrases {request_dto.ai_task_inputs['vocabularies_for_generation']}. "
        prompt += f" The question states the  word in {target_language} and its meaning in {instructional_language}. The meaning may be correct (true) or incorrect (false) "  
        prompt += PromptUtilsGeneric.generate_simplicity_statement(level)
        prompt += f" In the data field, it contains drill's items following the given drillJsonFormat." 
        prompt += " The correctIndex of each  item  will be the correct answer.  0 is false and 1 is true. It's outside the jsonData field." 
        prompt += f" For each item in data, the jsonData.explanation field will be the explanation of the correct answer. The explanation is in {instructional_language}" 
        prompt += f" Each item in data also has a data field. This field is the question.  The data field should be no more than 120 characters long " 

        prompt += f" The explanation field will be the explanation of the correct answer. The explanation is in {instructional_language}" 
        prompt += " The correct field will be the correct answer, and it should be 'true' or 'false' as boolean." 
        
        DebugUtils.log_on_demand('build_prompt_for_true_false', prompt, toggle=False)
        return prompt
    
    # PromptUtilsDrills.build_prompt_for_true_false_dialog
    # From PromptUtils
    @staticmethod
    def build_prompt_for_true_false_dialog(request_dto, target_language, instructional_language, level):
        if int(level) > 4:
            instructional_language = target_language
        
        prompt = " " 
        item_count = request_dto.ai_task_inputs.get('item_count', 3)


        format = JsonSampleUtils.true_false_dialog_sample()
        
        prompt += f" Generate {item_count} true false items with the following format: {str(format)}. This format is called drillJsonFormat"  
        prompt += f" The True False questions' content will test understanding of this transcript {request_dto.ai_task_inputs['dialog_lines_for_generation']}. "
        prompt += f" You will create a statement about the transcript in {target_language}. It may be a (true) or incorrect (false) statement about the transcript "  
        prompt += PromptUtilsGeneric.generate_simplicity_statement(level)
        prompt += f" The data field contains drill's items following the given drillJsonFormat." 
        prompt += " The correctIndex of each  item  will be the correct answer.  0 is false and 1 is true. It's outside the jsonData field." 
        prompt += f" For each item in data, the jsonData.explanation field will be the explanation of the correct answer. The explanation is in {instructional_language}" 
        prompt += f" Each item in data also has a data field. This field is the statement you created.  The data field should be no more than 120 characters long " 

        prompt += f" The explanation field will be the explanation of the correct answer. The explanation is in {instructional_language}" 
        prompt += " The correct field will be the correct answer, and it should be 'true' or 'false' as boolean." 
        DebugUtils.log_on_demand('build_prompt_for_true_false_dialog', prompt, toggle=False)

        
        return prompt
    
    @staticmethod
    def _flashcard_syntax_same_language():
        return "This will be exactly the same as SyntaxExample. It will duplicate SyntaxExample"

            
    @staticmethod
    def _flashcard_syntax_different_language():
        return """ 
            __ **SyntaxExamplePrompt** is a translation of SyntaxExample in InstructionLanguage: {instructional_language}.
                """
    
    @staticmethod
    def build_prompt_for_flashcard_syntax_inverse(request_dto, target_language, instructional_language, level):
        request_dto.ai_task_inputs['invertedFlashcards'] = True
        cefr_map = PromptUtilsGeneric.get_cefr_map()

        # Determine set and item counts based on level
        item_count = request_dto.ai_task_inputs.get('item_count', 3)
        if level > 2:
            level = level - 1
        
        word_count = 8
        level_int = int(level)
        if level_int < 3:
            word_count = 8
        elif level_int < 4:
            word_count = 10
        elif level_int < 5:
            word_count = 12
        else:
            word_count = 14
        prompt = f"""
        ### Context
            You will create a series of syntax flashcards for second language learners of **{target_language}**. Each flashcard will have a single sentence or phrase.
            These flashcards will help learners practice a syntax pattern. The learners have competency at **CEFR level {cefr_map[level]}**.
            {PromptUtilsGeneric.cefr_explanation()}

            - **TargetLanguage**: {target_language}
            - **InstructionalLanguage**: {instructional_language}

            ### Key Concepts
            1. **TemplateSentence**: ONE SINGLE sentence/phrase only used as a template. 
            2. **SyntaxExample**: Variations of the TemplateSentence with exactly the same syntax as TemplateSentence but completely different words. Each SyntaxExample is unique.
            3. **SyntaxExamplePrompt**: A translation of SyntaxExample in {instructional_language}.
            4. **jsonFlashcardSetFormat**: A JSON object containing all flashcards.
            5. **jsonFlashcardItemFormat**: Each individual flashcard.

            ### Steps

            #### Step 1: Select Sentences
            - Choose **one TemplateSentence** from this list:
            - Choose a TemplateSentence sentence with grammar at **CEFR level {cefr_map[level]}** from this list. 
            - The TemplateSentence should be no more than {word_count} words.

            `{request_dto.ai_task_inputs['dialog_lines_for_generation']}`

            #### Step 2: Generate SyntaxExample
            For the ONE SINGLE chosen TemplateSentence:
            - Create **{item_count} SyntaxExamples**.
            - Each SyntaxExample should be no more than {word_count} words.
            - **SyntaxExample** must vary in nouns/pronouns but retain the same syntax as TemplateSentence. 
            - **SyntaxExample** can vary context (e.g., change the subject, scenario, or perspective) to create a range of sentences with exactly the same syntax.
            - **SyntaxExample** must must be in {target_language}. 
            - **SyntaxExample** is a single grammatically correct sentence.
            - **SyntaxExample** is not prefixed with the speaker's name.

            
            #### Step 3: Generate SyntaxExamplePrompt for each SyntaxExample"""
            
        if instructional_language == target_language:
            prompt += PromptUtilsDrills._flashcard_syntax_same_language()
        else:
            prompt += PromptUtilsDrills._flashcard_syntax_different_language()
            

        
        data = f"['syntaxExample', 'syntaxExamplePrompt in {instructional_language} ||| syntaxExample in {target_language}']"
        data_explanation = f""" - SyntaxExample is in data[0]
        - data[1] includes both syntaxExample in {target_language} and syntaxExamplePrompt in {instructional_language}. For example: 'I am a doctor ||| 我是医生' 
        - data[1] separates {target_language} and {instructional_language} with '|||'
        """

        json_sample = JsonSampleUtils.flashcard_item_inverted_sample()

        prompt +=    f"""


            - Expected flashcards per TemplateSentence:  
            `{json_sample}`
            #### Step 4: Verify
            - TemplateSentence has grammar and syntax at exactly CEFR level {cefr_map[level]}
            - Each SyntaxExample has the same grammar and syntax as the SINGLE chosen TemplateSentence. Hence all SyntaxExamples share the same syntax.
            - Each SyntaxExample is unique
            - Each SyntaxExample is a single sentence or phrase.
            
            
            #### Step 5: Format the Output
            - Combine all flashcards into a JSON object:  
            `{JsonSampleUtils.flashcard_set_sample()}`

            - **jsonFlashcardSetFormat** includes:
            - An instruction in **{instructional_language}**. Maximum 100 characters.
            {data_explanation}


            ### Expected JSON Output Example
            ```json
            {{
            "instruction": "Instruction in {instructional_language}",
            "data": [
                {{
                "index": 0,
                "data": {data},
                "jsonData": {{"mediaData": {{}}}}
                }},
                {{
                "index": 1,
                "data": {data},
                "jsonData": {{"mediaData": {{}}}}
                }}
                // ... Additional blocks for other flashcards ...
            ]
            }}
            
            ### Validation
            -  "data": {data} is different in each block of the data array. No two sentences are exactly the same.
            - Each SyntaxExample is single sentence or phrase.
            - Output is strictly in the format of jsonFlashcardSetFormat.
            
            """
        DebugUtils.log_on_demand('build_prompt_for_flashcard_syntax', prompt, toggle=False)
        
        return prompt   
         
    @staticmethod
    def build_prompt_for_flashcard_kanji(request_dto, target_language:str, instructional_language:str, level:int):
        
        character = 'Chinese Character'
        phonetic = 'pinyin'
        if 'ja' in target_language.lower():
            character = 'Kanji'
            phonetic = 'hiragana'



        prompt = f"""
        ### Context
            You will create a series of {character} flashcards for second language learners of **{target_language}**. 
            Each flashcard will have a single {character} that the students will learn to recognize.
            Hence, we will need to provide the {character}, it's {phonetic}  and it's meaning in {instructional_language}.

            - **TargetLanguage**: {target_language}
            - **InstructionalLanguage**: {instructional_language}

            ### Steps

            #### Step 1: Identify all {character} in the following text:
            `{request_dto.ai_task_inputs['vocabularies_for_generation']}`
            #### Step 2: Generate Flashcards in Specified Json Format
            - use the following json format: {JsonSampleUtils.flashcard_kanji_item_sample()}
            - For each {character} we identified in Step 1, we will need to provide the {character}, it's {phonetic}  and it's meaning in {instructional_language} as a flashcard.
            - The json format is called flashcardKanjiItemFormat
            - The {character} is in data[0]
            - The {character} AND the meaning in {instructional_language} is in data[1]
            - The {phonetic} is in jsonData.phonetic
            - The mediaData is empty
            #### Step 3: Instruction
            - The instruction is in the instruction field.
            - The instruction is in {instructional_language} and asks the student if they recognize the {character}.

            #### Step 4: Verify
             - The {character} is in data[0]
            - The {character} AND the meaning in {instructional_language} is in data[1]
            - The {phonetic} is in jsonData.phonetic
            - Output is strictly in the format of flashcardKanjiItemFormat.

            """
        DebugUtils.log_on_demand('build_prompt_for_flashcard_kanji', prompt, toggle=False)
        
        return prompt
    
    @staticmethod
    def build_prompt_for_flashcard_syntax(request_dto, target_language, instructional_language, level):
        request_dto.ai_task_inputs['invertedFlashcards'] = False
        cefr_map = PromptUtilsGeneric.get_cefr_map()
        
        grammar_focus = request_dto.ai_task_inputs.get('grammar_focus', None)

        # Determine set and item counts based on level
        item_count = request_dto.ai_task_inputs.get('item_count', 3)
        if level > 2:
            level = level - 1
        
        word_count = 8
        level_int = int(level)
        if level_int < 3:
            word_count = 8
        elif level_int < 4:
            word_count = 12
        elif level_int < 5:
            word_count = 14
        else:
            word_count = 18

        prompt = f""" 
        ### Context
            You will create a series of syntax flashcards for second language learners of **{target_language}**. 
            Each flashcard will have a single sentence or phrase. """
            
        if grammar_focus is not None:
            prompt += f" The focus of the lesson is {grammar_focus}. Select a sentence or phrase that uses {grammar_focus}."
        else:
            prompt += f" The learners have competency at **CEFR level {cefr_map[level]}** in {target_language}. Select a sentence or phrase that uses the grammar at **CEFR level {cefr_map[level]}**."
                
        prompt += f"""These flashcards will help learners practice a syntax pattern. The learners have competency at **CEFR level {cefr_map[level]}**.
            {PromptUtilsGeneric.cefr_explanation()}

            - **TargetLanguage**: {target_language}
            - **InstructionalLanguage**: {instructional_language}

            ### Key Concepts
            1. **TemplateSentence**: ONE SINGLE sentence/phrase only used as a template. 
            2. **SyntaxExample**: Variations of the TemplateSentence with exactly the same syntax as TemplateSentence but completely different words. Each SyntaxExample is unique.
            3. **SyntaxExamplePrompt**: A translation of SyntaxExample in {instructional_language}.
            4. **jsonFlashcardSetFormat**: A JSON object containing all flashcards.
            5. **jsonFlashcardItemFormat**: Each individual flashcard.

            ### Steps

            #### Step 1: Select Sentences
            - Choose **one TemplateSentence** from the list below
            - Choose a TemplateSentence sentence with grammar at **CEFR level {cefr_map[level]}** from this list. 
            - The TemplateSentence should be no more than {word_count} words.

            `{request_dto.ai_task_inputs['dialog_lines_for_generation']}`

            #### Step 2: Generate SyntaxExample
            For the ONE SINGLE chosen TemplateSentence:
            - Create **{item_count} SyntaxExamples**.
            - Each SyntaxExample should be no more than {word_count} words.
            - **SyntaxExample** must vary in nouns/pronouns but retain the same syntax as TemplateSentence. 
            - **SyntaxExample** can vary context (e.g., change the subject, scenario, or perspective) to create a range of sentences with exactly the same syntax.
            - **SyntaxExample** must must be in {target_language}. 
            - **SyntaxExample** is a single grammatically correct sentence.
            - **SyntaxExample** is not prefixed with the speaker's name.

            
            #### Step 3: Generate SyntaxExamplePrompt for each SyntaxExample"""
            
        if instructional_language == target_language:
            prompt += PromptUtilsDrills._flashcard_syntax_same_language()
        else:
            prompt += PromptUtilsDrills._flashcard_syntax_different_language()
            
        data = ''
        data_explanation = ""

        data = f"['SyntaxExamplePrompt', 'SyntaxExample']"
        data_explanation = """ 
            - SyntaxExamplePrompt is in data[0]
            - SyntaxExample is in data[1]"""
            
        json_sample = JsonSampleUtils.flashcard_item_sample()

        prompt +=    f"""


            - Expected flashcards per TemplateSentence:  
            `{json_sample}`
            #### Step 4: Verify
            - TemplateSentence has grammar and syntax at exactly CEFR level {cefr_map[level]}
            - Each SyntaxExample has the same grammar and syntax as the SINGLE chosen TemplateSentence. Hence all SyntaxExamples share the same syntax.
            - Each SyntaxExample is unique
            - Each SyntaxExample is a single sentence or phrase.
            
            
            #### Step 5: Format the Output
            - Combine all flashcards into a JSON object:  
            `{JsonSampleUtils.flashcard_set_sample()}`

            - **jsonFlashcardSetFormat** includes:
            - An instruction in **{instructional_language}**. Maximum 100 characters.
            {data_explanation}


            ### Expected JSON Output Example
            ```json
            {{
            "instruction": "Instruction in {instructional_language}",
            "data": [
                {{
                "index": 0,
                "data": {data},
                "jsonData": {{"mediaData": {{}}}}
                }},
                {{
                "index": 1,
                "data": {data},
                "jsonData": {{"mediaData": {{}}}}
                }}
                // ... Additional blocks for other flashcards ...
            ]
            }}
            
            ### Validation
            -  "data": {data} is different in each block of the data array. No two sentences are exactly the same.
            - Each SyntaxExample is single sentence or phrase.
            - Output is strictly in the format of jsonFlashcardSetFormat.
            
            """
        DebugUtils.log_on_demand('build_prompt_for_flashcard_syntax', prompt, toggle=False)
        
        return prompt

    
# From PromptUtils
    @staticmethod
    def build_prompt_for_listening_multiple_choice_comprehension(request_dto, target_language, instructional_language, level):
        cefr_map = PromptUtilsGeneric.get_cefr_map()
        level = int(level)
        set_count = 1
        item_count = request_dto.ai_task_inputs.get('item_count', 3)


        
        option_type = 'paraphrase' if target_language == instructional_language else 'translation'
        
        prompt = f"""
            **Task Overview**
                This is a listening comprehension exercise. Students hear a sentence or phrase in {target_language} and then select the correct paraphrase or translation in {instructional_language}.
                Generate {set_count * item_count} multiple-choice items for {target_language} language learners at CEFR level {cefr_map[level]}.
                {PromptUtilsGeneric.cefr_explanation()}
                - Prompts: {target_language}. The prompt is a question about the lesson text.
                - Options: {target_language}
                - Option type: {option_type}
                - Level: CEFR level {cefr_map[level]}

                **Source Material**
                Lesson Text: {request_dto.ai_task_inputs['dialog_lines_for_generation']}

                **Generation Rules**

                1. Questions
                - The questions should be about the meaning of the lesson text. 
                - Questions test overall understanding of the lesson text.
                - Questions should not test memory of details.
                - Questions should be in {target_language}.
                - Questions should be at CEFR level {cefr_map[level]}.

                3. Answer Options
                - 4 options per question in {target_language}
                - Option 1: Correct {option_type}
                - Options 2-4: Incorrect {option_type}s that have roughly the same word count as the correct answer.
                - The wrong options (i.e., distractors) are roughly the same word count as the correct answer.

                - **Total Items:** You will create **{set_count * item_count}** multiple-choice questions.

                4. **Validate:**
                - Each question has exactly 4 options.
                - Each prompt is unique.
                - No two prompts are the same.
                - Each option is unique and grammatically correct.
                - The first option is always a correct paraphrase or translation of the question.
                - The remaining options are incorrect.
                
                5. **Formatting the Output:**
                - Return the results in JSON format adhering to the `jsonMultipleChoiceSetFormat`.
                - **Structure:**
                    - `jsonData.answers`: Each string should be fewer than 180 characters.
                    - `correctAnswer`: Must match one of the options and always be the first option (index 0).
                    - `correctIndex`: Always set to 0.
                    - `instruction`: Written in {instructional_language}, guiding users to listen and select the best paraphrase.
                    - Each multiple-choice item is a block within `jsonMultipleChoiceSetFormat.data`, following the `jsonMultipleChoiceItemFormat`.
                    - Assign an incrementing index to each multiple-choice item.

            **Example Format:**
            {JsonSampleUtils.multiple_choice_set_sample()}

            **Sample Multiple Choice Item:**
            {JsonSampleUtils.multiple_choice_item_sample()}
        """
        
        return prompt

    

    @staticmethod
    def build_prompt_for_listening_multiple_choice_vocabulary(request_dto, target_language, instructional_language, level):
        cefr_map = PromptUtilsGeneric.get_cefr_map()
        level = int(level)
        item_count = request_dto.ai_task_inputs.get('item_count', 3)
                
        prompt = f"""
            **Task Overview**
                This is a listening comprehension exercise. Students hear a sentence or phrase in {target_language} and then select a single word they heard in the sentence or phrase.
                Generate {item_count} multiple-choice items for {target_language} language learners at CEFR level {cefr_map[level]}.
                {PromptUtilsGeneric.cefr_explanation()}
                - Prompts: {target_language}. The prompt is based on a sentence or phrase in the source material but may vary a little in vocabulary.
                - Options: A single word in {target_language}


                **Source Material**
                Base sentences: {request_dto.ai_task_inputs['dialog_lines_for_generation']}
                Vocabularies: {request_dto.ai_task_inputs['vocabularies_for_generation']}

                **Generation Rules**

                1. Prompt Selection
                - For each multiple choice item, create one sentence or question very similar to the base sentence that includes ONE of the vocabularies.
                - We will call this chosen sentence "prompt"
                2. Option Generation
                - Create 4 options per prompt.
                - The correct option is the vocabulary word in the prompt.
                - The three distractors are words with similar or related meaning to the vocabulary word in the prompt.
                - The three distractors are words NEVER found in the prompt.
                - The correct option  is always the vocabulary word in the prompt.
                - The correct option is the ONLY option that is in the prompt.
                    Hence if prompt is : "I am a doctor", then the distractors can be "nurse", "teacher", "student", etc.".
                    


                - Total items: You will create **{item_count}** multiple-choice items.


                4. **Validate:**
                - Each item has exactly 4 options.
                - Each itemPrompt, jsonData.question, is unique .
                - Each option is a single word in {target_language}.
                - The first option, `jsonData.answers[0]`, is always a word from the prompt, i.e., jsonData.question.
                - The three distractors, `jsonData.answers[1]`, `jsonData.answers[2]`, `jsonData.answers[3]`, are words that are NOT in the prompt but may be spelled or sound similar to the correct option.

                - The prompt, jsonData.question, includes just ONE word from the vocabulary list.
                
                5. **Formatting the Output:**
                - Output is strictly in the following format {JsonSampleUtils.multiple_choice_set_listening_vocabulary_sample()}. We call this jsonMultipleChoiceSetFormat.
                - Return the results in JSON format strictly adhering to the `jsonMultipleChoiceSetFormat`.
                - **Structure:**
                    - `jsonData.answers`: Each string should be fewer than 180 characters.
                    - `correctAnswer`: Must match one of the options and always be the first option (index 0).
                    - `correctIndex`: Always set to 0.
                    - `instruction`: Written in {instructional_language}, guiding users to listen and select the word they heard in the prompt.
                    - Assign an incrementing index to each multiple-choice item.

            **Example Format:**
            {JsonSampleUtils.multiple_choice_set_listening_vocabulary_sample()}

        """
        
        return prompt
    
    @staticmethod
    def build_prompt_for_listening_multiple_choice_pronunciation(request_dto, target_language, instructional_language, level):
        cefr_map = PromptUtilsGeneric.get_cefr_map()
        level = int(level)
        item_count = request_dto.ai_task_inputs.get('item_count', 3)
                
        prompt = f"""
            **Task Overview**
                This is a listening comprehension exercise. Students hear a very simple phrase in {target_language} and then select a single word they heard in the sentence or phrase.
                Generate {item_count} multiple-choice items for {target_language} language learners at CEFR level {cefr_map[level]}.
                {PromptUtilsGeneric.cefr_explanation()}
                - Prompts: {target_language}. The prompt is based on a sentence or phrase in the source material.
                - Options: A single word in {target_language}


                **Source Material**
                Base sentences: {request_dto.ai_task_inputs['dialog_lines_for_generation']}
                Vocabularies: {request_dto.ai_task_inputs['vocabularies_for_generation']}

                **Generation Rules**

                1. Prompt Selection
                - For each multiple choice item, create one phrase thatincludes ONE of the vocabularies.
                - We will call this chosen sentence "prompt"
                2. Option Generation
                - Create 4 options per prompt.
                - The correct option is the vocabulary word in the prompt.
                - The three distractors are words with similar or related sounds to the vocabulary morpheme or word in the prompt.
                - The three distractors are words NEVER found in the prompt.
                - The correct option  is always the vocabulary word in the prompt.
                - The correct option is the ONLY option that is in the prompt.
                    Hence if prompt is : "He waited for the taxi", then the distractors can be "bait", "betted", "wetted", etc..
                    


                - Total items: You will create **{item_count}** multiple-choice items.


                4. **Validate:**
                - Each item has exactly 4 options.
                - Each itemPrompt, jsonData.question, is unique .
                - Each option is a single word in {target_language}.
                - The first option, `jsonData.answers[0]`, is always a word from the prompt, i.e., jsonData.question.
                - The three distractors, `jsonData.answers[1]`, `jsonData.answers[2]`, `jsonData.answers[3]`, are words that are NOT in the prompt but may be sound similar to the correct option.

                - The prompt, jsonData.question, includes just ONE word from the vocabulary list.
                
                5. **Formatting the Output:**
                - Output is strictly in the following format {JsonSampleUtils.multiple_choice_set_listening_pronunciation_sample()}. We call this jsonMultipleChoiceSetFormat.
                - Return the results in JSON format strictly adhering to the `jsonMultipleChoiceSetFormat`.
                - **Structure:**
                    - `jsonData.answers`: Each string should be fewer than 180 characters.
                    - `correctAnswer`: Must match one of the options and always be the first option (index 0).
                    - `correctIndex`: Always set to 0.
                    - `instruction`: Written in {instructional_language}, guiding users to listen and select the word they heard in the prompt.
                    - Assign an incrementing index to each multiple-choice item.

            **Example Format:**
            {JsonSampleUtils.multiple_choice_set_listening_vocabulary_sample()}

        """
        
        return prompt
        
       
# From PromptUtils
    @staticmethod
    def build_prompt_for_listening_multiple_choice(request_dto, target_language, instructional_language, level):
        cefr_map = PromptUtilsGeneric.get_cefr_map()
        level = int(level)
        item_count = request_dto.ai_task_inputs.get('item_count', 3)
        option_type = 'paraphrase' if target_language == instructional_language else 'translation'
        
        prompt = f"""
            **Task Overview**
                This is a listening comprehension exercise. Students hear a sentence or phrase in {target_language} and then select the correct paraphrase or translation in {instructional_language}.
                Generate {item_count} multiple-choice items for {target_language} language learners at CEFR level {cefr_map[level]}.
                {PromptUtilsGeneric.cefr_explanation()}
                - Prompts: {target_language}. The prompt is based on a sentence or phrase in the source material but may vary a little in vocabulary.
                - Options: {instructional_language}
                - Option type: {option_type}

                **Source Material**
                Source Material: {request_dto.ai_task_inputs['dialog_lines_for_generation']}

                **Generation Rules**

                1. Sentence Selection
                - Choose {item_count} sentences or questions from the source material that matches CEFR {cefr_map[level]} level vocabulary and syntax.
                These sentences or questions will be called "ItemPrompts"
                - Total items: {item_count}

                2. Item Generation
                - Generate {item_count} items from the {item_count} "ItemPrompts" for listening comprehension practice.
                - Each prompt is unique
                

                3. Answer Options
                - 4 options per question in {instructional_language}
                - Option 1: Correct {option_type}
                - Options 2-4: Distractor {option_type}s that:
                - The wrong options (i.e., distractors) are roughly the same word count as the correct answer.
                * Differ by 1-2 words from correct answer
                * Change meaning from prompt
                * Remain grammatically correct
                - Special case: If {instructional_language} = {target_language}:
                * Simplify syntax/vocabulary in options

                - **Total Items:** You will create **{item_count}** multiple-choice items

                4. **Validate:**
                - Each item has exactly 4 options.
                - All itemPrompts have identical syntax and similar vocabulary as the "examplarSentence".
                - Each itemPrompt is unique with distinct vocabulary.
                - Each option is unique and grammatically correct.
                - The first option is always a correct paraphrase or translation of the question.
                - The remaining options are incorrect.
                - The wrong options (i.e., distractors) have roughly the same word count as the correct answer.
                
                5. **Formatting the Output:**
                - Return the results in JSON format adhering to the `jsonMultipleChoiceSetFormat`.
                - **Structure:**
                    - `jsonData.answers`: Each string should be fewer than 180 characters.
                    - `correctAnswer`: Must match one of the options and always be the first option (index 0).
                    - `correctIndex`: Always set to 0.
                    - `instruction`: Written in {instructional_language}, guiding users to listen and select the best paraphrase.
                    - Each multiple-choice item is a block within `jsonMultipleChoiceSetFormat.data`, following the `jsonMultipleChoiceItemFormat`.
                    - Assign an incrementing index to each multiple-choice item.

            **Example Format:**
            {JsonSampleUtils.multiple_choice_set_sample()}

            **Sample Multiple Choice Item:**
            {JsonSampleUtils.multiple_choice_item_sample()}
        """
        
        return prompt
    
# From PromptUtils
    @staticmethod
    def build_prompt_for_listening_multiple_choice_grammar(request_dto, target_language, instructional_language, level):
        cefr_map = PromptUtilsGeneric.get_cefr_map()
        level = int(level)
        set_count = 1
        item_count = request_dto.ai_task_inputs.get('item_count', 3)
        option_type = 'paraphrase' if target_language == instructional_language else 'translation'
        grammar_focus = request_dto.ai_task_inputs.get('grammar_focus', None)
        
  
        prompt = f"""
            **Task Overview**
                This is a listening comprehension exercise. Students hear a sentence or phrase in {target_language} and then select the correct paraphrase or translation in {instructional_language}.
                Generate {item_count} multiple-choice items for {target_language} language learners at CEFR level {cefr_map[level]}.
                {PromptUtilsGeneric.cefr_explanation()}
                - Prompts: {target_language}. The prompt is based on a sentence or phrase in the source material but may vary a little in vocabulary.
                - Options: {instructional_language}
                - Option type: {option_type}

                **Source Material**
                Base sentences: {request_dto.ai_task_inputs['dialog_lines_for_generation']}

                **Generation Rules**

                1. Pattern Selection"""
                
        if grammar_focus is not None:
            prompt += f"- The focus of the lesson is {grammar_focus}. Select ONE sentence or phrase that uses {grammar_focus}."
        else:
            prompt += f"- The learners have competency at **CEFR level {cefr_map[level]}** in {target_language}. Select ONE sentence or phrase that uses the grammar at **CEFR level {cefr_map[level]}**."
          
                
                
                
        prompt += f"""
                We will call this chosen sentence or question "examplarSentence"
                2. Prompt Generation
                - Create {item_count} sentences or questions with identical grannar and similar vocabulary as the "examplarSentence".
                We will call these sentences or questions "ItemPrompts"
                - Total items: {item_count}

                2. Item Generation
                - Generate {item_count} items from the {item_count} "ItemPrompts" for listening comprehension practice.
                - Each item is unique
                - Allowed changes in the prompt:
                * Nouns/pronouns
                * Verb conjugations (same tense)
                * Context/scenario/perspective
                - Requirements:
                * {target_language} only
                * Grammatically correct
                * Appropriate for {cefr_map[level]} level

                3. Answer Options
                - 4 options per question in {instructional_language}
                - Option 1: Correct {option_type}
                - Options 2-4: Distractor {option_type}s that:
                - The wrong options (i.e., distractors) are roughly the same word count as the correct answer.
                * Differ by 1-2 words from correct answer
                * Change meaning from prompt
                * Remain grammatically correct
                - Special case: If {instructional_language} = {target_language}:
                * Simplify syntax/vocabulary in options

                - **Total Items:** You will create **{item_count}** multiple-choice items

                4. **Validate:**
                - Each item has exactly 4 options.
                - All itemPrompts have identical syntax and similar vocabulary as the "examplarSentence".
                - The wrong options (i.e., distractors) have roughly the same word count as the correct answer.
                - Each itemPrompt is unique with distinct vocabulary.
                - Each option is unique and grammatically correct.
                - The first option is always a correct paraphrase or translation of the question.
                - The remaining options are incorrect.
                
                5. **Formatting the Output:**
                - Return the results in JSON format adhering to the `jsonMultipleChoiceSetFormat`.
                - **Structure:**
                    - `jsonData.answers`: Each string should be fewer than 180 characters.
                    - `correctAnswer`: Must match one of the options and always be the first option (index 0).
                    - `correctIndex`: Always set to 0.
                    - `instruction`: Written in {instructional_language}, guiding users to listen and select the best paraphrase.
                    - Each multiple-choice item is a block within `jsonMultipleChoiceSetFormat.data`, following the `jsonMultipleChoiceItemFormat`.
                    - Assign an incrementing index to each multiple-choice item.

            **Example Format:**
            {JsonSampleUtils.multiple_choice_set_sample()}

            **Sample Multiple Choice Item:**
            {JsonSampleUtils.multiple_choice_item_sample()}
        """
        DebugUtils.log_on_demand('build_prompt_for_listening_multiple_choice_grammar', prompt, toggle=False)
        return prompt
    
    @staticmethod
    def build_prompt_for_spoken_answer(request_dto, target_language, instructional_language, level):
        cefr_map = PromptUtilsGeneric.get_cefr_map()
        item_count = request_dto.ai_task_inputs.get('item_count', 3)

        prompt = f"""
        You will create a series of {item_count} questions for second language learners of {target_language}
        The learners have competency at CEFR level {cefr_map[level]}
        {PromptUtilsGeneric.cefr_explanation()}
        You will create questions that uses vocabulary and grammar from this list {request_dto.ai_task_inputs['dialog_lines_for_generation']}
        Your questions must have syntax at CEFR level {cefr_map[level]}
        Your questions will elicit thoughts, feelings, opinions and ideas from the learners. Question are addressed to second person (i.e., "you")
        Your questions will NOT be about facts or details.
        Return the results in exactly thisjson format: {JsonSampleUtils.spoken_answer_set_sample()}. 
        {PromptUtilsGeneric.return_json_no_wrap(JsonSampleUtils.spoken_answer_set_sample())}
        
        The question should be in {target_language}. Every item must be a question in {target_language} using where, what, why, how, or when question forms.
        
        The instruction field must be in {instructional_language}. Instruction should tell users to listen and then use their microphone to answer. Maximum 100 characters.
        Each question is stored as a block in the data array
        An element of the  data array represents one question item
        There is a single 1 data array. All the data array elements are in the data array 
        Each question item of the data array has an incrementing index
        """
        
        return prompt
    
    
    @staticmethod
    def build_prompt_for_speaking_analyzer_dialog(request_dto, target_language, instructional_language, level):
        cefr_map = PromptUtilsGeneric.get_cefr_map()
        item_count = request_dto.ai_task_inputs.get('item_count', 3)
        content_to_generate = request_dto.ai_task_inputs['dialog_lines_for_generation']
        lines = content_to_generate
        

        prompt = f"""
                ***Context***
                Second language learners of {target_language} need to practice speaking.
                They have learned this dialogue: {lines}.
                
                You are creating pronunciation exercises for CEFR {cefr_map[level]}-level {target_language} learners. 
                {PromptUtilsGeneric.cefr_explanation()}
                
                ***Instructions for Item Creation***
                Step 1:
                Select {item_count} sentences or questions from the provided dialogue lines.
                We will call these sentences or questions "ItemPrompts"
                
                Step 2:
                Each of the {item_count} "ItemPrompts" will be used for pronunciation practice.
                Each item must be in {target_language}.
                
                ***Output Format***
                {JsonSampleUtils.speaking_analyzer_sample()}
                
                **Requirements**
                - Create {item_count} items
                - Each ItemPrompt must be in {target_language} at CEFR {cefr_map[level]} level
                - Each ItemPrompt is unique.
                - Definition: {PromptUtilsGeneric._vocab_explanation(instructional_language, target_language)}
                - Instruction: {instructional_language} text directing users to listen and repeat with microphone. Maximum 100 characters.
                - ActivityType: Always "speakingAnalyzer"
                - Index: Increment from 0 to {item_count -1}
        """
        
        DebugUtils.log_on_demand('build_prompt_for_multiple_choices', prompt, toggle=False)

        
        return prompt
    

    @staticmethod
    def build_prompt_for_speaking_analyzer(request_dto, target_language, instructional_language, level):
        cefr_map = PromptUtilsGeneric.get_cefr_map()
        item_count = request_dto.ai_task_inputs.get('item_count', 3)
        content_to_generate = request_dto.ai_task_inputs['dialog_lines_for_generation']
        lines = content_to_generate
        

        prompt = f"""
                ***Context***
                Second language learners of {target_language} need to practice speaking.
                They have learned this dialogue: {lines}.
                
                You are creating pronunciation exercises for CEFR {cefr_map[level]}-level {target_language} learners. 
                {PromptUtilsGeneric.cefr_explanation()}
                
                ***Instructions for Item Creation***
                Step 1:
                Select ONE sentence or question from the provided dialogue lines.
                The sentence or question you select will exemplify the syntax and vocabulary at CEFR {cefr_map[level]} level.
                We will call this selected sentence "examplarSentence"
                
                
                Step 2:
                Create {item_count} sentences or questions using the SAME grammar structure and similar vocabulary as the "examplarSentence".
                We will call these sentences or questions "ItemPrompts"
                
                Step 3:
                Each of the {item_count} "ItemPrompts" will be used for pronunciation practice.
                Each item must be in {target_language}.
                
                ***Output Format***
                {JsonSampleUtils.speaking_analyzer_sample()}
                
                **Requirements**

                - Create {item_count} items
                - Each ItemPrompt must be in {target_language} at CEFR {cefr_map[level]} level
                - Each ItemPrompt has the SAME grammar structure and similar vocabulary as the "examplarSentence".
                - Each ItemPrompt is unique.
                - Definition: {PromptUtilsGeneric._vocab_explanation(instructional_language, target_language)}
                - Instruction: {instructional_language} text directing users to listen and repeat with microphone. Maximum 100 characters.
                - ActivityType: Always "speakingAnalyzer"
                - Index: Increment from 0 to {item_count -1}
        """
        
        DebugUtils.log_on_demand('build_prompt_for_multiple_choices', prompt, toggle=False)

        
        return prompt
    
    # PromptUtilsDrills.build_prompt_for_spoken_expected_answer
    # From PromptUtils
    @staticmethod
    def build_prompt_for_spoken_expected_answer(request_dto, target_language, instructional_language, level):
        cefr_map = PromptUtilsGeneric.get_cefr_map()
        dialog_content = request_dto.ai_task_inputs['dialog_lines_for_generation']
        item_count = request_dto.ai_task_inputs.get('item_count', 3)

        prompt = f"""
        This is a listening comprehension quiz based on the following dialog: {dialog_content}
        You will create a series of {item_count} questions for second language learners of {target_language}
        The learners have competency at CEFR level {cefr_map[level]}
        {PromptUtilsGeneric.cefr_explanation()}
        Your questions must have syntax at CEFR level {cefr_map[level]}
        For each question, provide a correct answer that can be found in the dialog.
        Return the results in json format: {JsonSampleUtils.spoken_expected_answer_set_sample()}.
        {PromptUtilsGeneric.return_json_no_wrap(JsonSampleUtils.spoken_expected_answer_set_sample)}

        The question must be in {target_language}. Every question uses third person pronouns or nouns (i.e., NOT you, or we or I).
        The answer must be in {target_language}. The answer can be one or two key words. It is not a sentence.
        The instruction field should be in {instructional_language}. Instruction should tell users to answer questions about the visual story using their microphone. Maximum 100 characters.
        Each question is stored as a block in data array
        There is a single 1 data array. All the array elements are in one data array
        Each question item of the data array has an incrementing index
        
        ###Validation:
        The question must be in {target_language}. Every question uses third person pronouns or nouns (i.e., NOT you, or we or I).
        The answer must be in {target_language}. The answer can be one or two key words. It is not a sentence.
        The instruction field should be in {instructional_language}. Instruction should tell users to answer questions about the visual story using their microphone. Maximum 100 characters.
        Each question is stored as a n element in the data array
        There is a single 1 data array. All the data array blocks are in one the data array array
        Each question item of the data array has an incrementing index
        """
        
        return prompt
    
    # PromptUtilsDrills.build_prompt_for_spoken_expected_answer_word
    # From PromptUtils
    @staticmethod
    def build_prompt_for_spoken_expected_answer_word(request_dto, target_language, instructional_language, level):
        vocabularies_for_generation = request_dto.ai_task_inputs['vocabularies_for_generation']

        prompt = f"""
        Second language learners are practicing this vocabulary: {vocabularies_for_generation}
        You will create one item for each word/phrase in the vocabulary list.
        The item simply shows the word/phrase.


        For each question, provide a correct answer that is exactly the same as the word/phrase.
        Return the results in json format: {JsonSampleUtils.spoken_expected_answer_word_set_sample()}. 
        {PromptUtilsGeneric.return_json_no_wrap(JsonSampleUtils.spoken_expected_answer_word_set_sample())}

        The instruction field should be in {instructional_language}. It should say: Repeat the word or phrase that you hear.
        Each question is stored as a element in the data array
        The instruction field should be in {instructional_language}. Instruction should tell users to repeat the word or phrase using their microphone. Maximum 100 characters.

        There is a single 1 data array. All the data array elements are in one the data array array
        Each question item of the data array has an incrementing index
        
        ##Validation:
        The question must be in {target_language}. It is simply the word/phrase. It is NOT a question
        The answer must be  exactly the same as the word/phrase. 
        The instruction field is in {instructional_language}. 
        Each question is stored as an element in the data array
        There is a single 1 data array. All the data array elements, i.e., questions, are in one  data array array
        Each question item of the data array has an incrementing index
        """
        
        return prompt
    
    @staticmethod
    def build_prompt_for_spoken_expected_answer_pronounciation(request_dto, target_language, instructional_language, level):
        vocabularies_for_generation = request_dto.ai_task_inputs.get('vocabularies_for_generation',request_dto.ai_task_inputs.get('syllabus_vocabularies', None))

        prompt = f"""
        This is a pronounciation practice exercise for learners of {target_language}.
        Second language learners of {target_language} are practicing these  sounds: {vocabularies_for_generation}
        You will create one question/item for each word/phrase in the vocabulary list.
        The question/item will include one sound from the list combined into a word or short phrase of two to four syllables.
        The question/item simply shows the word/phrase."""
        
        if {target_language.lower()} == 'chinese':
            prompt += f"""The question/item must be at least TWO characters long (i.e., two syllables) and not more than four characters.
            for example: 咳嗽， 吃饭， 下山， 大马路 are all valid questions/items.
            """
        else:
            prompt += f"""The question/item must be at least TWO syllables long and not more than four syllables."""
        
        
        

      
        prompt +=f"""For each question, provide a correct answer that is exactly the same as the word/phrase.
        Return the results in json format: {JsonSampleUtils.spoken_expected_answer_word_set_sample()}. 
        {PromptUtilsGeneric.return_json_no_wrap(JsonSampleUtils.spoken_expected_answer_word_set_sample())}

        The instruction field should be in {instructional_language}. It should say: Repeat the word or phrase that you hear.
        Each question is stored as a element in the data array
        The instruction field should be in {instructional_language}. Instruction should tell users to repeat the word or phrase using their microphone. Maximum 100 characters.

        There is a single 1 data array. All the data array elements are in one the data array array
        Each question item of the data array has an incrementing index
        
        ##Validation:
        The question must be in {target_language}. It is simply the word/phrase. It is NOT a question
        The answer must be  exactly the same as the word/phrase. 
        The question/answer must be at least two syllables long.
        The instruction field is in {instructional_language}. 
        Each question is stored as an element in the data array
        There is a single 1 data array. All the data array elements, i.e., questions, are in one  data array array
        Each question item of the data array has an incrementing index
        """
        
        return prompt
    
    # PromptUtilsDrills.build_prompt_for_reading_spoken_expected_answer
    # From PromptUtils
    @staticmethod
    def build_prompt_for_reading_spoken_expected_answer(request_dto, target_language, instructional_language, level):
        cefr_map = PromptUtilsGeneric.get_cefr_map()
        dialog_content = request_dto.ai_task_inputs['dialog_lines_for_generation']
        item_count = request_dto.ai_task_inputs.get('item_count', 3)

        prompt = f"""
        This is an L2 reading comprehension quiz based on the following dialog: {dialog_content}
        You will create a series of {item_count} questions for second language learners of {instructional_language}
        The questions will test the students understanding of the reading passage. The questions will enable students to express their understanding of the reading passage in their first language. 
        The learners have competency at CEFR level {cefr_map[level]}
        {PromptUtilsGeneric.cefr_explanation()}
        For each question, provide a correct answer that can be found in the dialog.
        Return the results in json format: {JsonSampleUtils.spoken_expected_answer_set_sample()}.
        The question must be exclusively in {instructional_language}.
        The answer must be in {instructional_language}. The answer can be two or three key words. It is not a sentence.
        The instruction field should be in {instructional_language}. Instruction should tell users to answer questions about the reading passage using their microphone.
        Each question is stored as a block in the data array
        There is a single 1 data array. All the data array blocks are in one  data array 
        Each question item of the data array has an incrementing index
        
        The question must be in {instructional_language}. Questions can be based on facts or require inference.
        The answer must be in {instructional_language}. The answer can be one or two key words. It is not a sentence.
        The instruction field should be in {instructional_language}. Instruction should tell users to answer questions about the visual story using their microphone.
        Each question is stored as a block in the data array
        Your response this format: {JsonSampleUtils.spoken_expected_answer_set_sample()}.  
        the data array represents one question item
        There is a single 1 data array. All the data array elements are in one  data array 
        Each question item of the data array has an incrementing index
        """
        
        return prompt
    
    @staticmethod
    def build_prompt_for_multiple_choices(request_dto: RequestDataDto, target_language, instructional_language, level):
        if int(level) > 4:
            instructional_language = target_language

        format = JsonSampleUtils.multiple_choice_sample()
        item_count = request_dto.ai_task_inputs.get('item_count', 3)
        
        prompt = f"""
            Context:
            We are creating a vocabulary multiple choice quiz. 
            {PromptUtilsGeneric.generate_simplicity_statement(level)}
            The multiple choice quiz is based on the following content: {request_dto.ai_task_inputs['vocabularies_for_generation']}.
            This list is called VocabularySecondLanguageLearning.

            
            Instructions:
            - Generate a multiple choice quiz with the following format: {str(format)}. This format is called drillJsonFormat
            - The quiz has {item_count} questions.
            - The question field must be in {instructional_language}.
            - The answers field must be in {target_language}.
            - The question field gives the meaning of a word or short phrase in {instructional_language}.
            - The four options in the answers field provide four possible words or short phrases in {target_language}.
            - The first option is always the correct word or phrase.
            - The wrong options (i.e., distractors) are roughly the same word count as the correct answer.
            - In the jsonData.answers array, each string will be fewer than 140 characters.

            Validate:
            - Your response is in drillJsonFormat.
            - Your response is valid JSON only.
            - There should be at least 4 options in the answers field.
            - answer[0] is the correct answer.
            - in the jsonData.answers[0] is the correct answer.
            - The correctAnswer field will be the correct answer and it should match the first option in the answers field.
            - The question field must be in {instructional_language}.
            - The answers field must be in {target_language}.
            - The questions are about words or short phrases from VocabularySecondLanguageLearning list.
            """.strip()

        DebugUtils.log_on_demand('build_prompt_for_multiple_choices', prompt, toggle=False)
        
        return prompt
    
    
    
    @staticmethod
    def build_prompt_for_grammar_multiple_choices(request_dto: RequestDataDto, target_language, instructional_language, level):
  
        cefr_map = PromptUtilsGeneric.get_cefr_map()
        level_int = int(level)
        cefr_level = cefr_map[level_int]
        format = JsonSampleUtils.multiple_choice_sample()
        item_count = request_dto.ai_task_inputs.get('item_count', 3)
        grammar_focus = request_dto.ai_task_inputs.get('grammar_focus', None)
        
        
        prompt = f"""
            ##Context:
            We are teaching  grammar to second language learners of {target_language} at CEFR level {cefr_level}.
            {PromptUtilsGeneric.cefr_explanation()}
            We are creating a fill in the blanks grammar multiple choice quiz. """
            
        if grammar_focus is not None:
            prompt += f" The focus of the lesson is {grammar_focus}. Select ONE sentence or phrase that uses {grammar_focus}."
        else:
            prompt += f" The learners have competency at **CEFR level {cefr_map[level]}** in {target_language}. Select ONE sentence or phrase that uses the grammar at **CEFR level {cefr_map[level]}**."
            
        prompt +=    f"""##Source Content:
            - The multiple choice quiz is based on the following content: {request_dto.ai_task_inputs['dialog_lines_for_generation']}.
            

            
            ##Instructions:
            ###Step 1: Select Syntax Structures
            - Select ONE grammar structure from the content that represents CEFR level {cefr_level} difficulty in {target_language}.
            """
        if grammar_focus is not None:
            prompt += f" The focus of the lesson is {grammar_focus}. Select ONE sentence or phrase that uses {grammar_focus}."
        else:
            prompt += f" The learners have competency at **CEFR level {cefr_map[level]}** in {target_language}. Select ONE sentence or phrase that uses the grammar at **CEFR level {cefr_map[level]}**."
         
        prompt+=f"""
            - The grammar structure you create will be called "GrammarExamplar"
            - Create {item_count} sentences using this "GrammarExamplar" structure.
            - Each sentence of the "GrammarExamplar" structure will be called "ItemPrompt"
            - Each "ItemPrompt" will have the SAME grammar structure as the "GrammarExamplar" structure.
               For example: "The man is a doctor. The woman is a doctor. They are doctors."
            - Each "ItemPrompt" will have different vocabulary from the "GrammarExamplar".
            - Each "ItemPrompt" will be in {target_language}.
            
            ###Step 2: Create Item Prompts
            - Remove a minimum of 2 consecutive words and a maximum of 3 consecutive words from each sentence you created and replace with three underscores per word ("___").
            - This will be the question/prompt of the multiple choice item.
            - The question/prompt should be in {target_language}.
            
            ###Step 3: Generate Options
            - The answers/options must be in {target_language}.
            - The four options provide four possible short phrases to fill in the blank.
            - The first option is always the correct phrase.
            - The three wrong options aka distractors are **grammatically** wrong if used to fill the blank. Use wrong word order, word form, word verb form, etc.
            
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
            - Each item prompt has the same grammar structure as the "GrammarExamplar" structure.
            - Each item is in {target_language}.
            - Each item has exactly 4 options.
            - Each item is unique.
            - Only the first option is correct.
            - The distractors are grammatically wrong. That is, the sentence must have wrong grammar if the distractor were used.
            """.strip()

        DebugUtils.log_on_demand('build_prompt_for_grammar_multiple_choices', prompt, toggle=False)
        
        return prompt
    
    @staticmethod
    def build_prompt_for_multiple_choices_dialog(request_dto: RequestDataDto, target_language, instructional_language, level):
        if int(level) > 4:
            instructional_language = target_language

        format = JsonSampleUtils.multiple_choice_sample()
        item_count = request_dto.ai_task_inputs.get('item_count', 3)
        content = request_dto.ai_task_inputs['dialog_lines_for_generation']
        content = content.replace('MALE_1', 'the man').replace('FEMALE_1', 'the woman')
        
        prompt = f"""
            Context:
            We are creating a comprehension multiple choice quiz for second language learners of {target_language}. 
            {PromptUtilsGeneric.generate_simplicity_statement(level)}
            The multiple choice quiz is based on the following content: {request_dto.ai_task_inputs['dialog_lines_for_generation']}.
            This list is called ContentSecondLanguageLearning.

            
            Instructions:
            - Generate a multiple choice quiz with the following format: {str(format)}. This format is called drillJsonFormat
            - The quiz has {item_count} questions.
            - The question field must be in {target_language}.
            - The answers field must be in {target_language}.
            - The question field asks a question about the content in {target_language}.
            - The four options in the answers field provide four possible and plausible answers in {target_language}.
            - The first option is always the correct option.
            - The remaining three options are incorrect.
            - The wrong options (i.e., distractors) are roughly the same word count as the correct answer.
            - The distractors are wrong, but plausible. They use related words and phrases from the content.
            - In the jsonData.answers array, each string will be fewer than 140 characters.

            Validate:
            - Your response is in drillJsonFormat.
            - Your response is valid JSON only.
            - There should be at least 4 options in the answers field.
            - answer[0] is the correct answer.
            - in the jsonData.answers[0] is the correct answer.
            - The correctAnswer field will be the correct answer and it should match the first option in the answers field.
            - The question field must be in {target_language}.
            - The answers field must be in {target_language}. They must be plausible answers. and use related words and phrases from the content.
            - The questions are information, ideas and concepts from ContentSecondLanguageLearning .
            """.strip()

        DebugUtils.log_on_demand('build_prompt_for_multiple_choices', prompt, toggle=False)
        
        return prompt
    
    
    @staticmethod
    def build_prompt_for_multiple_choices_reading_test(request_dto: RequestDataDto, target_language, instructional_language, level):

        format = JsonSampleUtils.multiple_choice_sample()
        item_count = request_dto.ai_task_inputs.get('item_count', 3)
        content = request_dto.ai_task_inputs.get('dialog_lines_for_generation', None)
        if content is None:
            content = request_dto.ai_task_inputs.get('source_material', None)
        content = content.replace('MALE_1', 'the man').replace('FEMALE_1', 'the woman')
        
        
        level_int = int(level)
        cefr_map = PromptUtilsGeneric.get_cefr_map()
        cefr_level = cefr_map[level_int]
        
        
        prompt = f"""
            Context:
            We are creating a comprehension multiple choice evaluation for second language learners of {target_language}. 
            The learners have competency at CEFR level {cefr_level}
            {PromptUtilsGeneric.cefr_explanation()}
            {PromptUtilsGeneric.generate_simplicity_statement(level)}
            The focus of the evaluation is to test the students understanding of main ideas in each paragraph.
            The multiple choice quiz is based on the following content: {content}.
            This list is called ContentSecondLanguageLearning.

            
            Instructions:
            - Generate a multiple choice quiz with the following format: {str(format)}. This format is called drillJsonFormat
            - The quiz has {item_count} questions.
            - The question field must be in {target_language}.
            - The answers field must be in {target_language}.
            - The question field asks a question about the meaning of a paragraph.
            - The four options in the answers field provide four possible and plausible answers in {target_language}.
            - The first option is always the correct option.
            - The remaining three options are incorrect.
            - The wrong options (i.e., distractors) are roughly the same word count as the correct answer.
            - The distractors are wrong, but plausible. They use related words and phrases from the content.
            - In the jsonData.answers array, each string will be fewer than 140 characters.

            Validate:
            - Your response is in drillJsonFormat.
            - Your response is valid JSON only.
            - There should be at least 4 options in the answers field.
            - answer[0] is the correct answer.
            - in the jsonData.answers[0] is the correct answer.
            - The correctAnswer field will be the correct answer and it should match the first option in the answers field.
            - The question field must be in {target_language}.
            - The answers field must be in {target_language}. They must be plausible answers. and use related words and phrases from the content.
            - The questions are information, ideas and concepts from ContentSecondLanguageLearning .
            """.strip()

        DebugUtils.log_on_demand('build_prompt_for_multiple_choices', prompt, toggle=False)
        
        return prompt
    
    @staticmethod
    def build_prompt_for_matching(request_dto, target_language, instructional_language, level):
        format = JsonSampleUtils.matching_set_sample()
        item_count =   request_dto.ai_task_inputs.get('item_count', 3)
        content = request_dto.ai_task_inputs['vocabularies_for_generation']
        content = content.replace('MALE_1', 'the man').replace('FEMALE_1', 'the woman')

        prompt = f"""
            Context:
            We are creating a vocabulary matching quiz. 
            {PromptUtilsGeneric.generate_simplicity_statement(level)}
            The matching  quiz is based on the following content: {request_dto.ai_task_inputs['vocabularies_for_generation']}.
            This list is called VocabularySecondLanguageLearning.
            There are two matching quiz formats:
            - Matching quiz format 1:
                - Select 4-6 words from VocabularySecondLanguageLearning.
                - The text field is one of the selected words.
                - The answer field gives the meaning of the text field in {instructional_language}.
            - Matching quiz format 2
                - Select 4-6 words from VocabularySecondLanguageLearning try to use different words not in the first set.
                - The text field gives the word or phrase in{instructional_language}. 
                - The answer field is the corresponding word.

            Instructions:
            - Generate a matching quiz with the following format: {str(format)}. This format is called drillJsonFormat
            - The quiz has {item_count} sets.
            - Each set has 4-6 questions
            - Maximum characters for prompt, i.e., text field, is 22
            - Maximum characters for option,  i.e., answer field, is 22
            - Two matching quiz sets will be of format 1. The remaining sets will be of format 2.
            - In the jsonData.questions array, each string will be fewer than 50 characters.

            Validate:
            - Your response is in drillJsonFormat.
            - Your response is valid JSON only.
            - Maximum characters for prompt, i.e., text field, is 22
            - Maximum characters for option, i.e., answer field, is 22
            - The phonetic pronunciation must be in correct format
            """.strip()
        
        return prompt
    
    @staticmethod
    def build_prompt_for_practice_what_you_know(request_dto: RequestDataDto, target_language, instructional_language, level):


        format = JsonSampleUtils.practice_what_you_know_sample()
        item_count = request_dto.ai_task_inputs.get('item_count', 3)
        level_map = PromptUtilsGeneric.get_cefr_map()
        cefr_level = level_map[level]
        timing = 60000
        if int(level) >= 4:
            timing = 120000
        content = request_dto.ai_task_inputs['dialog_lines_for_generation']
        content = content.replace('MALE_1', 'the man').replace('FEMALE_1', 'the woman')
        prompt = f"""
            Context:

            You are an expert second language teacher for {target_language} learners at CEFR level {cefr_level}: 
            Your class is focused on{request_dto.course_data.get('courseDescription', 'a specialist subject')} 
            The students are at {cefr_level}.
            Students are native speakers of {instructional_language}.
            We are creating questions that require an in depth spoken answer.
            
            Source Material:
            The questions are based on the following LessonContent: {content}.
            Questions should be at CEFR level {cefr_level}.
            Questions should be open (Who Why What When How)  and encourage an extended answer.
            Questions should be on topic of the class.
            Questions should elicit thoughts, feelings, opinions and ideas from the learners.
            Students are expected to speak for at {timing / 1000} seconds.
            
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
    

    
    