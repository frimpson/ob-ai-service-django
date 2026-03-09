from apps.ai.prompts.prompt_utils_drills import PromptUtilsDrills
from apps.ai.prompts.prompt_utils_dialog import PromptUtilsDialog
from apps.ai.api.dtos.generate_dialog_dto import GenerateDialogDto
from apps.ai.api.dtos.request_data_dto import RequestDataDto
from apps.ai.constants.enums import PlacementTestType
from apps.ai.utils.debug_utils import DebugUtils
from apps.ai.utils.file_reader_utils import FileReaderUtils
from apps.ai.utils.json_sample_utils import JsonSampleUtils
import random

from apps.ai.prompts.prompt_utils_generic import PromptUtilsGeneric

class PromptUtilsSkillsDialog:

    @staticmethod 
    def prompt_generate_dialog(request_dto: RequestDataDto, dialog_format=None):
        # Configuration and Setup
        dialog_content_config = FileReaderUtils.read_dialog_content_config()
        lines_count = dialog_content_config['dialog']['linesCount'][str(level)]['max']

        level = int(request_dto.course_data['level'])
        level_map = PromptUtilsGeneric.get_skills_level_map()
        skill_level = level_map[level]
        
        lines_count = dialog_content_config['dialog']['linesCount'][str(level)]['max']
        vocab_count = dialog_content_config['vocabulary']['newVocabularyCount'][str(level)]
        
        # Determine Instructional and Target Languages
        instructional_language = request_dto.course_data['courseLanguageName']
        target_language = request_dto.course_data['courseLanguageName']        
        # Default Dialog Format
        if dialog_format is None:
            dialog_format = JsonSampleUtils.dialog_format_sample()
        
        # Building the Prompt
        prompt = f"""
            **Context:**
            - **Target Language:** {target_language}
            - **KnowledgeLevel:** {skill_level}
            - **Dialogue Topic:** {request_dto.ai_task_inputs['lesson_content']}
            - **Dialogue Context:** {request_dto.ai_task_inputs['context']}

            **Task:**
            We are generating training materials for a skill acquisition course.
            Generate a dialogue suitable for students at {skill_level} in {target_language}.

            **Instructions:**

            2. **Dialogue Structure:**
            - **Participants:** Generate a dialogue between 2 characters. 
            - **Lines Count:** The dialogue should consist of exactly {lines_count} lines.
            - **Topic:** The dialogue topic is "{request_dto.ai_task_inputs['lesson_content']}".
            - **Context:** {request_dto.ai_task_inputs['context']}
                - If possible, incorporate the specified genders from the context.
            - **Dialog Content:** 
                - The content should be informative to {skill_level} learners of this topic.
                - Use {target_language} exclusively to generate the dialogue content.

            3. **Vocabulary Integration:**
            {PromptUtilsSkillsDialog.prompt_terminology_for_dialog(vocab_count, skill_level,target_language, instructional_language)}

            4. **Output Formatting:**
            - Respond with the following JSON format, referred to as `DialogJsonFormat`:
                {dialog_format}
            - **Structure Requirements:**
                - Each `line` field contains a dialogue line for each character without showing the character's name at the beginning.
                - Ensure the dialogue has exactly {lines_count} lines.
                - Ensure each dialog line has an index.
                - Ensure each vocabulary item has an index.
                - The JSON must be valid and adhere strictly to the `DialogJsonFormat` specifications.
                - Do not include any extra or redundant information outside the specified format.

            **Additional Instructions:**
            - Ensure all generated content is grammatically correct and contextually appropriate.

            **Example Dialog Format:**
            {JsonSampleUtils.dialog_format_sample()}
            """

        DebugUtils.log_on_demand('prompt_generate_dialog_without_dialog_lines', prompt, toggle=False)
        return prompt
    
    

    @staticmethod
    def prompt_generate_monolog_with_extant_lines(request_dto: RequestDataDto, segment_count = 1,  dialog_format = None):
        _dialog_format = dialog_format or JsonSampleUtils.dialog_format_sample()
        level = request_dto.course_data['level']
        level_int = int(level)
        
        # Get configuration settings
        target_language = request_dto.course_data['courseLanguageName']

        skill_level = PromptUtilsGeneric.get_skills_level_map()[level_int]

        _prompt = f'''
        # Task: Monolog Generation with Terminology
        - Below you will see a monologue from a skills acquisitionlesson in {target_language}.
        - You will copy the entire text to the output.
        - You will select appropriate {skill_level} terminology items based on the dialog content.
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
        - The input text, InputStringArray, is an array of strings. Each array element can be considered a line of text.
        - For each line, create one or more line elements in the OutputJsonFormat,
        - For any content exceeding 250 characters: Split at natural break points (end of sentence or phrase) to create additional line elements in the output.
        - Content field in the output is a 250 character or less segment of the input text.
        - Speaker id is the same for each line element. It can be MALE_1 or FEMALE_1, but you cannot use both
        - Gender must match speaker id. Only one gender is allowed in the entire output.
        - Be sure that the entire input text is present in the output lines array.
        - Do not copy timestamps from the input text.
        - Do not include lines that only include timestamps or numeric values.
        
        
        ##Part 2: Vocabulary Requirements
        Vocabularies will be an empty object.


        
        ##Validation
        - Lines greater than 250 chars have been split into two or more line elements.
        - The entire input text is present in the output lines array.
        - Verify each line of the input was processed
        - Confirm last line of the input is included in the output
        - Confirm all input text is included in the output.
        - The introduction field is present in the OutputJsonFormat output.
        
        ##Here is the provided InputStringArray text content:
       - Use the provided lines from InputStringArray: {request_dto.ai_task_inputs['dialog_lines']}

        '''

        DebugUtils.log_on_demand('prompt_generate_dialog_with_dialog_lines', _prompt, toggle=False)
        
        return _prompt

    
    
    
    
    
    
    
    
    
    
    
    
    @staticmethod
    def prompt_generate_vocabulary_with_extant_lines(request_dto: RequestDataDto, segment_count = 1,  dialog_format = None):
        _vocab_format = dialog_format or JsonSampleUtils.vocab_format_sample()
        dialog_content_config = FileReaderUtils.read_dialog_content_config()
        level = request_dto.course_data['level']
        level_int = int(level)
        skill_map = PromptUtilsGeneric.get_skills_level_map()
        skill_level = skill_map[level_int]
        
        # Get configuration settings
        instructional_language = request_dto.course_data['instructionalLanguageName']
        target_language = request_dto.course_data['courseLanguageName']
        vocab_count_total = dialog_content_config['vocabulary']['newVocabularyCount'][str(level)]
        vocab_count = int(vocab_count_total) // segment_count
        
        lines = request_dto.ai_task_inputs['dialog_lines']

        _prompt = f"""
        #Context:  Vocabulary Generation

        - We are generating training materials for a skill acquisition course.
        - The students are native speakers of {target_language} but will be learning new specialist terms and phrases.
        - Below you will see a presentation text from a lesson on .
        - You will select {vocab_count} appropriate  {skill_level} terms and phrases based on the lesson content.
        - {PromptUtilsSkillsDialog.prompt_terminology_for_dialog(vocab_count, skill_level, target_language, instructional_language)}
        
 
        ##Input Format
        Input is an array of lines from a text.
        
        ##Output Format
        - Use exactly this JSON structure: {_vocab_format}
        - Format name: OutputJsonFormat
        - Response must be valid JSON
        - Do not include any additional text or explanations outside the JSON
        
        
        ##Validation
        - Ensure all vocabulary items in vocabularies.data are appropriate for  {skill_level}
        - Ensure all elements in the vocabularies.data array are objects with the appropriate fields specified in the OutputJsonFormat
        - Ensure all elements in each vocabularies.data array are objects with the appropriate fields specified in the OutputJsonFormat
        - Ensure all elements in each vocabularies.data array has a jsonData object with the appropriate fields specified in the OutputJsonFormat
        - The introduction field is present in the OutputJsonFormat output.
        
        ##Here is the provided InputStringArray text content:
       - Select the appropriate terminology from InputStringArray: {lines}

        """

        DebugUtils.log_on_demand('prompt_generate_vocabulary_with_extant_lines', _prompt, toggle=False)
        
        return _prompt













    @staticmethod
    def prompt_generate_dialog_with_extant_lines(request_dto: RequestDataDto, segment_count:int = 1, dialog_format = None):
        _dialog_format = dialog_format
        dialog_content_config = FileReaderUtils.read_dialog_content_config()
        level = request_dto.course_data['level']
        frequency = dialog_content_config['frequency'][str(level)]["max" ]

        instructional_language = request_dto.course_data['courseLanguageName']
        target_language = request_dto.course_data['courseLanguageName']
        vocab_count_total = 6
        vocab_count = int(vocab_count_total) // segment_count

        level_map= PromptUtilsGeneric.get_skills_level_map()
        level_int = int(level)
        skill_level = level_map[level_int] 

        if _dialog_format is None:
            _dialog_format = JsonSampleUtils.dialog_format_sample()

        _prompt = ''

        _prompt += PromptUtilsGeneric.get_word_frequency_statement(frequency, target_language)

        _prompt += f"  Generate a dialog and return in this json format {_dialog_format}. This json format is called DialogJsonFormat" 
        _prompt += f"  There are two speakers. The first speaker is female. The second speaker is male" 
        _prompt += f"  Just copy all items in array {request_dto.ai_task_inputs['dialog_lines']} to the lines field in DialogJsonFormat without changing anything. Do not translate the content. \n" 
        _prompt += f"  If a line is longer than 150 characters, break it into two lines at the end of a sentence or phrase. Be sure to use the same gender for all parts of a split line"
        _prompt += f"  Each dialog line item should have gender and speaker_id as json field based on " 
        _prompt += f"  Do not copy timestamps from the input text. \n" 
        _prompt += f"  Do not include lines that only include timestamps or numeric values. \n" 

        _prompt += PromptUtilsSkillsDialog.prompt_terminology_for_dialog(vocab_count, skill_level, instructional_language, instructional_language)

        _prompt += f"  The response should follow the format below.. \n" 
        _prompt += f"  The format is: {_dialog_format}.. \n This format is called DialogJsonFormat " 
        _prompt += "  Respond only with the DialogJsonFormat JSON string format. Do not change the format. Do not respond with extra, redundant information. Ensure the json is valid json." 

        DebugUtils.log_on_demand('prompt_generate_dialog_with_dialog_lines', _prompt, toggle=False)

        return _prompt
    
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
    def prompt_generate_test_dialog_with_dialog_lines(request_dto: RequestDataDto, segment_count:int = 1):
        level = request_dto.course_data['level']

        target_language = request_dto.course_data['courseLanguageName']

        level_map= PromptUtilsGeneric.get_skills_level_map()
        level_int = int(level)
        skill_level = level_map[level_int] 



        dialog_format = JsonSampleUtils.dialog_format_sample()

        _prompt = f"""
        
        ***Source Material:***
        {request_dto.ai_task_inputs['dialog_lines']}
        
        ***Context:***
        You are writing an end of lesson exam for students in a training course.
        {PromptUtilsDialog.lesson_or_review_instruction(request_dto)}
        
        ***Dialog Instructions:***
        The dialog should be appropriate for students at {skill_level}.
        There will be two speakers. The first speaker is female. The second speaker is male" 
        Each dialog line will be no more than 150 characters. 
        Use the source material dialog to create a similar dialog using the same context, syntax and vocabulary. 
        However, the dialog you create will be two people describing a problem rather than suggesting a solution.
        
        
        ***Vocabulary Instructions:***

        Each vocabulary field teaches a specialist term or phrase from the dialog.
        Create 10 vocabulary fields
        Select vocabulary suited to {skill_level}.
        The explanation for each item in vocabularies field must be 'NA'.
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
    def prompt_generate_monolog(request_dto: RequestDataDto, dialog_format = None):
        _dialog_format = dialog_format
        instructional_language = request_dto.course_data['courseLanguageName']
        target_language = request_dto.course_data['courseLanguageName']
        dialog_content_config = FileReaderUtils.read_dialog_content_config()
        level = request_dto.course_data['level']
        linesCount = dialog_content_config['dialog']['linesCount'][str(level)]['max']
        vocab_count = dialog_content_config['vocabulary']['newVocabularyCount'][str(level)]
        
        level_map= PromptUtilsGeneric.get_skills_level_map()
        level_int = int(level)
        skill_level = level_map[level_int] 
                
        if _dialog_format is None:
            _dialog_format = JsonSampleUtils.dialog_format_sample()
        
        _prompt = f"""
        
            ***Context***
            We will generate a monolog for a skills acquisition lesson. The topic is {request_dto.ai_task_inputs['lesson_content']}.
            The context is this: {request_dto.ai_task_inputs['context']}. 
            The students are {skill_level} learners for this topic.
            
            Step 1 Generate a monolog .
            There is one speaker who is expert in the subject matter.
            The topic is {request_dto.ai_task_inputs['lesson_content']}.
            The context is this: {request_dto.ai_task_inputs['context']}. 

            Respond with this json format {_dialog_format}. This is called MonologJsonFormat.

            Each line field contains a line of the monolog, it does not show character name at beginning of the sentence .
            The monolog will be {linesCount} lines in total. There is only one speaker
            if the target language = {target_language} and instructional language = {instructional_language} are not the same, then the explanation for each item in vocabularies field of MonologJsonFormat should be an empty string, otherwise it must be in {instructional_language}
            Each monolog line section of the MonologJsonFormat json should return gender and speaker_id as json field. There is only one speaker throughout.

            {PromptUtilsSkillsDialog.prompt_terminology_for_dialog(vocab_count, skill_level, instructional_language, instructional_language)}.
            For vocabulary part_of_speech field, ONLY use one of the following values: {JsonSampleUtils.parts_of_speech()}
            Vocabulary instruction field must be in {instructional_language}. Maximum 100 characters.

            Create {vocab_count} vocabulary fields.
            You will return the data only in MonologJsonFormat format, without extra, redundant information. Ensure the json is valid and follows the DialogJsonFormat specified here.
            """

        DebugUtils.log_on_demand('prompt_generate_monolog_without_dialog_lines', _prompt, toggle=False)
                 
        return _prompt
    
    @staticmethod
    def prompt_generate_transcript_with_extant_lines(request_dto: RequestDataDto, segment_count:int = 1, dialog_format = None):
        _dialog_format = dialog_format
        level = request_dto.course_data['level']

        instructional_language = request_dto.course_data['courseLanguageName']
        target_language = request_dto.course_data['courseLanguageName']
        vocab_count_total = 3
        vocab_count = int(vocab_count_total) // segment_count
        if vocab_count < 3:
            vocab_count = 3
        level_map = PromptUtilsGeneric.get_skills_level_map()
        level_int = int(level)
        skill_level = level_map[level_int] 


        if _dialog_format is None:
            _dialog_format = JsonSampleUtils.dialog_format_sample()

        _prompt = f"""
        This is a transcript for a specialist skills acquisition lesson.
        The topic is {request_dto.ai_task_inputs['lesson_content']}.
        The context is this: {request_dto.ai_task_inputs['context']}. 
        The students are {skill_level} learners for this topic.
        
        Copy a transcript and return in this json format {_dialog_format}. This json format is called DialogJsonFormat
        Just copy all items in this array: {request_dto.ai_task_inputs['dialog_lines']} to the lines field in DialogJsonFormat without changing anything. Do not translate the content.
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
        Each dialog line item should have gender as female and speaker_id as FEMALE_1 as json fields
        
        
        Vocabulary Instructions:
        Select specialist terms or phrases from the transcript. ONLY select terms in the transcript. 
        """

        _prompt += PromptUtilsSkillsDialog.prompt_terminology_for_dialog(vocab_count, skill_level, target_language, instructional_language)

        _prompt += f"""
        The response should follow the format below..
        The format is: {_dialog_format}. This format is called DialogJsonFormat.
        The start and end fields are the start and end times of the line in the format HH:MM:SS.
        These fields are already in the input text. You will transcribe from the input tect into DialogJsonFormat
        This format is called DialogJsonFormat
        Respond only with the DialogJsonFormat JSON string format. Do not change the format. Do not respond with extra, redundant information. Ensure the json is valid json.
        
        Validate:
        - Confirm the transcript has been copied verbatim.
        - Confirm ALL vocabulary items are selected from the transcript .
        """

        DebugUtils.log_on_demand('prompt_generate_dialog_with_dialog_lines', _prompt, toggle=False)

        return _prompt
    
    @staticmethod
    def prompt_terminology_for_dialog(vocab_count, skill_level, target_language, instructional_language):

        _prompt = f"  Each vocabularies field teaches a specialist term or phrase. \n" 
        _prompt += f"  The terminology you choose from the transcript is seldom used outside this topic. It is a specialist term. \n" 
        _prompt += f"  Only select specialist terms or phrases that are not understood to native {target_language}  {skill_level} of this topic. \n" 
        _prompt += f"  For example, 'equipment' is not a specialist term. 'Lathe' is a specialist term. '化学物质' is not a specialist term. '钫' is a specialist term. \n" 
        _prompt += f"  Create a maximum of{vocab_count} vocabulary fields. You can choose to create fewer if the content does not require it.\n" 
        _prompt += f"  However, you MUST create MINIMUM  1 vocabulary field.\n" 
        _prompt += f"  Select  terminology from the transcript that is closely suited to  {skill_level}."
        _prompt += f"  mediaData will be an empty object"
        _prompt += f"  The phonetic field is always an empty string"
        _prompt += f"  The value field is the terminology you choose from the transcript"
        _prompt += f"  for vocabulary part_of_speech field, ONLY use one of the following: {JsonSampleUtils.parts_of_speech()} "
        _prompt += f"  Vocabulary instruction field must be in {instructional_language}. Maximum 100 characters."
        return _prompt