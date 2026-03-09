from apps.ai.api.dtos.generate_dialog_dto import GenerateDialogDto
from apps.ai.api.dtos.request_data_dto import RequestDataDto
from apps.ai.constants.enums import PlacementTestType, Usage
from apps.ai.prompts.prompt_utils_drills import PromptUtilsDrills
from apps.ai.utils.debug_utils import DebugUtils
from apps.ai.utils.file_reader_utils import FileReaderUtils
from apps.ai.utils.json_sample_utils import JsonSampleUtils
import random

from apps.ai.prompts.prompt_utils_generic import PromptUtilsGeneric
from apps.ai.utils.text_utils import TextUtils

class PromptUtilsDialog:

    @staticmethod
    def prompt_generate_dialog(request_dto: RequestDataDto, dialog_format=None):
        # Configuration and Setup
        dialog_content_config = FileReaderUtils.read_dialog_content_config()
        level = int(request_dto.course_data['level'])
        cefr_map = PromptUtilsGeneric.get_cefr_map()
        cefr_level = cefr_map[level]
        
        frequency = dialog_content_config['frequency'][str(level)]["max"]
        lines_count = dialog_content_config['dialog']['linesCount'][str(level)]['max']
        vocab_count = dialog_content_config['vocabulary']['newVocabularyCount'][str(level)]
        
        # Determine Instructional and Target Languages
        instructional_language = request_dto.course_data['instructionalLanguageName']
        if level > 4:
            instructional_language = request_dto.course_data['courseLanguageName']
        target_language = request_dto.course_data['courseLanguageName']
        
        simplicity_instruction = PromptUtilsGeneric.generate_simplicity_statement(level)
        
        # Default Dialog Format
        if dialog_format is None:
            dialog_format = JsonSampleUtils.dialog_format_sample()
        
        # Building the Prompt
        prompt = f"""
            **Context:**
            - **Target Language:** {target_language}
            - **Instructional Language:** {instructional_language}
            - **CEFR Level:** {cefr_level}

            **Task:**
            Generate a dialogue suitable for students at CEFR level {cefr_level} in {target_language}.
            {PromptUtilsGeneric.cefr_explanation()}

            **Instructions:**

            1. **L2 Language Learning Level:**
            - Ensure the dialogue is appropriate for L2 learners of {target_language} at CEFR level {cefr_level}.

            2. **Dialogue Structure:**
            - **Participants:** Generate a dialogue between 2 characters. 
            - **Lines Count:** The dialogue should consist of exactly {lines_count} lines.
            - **Topic:** The dialogue topic is "{request_dto.ai_task_inputs['lesson_content']}".
            - **Context:** Summarize the context based on the following: {request_dto.ai_task_inputs['context']}
                - If possible, incorporate the specified genders from the context.
            - **Language Usage:** 
                - The students are studying {target_language} as a second language.
                - Use {target_language} exclusively to generate the dialogue content.

            3. **Vocabulary Integration:**
            {PromptUtilsDialog.prompt_vocabulary_for_dialog(vocab_count, cefr_level, instructional_language, target_language,simplicity_instruction, level)}

            4. **Output Formatting:**
            - Respond with the following JSON format, referred to as `DialogJsonFormat`:
                {dialog_format}
            - **Structure Requirements:**
                - Each `line` field contains a dialogue line for each character without showing the character's name at the beginning.
                - Ensure the dialogue has exactly {lines_count} lines.
                - Ensure each dialog line has an index.
                - Ensure each vocabulary item has an index.
                - Ensure each vocabulary item is in {target_language}.
                - The JSON must be valid and adhere strictly to the `DialogJsonFormat` specifications.
                - Do not include any extra or redundant information outside the specified format.

            **Additional Instructions:**
            - {simplicity_instruction}
            - Ensure all generated content is grammatically correct and contextually appropriate.
            - Avoid unnecessary complexity in language to match the CEFR level requirements.

            **Example Dialog Format:**
            {JsonSampleUtils.dialog_format_sample()}
            """

        DebugUtils.log_on_demand('prompt_generate_dialog_without_dialog_lines', prompt, toggle=False)
        return prompt
    
    @staticmethod
    def prompt_generate_pronunciation_dialog(request_dto: RequestDataDto, dialog_format=None):
        # Configuration and Setup
        dialog_content_config = FileReaderUtils.read_dialog_content_config()
        level = int(request_dto.course_data['level'])
        cefr_map = PromptUtilsGeneric.get_cefr_map()
        cefr_level = cefr_map[level]
        
        frequency = dialog_content_config['frequency'][str(level)]["max"]
        lines_count = dialog_content_config['dialog']['linesCount'][str(level)]['max']
        vocab_count = dialog_content_config['vocabulary']['newVocabularyCount'][str(level)]
        
        # Determine Instructional and Target Languages
        instructional_language = request_dto.course_data['instructionalLanguageName']
        if level > 4:
            instructional_language = request_dto.course_data['courseLanguageName']
        target_language = request_dto.course_data['courseLanguageName']
        
        simplicity_instruction = PromptUtilsGeneric.generate_simplicity_statement(level)
        
        # Default Dialog Format
        if dialog_format is None:
            dialog_format = JsonSampleUtils.dialog_format_sample()
        
        # Building the Prompt with pronunciation focus
        prompt = f"""
            **Context:**
            - **Target Language:** {target_language}
            - **Instructional Language:** {instructional_language}
            - **CEFR Level:** {cefr_level}

            **Task:**
            Generate a dialogue suitable for pronunciation practice for students at CEFR level {cefr_level} in {target_language}.
            {PromptUtilsGeneric.cefr_explanation()}

            **Instructions:**

            1. **L2 Language Learning Level:**
            - Ensure the dialogue is appropriate for L2 learners of {target_language} at CEFR level {cefr_level}.

            2. **Dialogue Structure:**
            - **Participants:** Generate a dialogue between 2 characters. 
            - **Lines Count:** The dialogue should consist of exactly {lines_count} lines.
            - **Topic:** The dialogue topic is "{request_dto.ai_task_inputs['lesson_content']}".
            - **Context:** Summarize the context based on the following: {request_dto.ai_task_inputs['context']}
                - If possible, incorporate the specified genders from the context.
            - **Language Usage:** 
                - The students are studying {target_language} as a second language.
                - Use {target_language} exclusively to generate the dialogue content.
            - **Pronunciation Focus:**
                - Include words with challenging pronunciation patterns for learners
                - Include minimal pairs when appropriate (e.g., ship/sheep, light/right)
                - Include words with different stress patterns
                - Include common phonetic challenges for non-native speakers

            3. **Vocabulary Integration:**
            {PromptUtilsDialog.prompt_vocabulary_for_dialog(vocab_count, cefr_level, instructional_language, target_language,simplicity_instruction, level)}
            - **Pronunciation-Focused Vocabulary:**
                - Prioritize words that highlight pronunciation challenges
                - Include words with varied stress patterns
                - Include phonetically similar words to practice distinction

            4. **Output Formatting:**
            - Respond with the following JSON format, referred to as `DialogJsonFormat`:
                {dialog_format}
            - **Structure Requirements:**
                - Each `line` field contains a dialogue line for each character without showing the character's name at the beginning.
                - Ensure the dialogue has exactly {lines_count} lines.
                - Ensure each dialog line has an index.
                - Ensure each vocabulary item has an index.
                - Ensure each vocabulary item is in {target_language}.
                - The JSON must be valid and adhere strictly to the `DialogJsonFormat` specifications.
                - Do not include any extra or redundant information outside the specified format.

            **Additional Instructions:**
            - {simplicity_instruction}
            - Ensure all generated content is grammatically correct and contextually appropriate.
            - Ensure the dialogue naturally incorporates pronunciation practice opportunities.
            - Focus on clear, natural speech patterns suitable for pronunciation learning.

            **Example Dialog Format:**
            {JsonSampleUtils.dialog_format_sample()}
            """

        DebugUtils.log_on_demand('prompt_generate_pronunciation_dialog', prompt, toggle=False)
        return prompt
    
    @staticmethod
    def _calculate_paragraph_count(level: int):
        if level == 1:
            return 3
        elif level == 2:
            return 4
        elif level == 3:
            return 6
        elif level == 4:
            return 7
        elif level == 5:
            return 9
        else:
            return 11
        
        
    
    @staticmethod
    def prompt_generate_reading(request_dto: RequestDataDto, dialog_format=None):
        # Configuration and Setup
        dialog_content_config = FileReaderUtils.read_dialog_content_config()
        level = int(request_dto.course_data['level'])
        cefr_map = PromptUtilsGeneric.get_cefr_map()
        cefr_level = cefr_map[level]
        
        paragraph_count = PromptUtilsDialog._calculate_paragraph_count(level)
        vocab_count = dialog_content_config['vocabulary']['newVocabularyCount'][str(level)]
        
        # Determine Instructional and Target Languages
        instructional_language = request_dto.course_data['instructionalLanguageName']
        if level > 4:
            instructional_language = request_dto.course_data['courseLanguageName']
        target_language = request_dto.course_data['courseLanguageName']
        
        simplicity_instruction = PromptUtilsGeneric.generate_simplicity_statement(level)
        
        # Default Dialog Format
        if dialog_format is None:
            dialog_format = JsonSampleUtils.dialog_format_sample()
        
        # Building the Prompt
        prompt = f"""
            **Context:**
            - **Target Language:** {target_language}
            - **Instructional Language:** {instructional_language}
            - **CEFR Level:** {cefr_level}

            **Task:**
            Generate a reading passage suitable for students at CEFR level {cefr_level} in {target_language}.
            The passage will be an exemplar of the genre specified in the topic.
            {PromptUtilsGeneric.cefr_explanation()}

            **Instructions:**

            1. **L2 Language Learning Level:**
            - Ensure the reading passage is appropriate for L2 learners of {target_language} at CEFR level {cefr_level}.
            
            2. **Text Structure:**
            - **Paragraph Count:** The passage should consist of exactly {paragraph_count} paragraphs.
            - **Sentence Count:** Each paragraph should consist of 4 to 6 sentences.
            - **Topic:** The reading passage topic is "{request_dto.ai_task_inputs['context']}".
            - **Language Usage:** 
                - The students are studying {target_language} as a second language.
                - Use {target_language} exclusively to generate the reading passage content.

            3. **Vocabulary Integration:**
            {PromptUtilsDialog.prompt_vocabulary_for_dialog(vocab_count, cefr_level, instructional_language, target_language,simplicity_instruction, level)}

            4. **Output Formatting:**
            - Respond with the following JSON format, referred to as `DialogJsonFormat`:
                {dialog_format}
            - **Structure Requirements:**
                - Each `line` field represents a paragraph.
                - Hence the passage has exactly {paragraph_count} paragraphs.
                - Ensure each paragraph (represented as 'line' in DialogJsonFormat) has an index.
                - Ensure each vocabulary item has an index.
                - Ensure each vocabulary value is in {target_language}.
                - Remove all markdown formatting from the output.
                - The JSON must be valid and adhere strictly to the `DialogJsonFormat` specifications.
                - Do not include any extra or redundant information outside the specified format.

            **Additional Instructions:**
            - {simplicity_instruction}
            - Ensure all generated content is grammatically correct and contextually appropriate.
            - Avoid unnecessary complexity in language. Match the CEFR level requirements for {cefr_level}.

            **Example Reading Passage Format:**
            {JsonSampleUtils.dialog_format_sample()}
            """

        DebugUtils.log_on_demand('prompt_generate_dialog_without_dialog_lines', prompt, toggle=False)
        return prompt
    
    @staticmethod
    def lesson_or_review_instruction(request_dto: RequestDataDto):
        if request_dto.ai_task_inputs.get('include_previous_lessons', False) == True:
            return """
            The exam is an end of lesson exam
            Use the source material to create a similar text using the same context, topic, syntax and vocabulary. 
            However, the passage you create will have a different meaning to the source material.
            """
        else:
            """
            The exam is a test of previous lessons in the same course.
            The source material includes a compilation of texts from previously learned lessons.
            Use the source material to create a similar text using  context, topic, syntax and vocabulary from previous lessons. 
            However, the text you create must have a different meaning to the source material.
            The text you create will have a coherent overall meaning and purpose.
            """
        
    
    @staticmethod
    def prompt_generate_lesson_evaluation_reading(request_dto: RequestDataDto):
        # Configuration and Setup
        dialog_content_config = FileReaderUtils.read_dialog_content_config()
        level = int(request_dto.course_data['level'])
        cefr_map = PromptUtilsGeneric.get_cefr_map()
        cefr_level = cefr_map[level]
        
        paragraph_count = PromptUtilsDialog._calculate_paragraph_count(level)
        vocab_count = dialog_content_config['vocabulary']['newVocabularyCount'][str(level)]
        
        # Determine Instructional and Target Languages
        instructional_language = request_dto.course_data['instructionalLanguageName']
        if level > 4:
            instructional_language = request_dto.course_data['courseLanguageName']
        target_language = request_dto.course_data['courseLanguageName']
        
        simplicity_instruction = PromptUtilsGeneric.generate_simplicity_statement(level)
        
        # Default Dialog Format

        dialog_format = JsonSampleUtils.dialog_format_sample()
        
        # Building the Prompt
        prompt = f"""
        
        
            ***Source Material:***
            {request_dto.ai_task_inputs['source_material']}
            
            ***Core LessonFocus:***
            {request_dto.ai_task_inputs.get('core_focus', f"CEFR level {cefr_level}")}
            
            ***Context:***
            You are writing an examination passage for students learning {target_language} as a second language.
            
            {PromptUtilsDialog.lesson_or_review_instruction(request_dto)}
            - **Target Language:** {target_language}
            - **Instructional Language:** {instructional_language}
            - **CEFR Level:** {cefr_level}

            **Task:**
            Generate a reading passage suitable for students at CEFR level {cefr_level} in {target_language}.
            {PromptUtilsGeneric.cefr_explanation()}

            **Instructions:**

            1. **L2 Language Learning Level:**
            - Ensure the reading passage is appropriate for L2 learners of {target_language} at CEFR level {cefr_level}.
            
            2. **Text Structure:**
            - **Paragraph Count:** The passage should consist of exactly {paragraph_count} paragraphs.
            - **Sentence Count:** Each paragraph should consist of 4 to 6 sentences.
            - **Topic:** The reading passage topic is "{request_dto.ai_task_inputs['lesson_content']}".
            - **Language Usage:** 
                - The students are studying {target_language} as a second language.
                - Use {target_language} exclusively to generate the reading passage content.

            3. **Vocabulary Integration:**
            {PromptUtilsDialog.prompt_vocabulary_for_dialog(vocab_count, cefr_level, instructional_language, target_language,simplicity_instruction, level)}

            4. **Output Formatting:**
            - Respond with the following JSON format, referred to as `DialogJsonFormat`:
                {dialog_format}
            - **Structure Requirements:**
                - Each `line` field represents a paragraph.
                - Hence the passage has exactly {paragraph_count} paragraphs.
                - Ensure each paragraph (represented as 'line' in DialogJsonFormat) has an index.
                - Ensure each vocabulary item has an index.
                - Ensure each vocabulary item is in {target_language}.
                - Remove all markdown formatting from the output.
                - The JSON must be valid and adhere strictly to the `DialogJsonFormat` specifications.
                - Do not include any extra or redundant information outside the specified format.

            **Additional Instructions:**
            - {simplicity_instruction}
            - Ensure all generated content is grammatically correct and contextually appropriate.
            - Avoid unnecessary complexity in language. Match the CEFR level requirements for {cefr_level}.

            **Example Reading Passage Format:**
            {JsonSampleUtils.dialog_format_sample()}
            """

        DebugUtils.log_on_demand('prompt_generate_dialog_without_dialog_lines', prompt, toggle=False)
        return prompt
    
    @staticmethod
    def prompt_identify_core_content(request_dto: RequestDataDto):
        # Configuration and Setup
        target_language = request_dto.course_data['courseLanguageName']

        level = int(request_dto.course_data['level'])
        cefr_map = PromptUtilsGeneric.get_cefr_map()
        cefr_level = cefr_map[level]
        
        source_material = request_dto.ai_task_inputs.get('source_material', None )
        if not source_material:
            source_material = request_dto.ai_task_inputs.get('dialog_lines', '')

        prompt = f"""
        You are developng a lesson for CEFR level {cefr_level} in {target_language} as a second language.
        Analyze the source material below and identify the top 10 grammar concepts and top 15 vocabulary items that CEFR level {cefr_level} learners need to know.
        Return the results in the following JSON format:
        {JsonSampleUtils.core_language_objectives_format_sample()}
        
        Source Material:
        {source_material}
         
        Output:
         Only return the JSON format, do not include any other text.
        """

        DebugUtils.log_on_demand('prompt_identify_core_content', prompt, toggle=False)
        return prompt
    
    
    
    @staticmethod
    def prompt_generate_reading_with_extant_text(request_dto: RequestDataDto, segment_count = 1,  dialog_format = None):
        _dialog_format = dialog_format or JsonSampleUtils.dialog_format_sample()
        dialog_content_config = FileReaderUtils.read_dialog_content_config()
        level = request_dto.course_data['level']
        level_int = int(level)
        
        
        # Get configuration settings
        instructional_language = request_dto.course_data['instructionalLanguageName']
        target_language = request_dto.course_data['courseLanguageName']
        vocab_count_total = dialog_content_config['vocabulary']['newVocabularyCount'][str(level)]
        vocab_count = int(vocab_count_total) // segment_count
        cefrLevel = PromptUtilsGeneric.get_cefr_map()[level_int]
        
        # For advanced levels, use target language for instruction
        if level_int > 3:
            instructional_language = target_language

        simplicity_instruction = PromptUtilsGeneric.generate_simplicity_statement(level)
        
        lines = []
        for line in request_dto.ai_task_inputs['dialog_lines']:
            text = line.get('text') if isinstance(line, dict) else line
            if text is None:
                continue
            cleaned_line = TextUtils.remove_markdown_formatting(str(text))
            lines.append(cleaned_line)

        _prompt = f'''
        # Task: Reading passage Generation with Vocabulary
        - Below you will see a reading passage from a lesson in {target_language}.
        - You will copy the entire text to the output.
        - {PromptUtilsGeneric.cefr_explanation()}
        - You will select appropriate CEFR level {cefrLevel} vocabulary items based on the dialog content.
        - You will output in the required OutputJsonFormat specified below.
        
        ##Input Format
        Input is an array of strings.
        Input Name: InputStringArray
        
        ##Output Format
        - Use exactly this JSON structure: {_dialog_format}
        - Format name: OutputJsonFormat
        - Response must be valid JSON
        - The context field is a two sentence summary of the dialog.
        - Do not include any additional text or explanations outside the JSON
        
        ##Part 1: Copy text verbatim
        - The input text, InputStringArray, is an array of strings. Each array element can be considered a paragraph.
        - Do not copy timestamps from the input text.
        - Do not include lines that only include timestamps or numeric values.
        - Maintain the current paragraphs.
        - Speaker id is the same for each line element. It can be MALE_1 or FEMALE_1, but you cannot use both
        - Gender must match speaker id. Only one gender is allowed in the entire output.
        - Be sure that the entire input text is present in the output lines array.

        ##Part 2: Vocabulary Requirements
        {PromptUtilsDialog.prompt_vocabulary_for_dialog(vocab_count, cefrLevel, instructional_language, target_language, simplicity_instruction, level_int)}
        
        ##Validation
        - The entire input text is present in the output lines array.
        - Verify each line of the input was processed
        - Confirm last line of the input is included in the output
        - Confirm all input text is included in the output.
        - Ensure all vocabulary items are appropriate for CEFR level {cefrLevel}
        - The introduction field is present in the OutputJsonFormat output.
        
        ##Here is the provided InputStringArray text content:
       - Use the provided pargraphs from InputStringArray: {lines}

        '''

        DebugUtils.log_on_demand('prompt_generate_dialog_with_dialog_lines', _prompt, toggle=False)
        
        return _prompt  
    
    @staticmethod
    def prompt_generate_vocabulary_with_extant_lines(request_dto: RequestDataDto, segment_count = 1,  dialog_format = None):
        _vocab_format = dialog_format or JsonSampleUtils.vocab_format_sample()
        dialog_content_config = FileReaderUtils.read_dialog_content_config()
        level = request_dto.course_data['level']
        level_int = int(level)
        
        # Get configuration settings
        instructional_language = request_dto.course_data['instructionalLanguageName']
        target_language = request_dto.course_data['courseLanguageName']
        vocab_count_total = dialog_content_config['vocabulary']['newVocabularyCount'][str(level)]
        if request_dto.course_data['usage'] == Usage.SHORTS_COURSE.value:
            vocab_count_total = 10
        vocab_count = int(vocab_count_total) // segment_count
        cefrLevel = PromptUtilsGeneric.get_cefr_map()[level_int]
        
        # For advanced levels, use target language for instruction
        native_speaker_language = instructional_language
        if level_int > 4:
            instructional_language = target_language

        simplicity_instruction = PromptUtilsGeneric.generate_simplicity_statement(level)

        _prompt = f"""
        #Task:  Vocabulary Generation
        - You are teaching a lesson for CEFR level {cefrLevel} in {target_language} as a second language.
        {PromptUtilsGeneric.cefr_explanation()}
        - The students are native speakers of {native_speaker_language}.
        - Below you will see a monologue from a lesson in {target_language}.
        - You will select {vocab_count} appropriate CEFR level {cefrLevel} vocabulary items based on the dialog content.
        - You will output in the required OutputJsonFormat specified below.
 
        ##Input Format
        Input is an array of lines from a text.
        
        ##Output Format
        - Use exactly this JSON structure: {_vocab_format}
        - Format name: OutputJsonFormat
        - Response must be valid JSON
        - Do not include any additional text or explanations outside the JSON
        
        ##Vocabulary Requirements
        
        {PromptUtilsDialog.prompt_vocabulary_for_dialog(vocab_count, cefrLevel, instructional_language, target_language, simplicity_instruction, level_int)}

        ##Validation
        - Ensure all vocabulary items in vocabularies.data are appropriate for CEFR level {cefrLevel}
        - Ensure all elements in the vocabularies.data array are objects with the appropriate fields specified in the OutputJsonFormat
        - Ensure all elements in each vocabularies.data array are objects with the appropriate fields specified in the OutputJsonFormat
        - Ensure all elements in each vocabularies.data array has a jsonData object with the appropriate fields specified in the OutputJsonFormat
        - The introduction field is present in the OutputJsonFormat output.
        
        ##Here is the provided InputStringArray text content:
       - Use the select the appropriate vocabulary items from InputStringArray: {request_dto.ai_task_inputs['dialog_lines']}

        """

        DebugUtils.log_on_demand('prompt_generate_vocabulary_with_extant_lines', _prompt, toggle=False)
        
        return _prompt
        
        
    @staticmethod
    def prompt_generate_pronounciation_vocabulary_with_extant_lines(request_dto: RequestDataDto, segment_count = 1,  dialog_format = None):
        _vocab_format = dialog_format or JsonSampleUtils.vocab_format_sample()
        dialog_content_config = FileReaderUtils.read_dialog_content_config()
        level = request_dto.course_data['level']
        level_int = int(level)
        
        # Get configuration settings
        instructional_language = request_dto.course_data['instructionalLanguageName']
        target_language = request_dto.course_data['courseLanguageName']
        vocab_count_total = dialog_content_config['vocabulary']['newVocabularyCount'][str(level)]
        if request_dto.course_data['usage'] == Usage.SHORTS_COURSE.value:
            vocab_count_total = 10
        vocab_count = int(vocab_count_total) // segment_count
        cefrLevel = PromptUtilsGeneric.get_cefr_map()[level_int]
        
        # For advanced levels, use target language for instruction
        native_speaker_language = instructional_language
        if level_int > 4:
            instructional_language = target_language

        simplicity_instruction = PromptUtilsGeneric.generate_simplicity_statement(level)

        _prompt = f"""
        #Task:  Vocabulary Generation
        - You are teaching a pronounciation lesson for CEFR level {cefrLevel} in {target_language} as a second language.
        {PromptUtilsGeneric.cefr_explanation()}
        - The students are native speakers of {native_speaker_language}.
        - Below you will see a monologue from a lesson in {target_language}.
        - You will select {vocab_count} appropriate CEFR level {cefrLevel} simple words or morphemes  based on the content.
        - You will output in the required OutputJsonFormat specified below.
 
        ##Input Format
        Input is an array of lines from a text.
        
        ##Output Format
        - Use exactly this JSON structure: {_vocab_format}
        - Format name: OutputJsonFormat
        - Response must be valid JSON
        - Do not include any additional text or explanations outside the JSON
        
        ##Vocabulary Requirements
        
        {PromptUtilsDialog.prompt_vocabulary_for_dialog(vocab_count, cefrLevel, instructional_language, target_language, simplicity_instruction, level_int)}

        ##Validation
        - Ensure all vocabulary items in vocabularies.data are appropriate for pronounciation practice
        - Ensure all elements in the vocabularies.data array are objects with the appropriate fields specified in the OutputJsonFormat
        - Ensure all elements in each vocabularies.data array are objects with the appropriate fields specified in the OutputJsonFormat
        - Ensure all elements in each vocabularies.data array has a jsonData object with the appropriate fields specified in the OutputJsonFormat
        - The introduction field is present in the OutputJsonFormat output.
        
        ##Here is the provided InputStringArray text content:
       - Use the select the appropriate vocabulary items from InputStringArray: {request_dto.ai_task_inputs['dialog_lines']}

        """

        DebugUtils.log_on_demand('prompt_generate_vocabulary_with_extant_lines', _prompt, toggle=False)
        
        return _prompt
    
    @staticmethod
    def prompt_generate_monolog_with_extant_lines(request_dto: RequestDataDto, segment_count = 1,  dialog_format = None):
        _dialog_format = dialog_format or JsonSampleUtils.dialog_format_sample()
        dialog_content_config = FileReaderUtils.read_dialog_content_config()
        level = request_dto.course_data['level']
        level_int = int(level)
        
        # Get configuration settings
        instructional_language = request_dto.course_data['instructionalLanguageName']
        target_language = request_dto.course_data['courseLanguageName']
        cefrLevel = PromptUtilsGeneric.get_cefr_map()[level_int]
        
        # For advanced levels, use target language for instruction
        if level_int > 3:
            instructional_language = target_language

        simplicity_instruction = PromptUtilsGeneric.generate_simplicity_statement(level)

        _prompt = f"""
        # Task: Monolog Generation with Vocabulary
        - Below you will see a monologue from a lesson in {target_language}.
        - You will copy the entire text to the output.
        - {PromptUtilsGeneric.cefr_explanation()}
        - You will select appropriate CEFR level {cefrLevel} vocabulary items based on the dialog content.
        - You will output in the required OutputJsonFormat specified below.
        
        ##Input Format
        Input is an array of strings.
        Input Name: InputStringArray
        
        ##Output Format
        - Use exactly this JSON structure: {_dialog_format}
        - Ensure to include the vocabularies and dialog content in the output.
        - Format name: OutputJsonFormat
        - Response must be valid JSON
        - The context field is a two sentence summary of the dialog.
        - Do not include any additional text or explanations outside the JSON
        
        ##Part 1: Copy text verbatim
        - The input text, InputStringArray, is an array of strings. Each array element can be considered a line of text.
        - For each line, create one or more line elements in the OutputJsonFormat,
        - Do not copy timestamps from the input text.
        - Do not include lines that only include timestamps or numeric values.
        - For any content exceeding 200 characters: Split at natural break points (comma or period) to create additional line elements in the output.
        - Content field in the output is a 200 character or less segment of the input text.
        - Speaker id is the same for each line element. It can be MALE_1 or FEMALE_1, but you cannot use both
        - Gender must match speaker id. Only one gender is allowed in the entire output.
        - Be sure that the entire input text is present in the output lines array.
        - vocabularies must be an empty object.
        
        ##Validation
        - Lines greater than 150 chars have been split into two or more line elements at commas or periods.
        - The entire input text is present in the output lines array.
        - Verify each line of the input was processed
        - Confirm last line of the input is included in the output
        - Confirm all input text is included in the output.
        
        - The introduction field is present in the OutputJsonFormat output.
        
        ##Here is the provided InputStringArray text content:
       - Use the provided lines from InputStringArray: {request_dto.ai_task_inputs['dialog_lines']}

        """

        DebugUtils.log_on_demand('prompt_generate_monolog_with_extant_lines', _prompt, toggle=False)
        
        return _prompt
    
    @staticmethod
    def prompt_generate_dialog_with_extant_lines(request_dto: RequestDataDto, segment_count:int = 1, dialog_format = None):
        _dialog_format = dialog_format
        dialog_content_config = FileReaderUtils.read_dialog_content_config()
        level = request_dto.course_data['level']
        frequency = dialog_content_config['frequency'][str(level)]["max" ]

        instructional_language = request_dto.course_data['instructionalLanguageName']
        target_language = request_dto.course_data['courseLanguageName']
        vocab_count_total = dialog_content_config['vocabulary']['newVocabularyCount'][str(level)]
        vocab_count = int(vocab_count_total) // segment_count

        cefr_map= PromptUtilsGeneric.get_cefr_map()
        level_int = int(level)
        cefrLevel = cefr_map[level_int] 

        if request_dto.course_data['level'] > 3:
            instructional_language = target_language

        simplicity_instruction = PromptUtilsGeneric.generate_simplicity_statement(level)

        if _dialog_format is None:
            _dialog_format = JsonSampleUtils.dialog_format_sample()

        _prompt = PromptUtilsGeneric.get_word_frequency_statement(frequency, target_language)

        _prompt += f"""Generate a dialog and return in this json format {_dialog_format}. This json format is called DialogJsonFormat
        There are two speakers. The first speaker is female. The second speaker is male
        Just copy all items in array {request_dto.ai_task_inputs['dialog_lines']} to the lines field in DialogJsonFormat without changing anything. Do not translate the content. 
        Each dialog line item should have gender and speaker_id as json field based on """

        _prompt += PromptUtilsDialog.prompt_vocabulary_for_dialog(vocab_count, cefrLevel, instructional_language, target_language, simplicity_instruction, level_int)

        _prompt += f"""The response should follow the format below.. 
        The format is: {_dialog_format}.. 
        This format is called DialogJsonFormat 
        Respond only with the DialogJsonFormat JSON string format. Do not change the format. Do not respond with extra, redundant information. Ensure the json is valid json."""

        DebugUtils.log_on_demand('prompt_generate_dialog_with_dialog_lines', _prompt, toggle=False)

        return _prompt
    
    
    @staticmethod
    def prompt_generate_test_dialog_with_dialog_lines(request_dto: RequestDataDto, segment_count:int = 1):
        level = request_dto.course_data['level']

        target_language = request_dto.course_data['courseLanguageName']
        instructional_language = request_dto.course_data['instructionalLanguageName']

        cefr_map= PromptUtilsGeneric.get_cefr_map()
        level_int = int(level)
        cefrLevel = cefr_map[level_int] 
        source_material = request_dto.ai_task_inputs.get('dialog_lines', None)
        if source_material is None:
            source_material = request_dto.ai_task_inputs['source_material']



        dialog_format = JsonSampleUtils.dialog_format_sample()

        _prompt = f"""
        
        ***Source Material:***
        {source_material}
        
        ***Context:***
        You are writing an end of lesson exam for students learning {target_language} as a second language.
        The exam will include a dialog between two characters.
        Use the source material dialog to create a similar dialog using the same context, syntax and vocabulary. 
        However, the dialog you create will have a different meaning to the source dialog.
        
        ***Dialog Instructions:***
        The dialog should be appropriate for students at CEFR level {cefrLevel}. {PromptUtilsGeneric.cefr_explanation()}
        There will be two speakers. The first speaker is female. The second speaker is male" 
        Each dialog line will be no more than 150 characters. 
        Use the source material dialog to create a similar dialog using the same context, syntax and vocabulary. 
        However, the dialog you create will have a different meaning to the source dialog.
        
        ***Vocabulary Instructions:***

        Each vocabularies field teaches a word or phrase in {target_language} from the dialog.
        Create 10 {target_language} vocabulary fields
        Select ONLY vocabulary in the source material
        Select vocabulary in the source material that is suited to CEFR level {cefrLevel}.
        if the target language = {target_language} and instructional language  {instructional_language} are not the same, then the explanation for each item in vocabularies field must be a translation in {instructional_language}, otherwise it must be in {instructional_language}.
        For vocabulary part_of_speech field, ONLY use one of the following: {JsonSampleUtils.parts_of_speech()}
        
        ***Output***
        The response should follow the format below.
        The format must be: {dialog_format}. This format is called DialogJsonFormat.
        The context field is a two sentence summary of the dialog.
        
        Respond only with the DialogJsonFormat JSON string format. Do not change the format. Do not respond with extra, redundant information. Ensure the json is valid json.
        
        """

        

        DebugUtils.log_on_demand('prompt_generate_test_dialog_with_dialog_lines', _prompt, toggle=False)

        return _prompt
    
    @staticmethod
    def prompt_generate_test_monolog_with_monolog_lines(request_dto: RequestDataDto, segment_count:int = 1):
        level = request_dto.course_data['level']

        target_language = request_dto.course_data['courseLanguageName']
        instructional_language = request_dto.course_data['instructionalLanguageName']

        cefr_map= PromptUtilsGeneric.get_cefr_map()
        level_int = int(level)
        cefrLevel = cefr_map[level_int] 
        source_material = request_dto.ai_task_inputs.get('dialog_lines', None)
        if source_material is None:
            source_material = request_dto.ai_task_inputs['source_material']



        dialog_format = JsonSampleUtils.dialog_format_sample()

        _prompt = f"""
        
        ***Source Material:***
        {source_material}
        
        ***Context:***
        You are writing an end of lesson exam for students learning {target_language} as a second language.
        The exam will include a spoken presentation.
        Use the source material dialog to create a new spoken presentation/monolog using the same context, syntax and vocabulary. 
        However, the presentation you create will have a different meaning to the source presentation.
        
        ***Presentation Instructions:***
        The presentation should be appropriate for students at CEFR level {cefrLevel}. {PromptUtilsGeneric.cefr_explanation()}
        There will be one speaker." 
        Each line will be no more than 200 characters. 
        Use the source material to create a similar presentation/monolog using the same context, syntax and vocabulary. 
        However, the presentation/monolog you create will have a different meaning to the source presentation/monolog.
        
        ***Vocabulary Instructions:***

        Each vocabularies field teaches a word or phrase in {target_language} from the dialog.
        Create 10 {target_language} vocabulary fields
        Select ONLY vocabulary in the source material
        Select vocabulary in the source material that is suited to CEFR level {cefrLevel}.
        if the target language = {target_language} and instructional language = {instructional_language} are not the same, then the explanation for each item in vocabularies field must be a translation in {instructional_language}, otherwise it must be in {instructional_language}.
        For vocabulary part_of_speech field, ONLY use one of the following: {JsonSampleUtils.parts_of_speech()}
        
        ***Output***
        The response should follow the format below.
        The format must be: {dialog_format}. This format is called DialogJsonFormat.
        The context field is a two sentence summary of the dialog.
        
        Respond only with the DialogJsonFormat JSON string format. Do not change the format. Do not respond with extra, redundant information. Ensure the json is valid json.
        
        """

        DebugUtils.log_on_demand('prompt_generate_test_dialog_with_dialog_lines', _prompt, toggle=False)

        return _prompt
    
    @staticmethod
    def prompt_generate_evaluation_dialog(request_dto: RequestDataDto, segment_count:int = 1):
        level = request_dto.course_data['level']

        target_language = request_dto.course_data['courseLanguageName']
        instructional_language = request_dto.course_data['instructionalLanguageName']

        cefr_map= PromptUtilsGeneric.get_cefr_map()
        level_int = int(level)
        cefrLevel = cefr_map[level_int] 


        dialog_format = JsonSampleUtils.dialog_format_sample()

        _prompt = f"""
        
        ***Source Material:***
        {request_dto.ai_task_inputs['source_material']}
        
        ***Core LessonFocus:***
        {request_dto.ai_task_inputs.get('core_focus', f"CEFR level {cefrLevel}")}
        
        ***Context:***
        You are writing an examination passage for students learning {target_language} as a second language.
        The passage will be a dialog between two characters.
        {PromptUtilsDialog.lesson_or_review_instruction(request_dto)}
        
        ***Dialog Instructions:***
        The dialog should be appropriate for students at CEFR level {cefrLevel}. {PromptUtilsGeneric.cefr_explanation()}
        There will be two speakers. The first speaker is female. The second speaker is male" 
        Each dialog line will be no more than 150 characters. 
        Use the source material dialog to create a similar dialog using the same context, syntax and vocabulary. 
        However, the dialog you create will have a different meaning to the source dialog.
        
        ***Vocabulary Instructions:***

        Each vocabularies field teaches a word or phrase in {target_language} from the dialog.
        Create 10 {target_language} vocabulary fields
        Select vocabulary suited to CEFR level {cefrLevel}.
        if the target language = {target_language} and instructional language = {instructional_language} are not the same, then the explanation for each item in vocabularies field must be a translation in {instructional_language}, otherwise it must be in {instructional_language}.
        For vocabulary part_of_speech field, ONLY use one of the following: {JsonSampleUtils.parts_of_speech()}
        
        ***Output***
        The response should follow the format below.
        The format must be: {dialog_format}. This format is called DialogJsonFormat.
        The context field is a two sentence summary of the dialog.
        
        Respond only with the DialogJsonFormat JSON string format. Do not change the format. Do not respond with extra, redundant information. Ensure the json is valid json.
        
        """
        DebugUtils.log_on_demand('prompt_generate_test_dialog', _prompt, toggle=False)

        return _prompt
    
    @staticmethod
    def prompt_generate_evaluation_monolog(request_dto: RequestDataDto, segment_count:int = 1):
        level = request_dto.course_data['level']

        target_language = request_dto.course_data['courseLanguageName']
        instructional_language = request_dto.course_data['instructionalLanguageName']

        cefr_map= PromptUtilsGeneric.get_cefr_map()
        level_int = int(level)
        cefrLevel = cefr_map[level_int] 
        number_of_items = request_dto.ai_task_inputs.get('number_of_items', 25)


        dialog_format = JsonSampleUtils.dialog_format_sample()

        _prompt = f"""
        
        ***Source Material:***
        {request_dto.ai_task_inputs['source_material']}
        
        ***Core LessonFocus:***
        {request_dto.ai_task_inputs.get('core_focus', f"CEFR level {cefrLevel}")}
        
        ***Context:***
        You are writing an examination passage for students learning {target_language} as a second language.
        The passage will be a presentation, speech or monolog  by an individual.
        {PromptUtilsDialog.lesson_or_review_instruction(request_dto)}
        
        ***Presentation Instructions:***
        The presentation should be appropriate for students at CEFR level {cefrLevel}. {PromptUtilsGeneric.cefr_explanation()}
        There will be one speaker. 
        Each  line will be no more than 250 characters. 
        Use the source material  to create a similar presentation using the same context, syntax and vocabulary. 
        However, the presentation you create will have a different meaning to the source presentation.
        
        ***Vocabulary Instructions:***

        Each vocabularies field teaches a word or phrase in {target_language} from the presentation.
        Create 10 {target_language} vocabulary fields
        Select vocabulary suited to CEFR level {cefrLevel}.
        if the target language = {target_language} and instructional language = {instructional_language} are not the same, then the explanation for each item in vocabularies field must be a translation in {instructional_language}, otherwise it must be in {instructional_language}.
        For vocabulary part_of_speech field, ONLY use one of the following: {JsonSampleUtils.parts_of_speech()}
        
        ***Output***
        The response should follow the format below.
        The format must be: {dialog_format}. This format is called PresentationJsonFormat.
        The context field is a two sentence summary of the presentation.
        
        Respond only with the PresentationJsonFormat JSON string format. Do not change the format. Do not respond with extra, redundant information. Ensure the json is valid json.
        
        """
        DebugUtils.log_on_demand('prompt_generate_test_dialog', _prompt, toggle=False)

        return _prompt

    @staticmethod
    def prompt_generate_monolog(request_dto: RequestDataDto, dialog_format = None):
        _dialog_format = dialog_format
        instructional_language = request_dto.course_data['instructionalLanguageName']
        target_language = request_dto.course_data['courseLanguageName']
        dialog_content_config = FileReaderUtils.read_dialog_content_config()
        level = request_dto.course_data['level']
        linesCount = dialog_content_config['dialog']['linesCount'][str(level)]['max']
        vocab_count = dialog_content_config['vocabulary']['newVocabularyCount'][str(level)]
        simplicity_instruction = PromptUtilsGeneric.generate_simplicity_statement(level)
        
        cefr_map= PromptUtilsGeneric.get_cefr_map()
        level_int = int(level)
        cefrLevel = cefr_map[level_int] 
        

        if request_dto.course_data['level'] > 4:
            instructional_language = target_language
                
        if _dialog_format is None:
            _dialog_format = JsonSampleUtils.dialog_format_sample()
        
        _prompt = f"""Step 1. Identify appropriate CEFR level {cefrLevel} language for L2 learners of {target_language}.
        You will use this syntax and vocabulary to generate a monolog/speech/presentation suited to L2 learners of {target_language} at CEFR level {cefrLevel} 
            
        Step 2. Generate a monolog/speech/presentation . 
            There is one speaker . 
            The  topic is {request_dto.ai_task_inputs['lesson_content']}. 
            The  context is this: {request_dto.ai_task_inputs['context']}. If possible, use genders specified in the context. 
            generate a monolog/speech/presentation in this context suited to L2 learners of {target_language} at CEFR level {cefrLevel} 
            {PromptUtilsGeneric.cefr_explanation()}
            
            """
        
        _prompt += f"""Respond with  this json format {_dialog_format}. This is called MonologJsonFormat. Each line field contains a line of the monolog, it does not show character name at beginning of the sentence . 
            The monolog will be {linesCount} lines in total. The dialog should be appropriate to L2 learners of {target_language} at CEFR level {cefrLevel}. 
            There is only one speaker."""

            
        _prompt += """Each monolog line section of the MonologJsonFormat json should return gender and speaker_id as json field"""
            
        _prompt += f"""Vocabulary Instructions:"""
        
        _prompt += f"""{PromptUtilsDialog.prompt_vocabulary_for_dialog(vocab_count, cefrLevel, instructional_language, target_language, simplicity_instruction, level_int)}"""
        
        _prompt += """You will return the data only in MonologJsonFormat format, without extra, redundant information. Ensure the json is valid and follows the DialogJsonFormat specified here."""
        

        DebugUtils.log_on_demand('prompt_generate_monolog_without_dialog_lines', _prompt, toggle=False)
             
        return _prompt
    
    @staticmethod
    def prompt_generate_transcript_with_transcript_lines(request_dto: RequestDataDto, segment_count:int = 1, dialog_format = None):
        _dialog_format = dialog_format
        dialog_content_config = FileReaderUtils.read_dialog_content_config()
        level = request_dto.course_data['level']

        instructional_language = request_dto.course_data['instructionalLanguageName']
        target_language = request_dto.course_data['courseLanguageName']
        vocab_count_total = dialog_content_config['vocabulary']['newVocabularyCount'][str(level)]
        vocab_count = int(vocab_count_total) // segment_count
        if vocab_count < 5:
            vocab_count = 5
        cefr_map= PromptUtilsGeneric.get_cefr_map()
        level_int = int(level)
        cefrLevel = cefr_map[level_int] 

        if request_dto.course_data['level'] > 3:
            instructional_language = target_language

        simplicity_instruction = PromptUtilsGeneric.generate_simplicity_statement(level)

        if _dialog_format is None:
            _dialog_format = JsonSampleUtils.dialog_format_sample()

        dialog_lines = request_dto.ai_task_inputs['dialog_lines']

        _prompt = f"""
            Generate a transcript and return in this json format {_dialog_format}. This json format is called DialogJsonFormat.

            CONTENT INSTRUCTIONS:
            Just copy the text from the 'text' field in this array: {dialog_lines} to the lines.content field in DialogJsonFormat without changing anything. Do not translate the content.

            Do NOT include timestamps in the lines.content field - only the spoken text should go there.

            TIMESTAMP CONVERSION INSTRUCTIONS:
            The input array contains 'startTime' and 'endTime' fields in seconds as strings (e.g., '0.0', '4.25', '65.5').

            You MUST convert these to HH:MM:SS format for the 'start' and 'end' fields in DialogJsonFormat.

            Conversion examples:
            - '0.0' seconds → '00:00:00'
            - '4.25' seconds → '00:00:04'
            - '65.5' seconds → '00:01:05'
            - '325.75' seconds → '00:05:25'

            Each line object in DialogJsonFormat MUST include both 'start' and 'end' fields with timestamps in HH:MM:SS format.

            If an 'endTime' is missing for any line, use the 'startTime' of the next line as the 'end' time for the current line.

            SPEAKER INFORMATION:
            Each dialog line item should have gender as 'female' and speaker_id as 'FEMALE_1' as json fields.

            {PromptUtilsDialog.prompt_vocabulary_for_dialog(vocab_count, cefrLevel, instructional_language, target_language, simplicity_instruction, level_int)}

            OUTPUT FORMAT:
            The response should follow the DialogJsonFormat exactly as shown: {_dialog_format}

            CRITICAL: Respond only with valid JSON in DialogJsonFormat. Do not include any text before or after the JSON. Ensure all timestamps are converted to HH:MM:SS format. Ensure the JSON is valid and parseable.
            """

        DebugUtils.log_on_demand('prompt_generate_dialog_with_dialog_lines', _prompt, toggle=False)

        return _prompt
    
    @staticmethod
    def prompt_generate_reading_from_transcript_lines(request_dto: RequestDataDto, segment_count:int = 1, dialog_format = None):
        _dialog_format = dialog_format
        dialog_content_config = FileReaderUtils.read_dialog_content_config()
        level = request_dto.course_data['level']

        instructional_language = request_dto.course_data['instructionalLanguageName']
        target_language = request_dto.course_data['courseLanguageName']
        vocab_count_total = dialog_content_config['vocabulary']['newVocabularyCount'][str(level)]
        vocab_count = int(vocab_count_total) // segment_count
        if vocab_count < 5:
            vocab_count = 5
        cefr_map= PromptUtilsGeneric.get_cefr_map()
        level_int = int(level)
        cefrLevel = cefr_map[level_int] 

        if request_dto.course_data['level'] > 3:
            instructional_language = target_language

        simplicity_instruction = PromptUtilsGeneric.generate_simplicity_statement(level)

        if _dialog_format is None:
            _dialog_format = JsonSampleUtils.dialog_format_sample()

        _prompt = ''


        _prompt += f"  Generate a reading passage from this transcriptand return in this json format {_dialog_format}. This json format is called DialogJsonFormat" 
        _prompt += f"  Just copy all items in this array: {request_dto.ai_task_inputs['dialog_lines']} to the lines field in DialogJsonFormat. Do not translate the content. \n" 
        _prompt += f"  Do not copy timestamps from the input text. \n" 
        _prompt += f"  Do not include lines that only include timestamps or numeric values. \n" 
        _prompt += f"  A line represents a paragraph. \n" 
        _prompt += f"  Group the lines into a paragraph as you consider appropriate. \n" 
        _prompt += f"  Do not copy timestamps from the input text. \n" 
        _prompt += f"  Do not include lines that only include timestamps or numeric values. \n" 
        _prompt += f"  Each dialog line item should have gender as female and speaker_id as FEMALE_1 as json fields " 

        _prompt += PromptUtilsDialog.prompt_vocabulary_for_dialog(vocab_count, cefrLevel, instructional_language, target_language, simplicity_instruction, level_int)

        _prompt += f"  The response should follow the format below.. \n" 
        _prompt += f"  The format is: {_dialog_format}.. \n This format is called DialogJsonFormat " 
        _prompt += "  Respond only with the DialogJsonFormat JSON string format. Do not change the format. Do not respond with extra, redundant information. Ensure the json is valid json." 

        DebugUtils.log_on_demand('prompt_generate_dialog_with_dialog_lines', _prompt, toggle=False)

        return _prompt
    
    @staticmethod
    def prompt_vocabulary_for_dialog(vocab_count, cefrLevel, instructional_language, target_language, simplicity_instruction, level_int):

        _prompt = f"""  
        
        ***Vocabulary Instructions:***
        Each vocabulary teaches a word or phrase in {target_language} from the script you generated. 
        Create a list of {vocab_count}  objects based on the vocabulary from the script you generated. 
        The objects must be in the 'data' field of the 'vocabularies' field in the following format:
        "vocabularies": {JsonSampleUtils.vocab_format_sample()}
        
        Select {target_language}  vocabulary closely suited to CEFR level {cefrLevel}. {PromptUtilsGeneric.cefr_explanation()}, Hence, {target_language} vocabulary should not be too easy or too difficult
        {simplicity_instruction} at CEFR level {cefrLevel} 
        Each object in vocabularies.data array  must have the following fields: index, jsonData.value, jsonData.explanation, jsonData.phonetic, jsonData.mediaData, jsonData.part_of_speech, jsonData.voice_id
        The jsonData.phonetic field is the phonetic representation of the vocabulary value.
        Use the standard phonetic for the language. For example, for Chinese use the standard pinyin, for Japanese use the standard hiragana, for Korean use the standard hangul.
        The  'jsonData.value' field MUST be in {target_language} """
        if target_language != instructional_language:
            _prompt += """The jsonData.explanation field for each item in vocabularies field must be a translation in {instructional_language}. """ 
        else:
            _prompt += f"""The jsonData.explanation field for each item must be in {instructional_language}."""
            
        _prompt += f"""For  jsonData.part_of_speech field, ONLY use one of the following: {JsonSampleUtils.parts_of_speech()}
        jsonData.mediaData will be an empty object
        
        Instruction field must be in {instructional_language}. Maximum 100 characters."""
        
        
        
        
        return _prompt
