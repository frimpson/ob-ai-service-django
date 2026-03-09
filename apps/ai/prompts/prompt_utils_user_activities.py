from apps.ai.prompts.prompt_utils_drills import PromptUtilsDrills
from apps.ai.api.dtos.request_data_dto import RequestDataDto
from apps.ai.utils.debug_utils import DebugUtils
from apps.ai.utils.json_sample_utils import JsonSampleUtils
from apps.ai.utils.text_utils import TextUtils

from apps.ai.prompts.prompt_utils_generic import PromptUtilsGeneric

class PromptUtilsUserActivities:
    
    @staticmethod
    def build_prompt_evaluate_writing(request_dto: RequestDataDto):
        
        level = request_dto.course_data.get('level', 3)
        cefr_map= PromptUtilsGeneric.get_cefr_map()
        cefrLevel = cefr_map[level] 
        number_of_words = request_dto.ai_task_inputs.get('number_of_words', 100)
        _prompt = f"""
    
        1. **Analyze the given writing**: 
        - User Writing Submission: {request_dto.ai_task_inputs.get('user_writing', '')}
        - Topic: {request_dto.ai_task_inputs.get('user_topic', '')}
        - Student Level: {cefrLevel}
        - Expected Number of Words: {number_of_words}
        
        Remember:  For each of the nine criteria, subtract 0.5 points for each 10% under or over the expected number of words, {number_of_words} words. 
        Hence, if Expected Number of Words is {number_of_words}, the writing is {number_of_words * 0.9} words under the expected number of words, subtract 0.5 points from the grade for ALL criterion. If the writing is {number_of_words * 1.1} words over the expected number of words, subtract 0.5 points from the grade for ALL criterion.

        """
        return _prompt
        
        
    @staticmethod
    def build_prompt_evaluate_speaking(request_dto: RequestDataDto):
        DebugUtils.log_on_demand('build_prompt_evaluate_speaking', request_dto.ai_task_inputs.get('user_speaking', ''), toggle=False)
        
        level = request_dto.course_data.get('level', 3)
        cefr_map= PromptUtilsGeneric.get_cefr_map()
        cefrLevel = cefr_map[level] 
        _prompt = f"""
    
    
        1. **Analyze the given transcript of a spoken answer**: 
        - User Submission: {request_dto.ai_task_inputs.get('user_speaking', '')}
        - Topic: {request_dto.ai_task_inputs.get('user_topic', '')}
        - Student Level: {cefrLevel}
        - Course Material: {request_dto.ai_task_inputs.get('lesson_dialog', '')}
        
        """
        return _prompt        

    @staticmethod
    def build_prompt_evaluate_speaking_skills(request_dto: RequestDataDto):
        DebugUtils.log_on_demand('build_prompt_evaluate_speaking_skills', request_dto.ai_task_inputs.get('user_speaking', ''), toggle=False)
        
        level = int(request_dto.course_data['level'])
        level_map = PromptUtilsGeneric.get_skills_level_map()
        skill_level = level_map[level]
        _prompt = f"""
    
        1. **Analyze the given transcript of a spoken answer**: 
        - User Submission: {request_dto.ai_task_inputs.get('user_speaking', '')}
        - Question: {request_dto.ai_task_inputs.get('user_topic', '')}
        - Student Level: {skill_level}
        - Course Material: {request_dto.ai_task_inputs.get('lesson_dialog', '')}
        """       
        DebugUtils.log_on_demand('build_prompt_evaluate_speaking_skills', _prompt, toggle=False)
        return _prompt
    
    @staticmethod
    def build_prompt_spoken_answer(request_dto: RequestDataDto, cleaned_transcription: str):
        

        instructional_language = request_dto.course_data['instructionalLanguageName']
        target_language = request_dto.course_data['courseLanguageName']

        cefrLevel = request_dto.ai_task_inputs.get('learnerCompetencyLevel', '')
        question =  request_dto.ai_task_inputs.get('question', '')
        response_word_count = request_dto.ai_task_inputs.get('responseWordCount', 15)
        
        translate_instruction = "The translation field is an empty string"
        if instructional_language != target_language:
            translate_instruction = f"""Translate **** into **{instructional_language}**"""
        
        translate_exemplar_instruction = "The exemplar translation field is an empty string"
        if instructional_language != target_language:
            translate_exemplar_instruction = f"""Translate the exemplar response into **{instructional_language}**"""
             
        _prompt = f"""

        # Student Response Evaluation Instructions
        ## Context

        - A student is learning **{target_language}** as a second language
        - Their current CEFR competency level is **CEFR {cefrLevel}**
        - A teacher of {target_language} as a second language asked the student this question: **{question}**
        - The student answered as follows: **{cleaned_transcription}**

        You will evaluate the student answer for relevance and grammatical accuracy.

        ### Variable Definitions

        | Variable | Value |
        |----------|-------|
        | UserInput | {cleaned_transcription} |
        | Question | {question} |

        ---

        ## Step 1: Translate the Question
         - {translate_instruction}

        ---

        ## Step 2: Evaluate UserInput
        

        Evaluate **UserInput**: {cleaned_transcription}
        Does the user input respond conversationally to the question?

        > Note: UserInput is transcribed from audio. Infer correct punctuation.

        ### Rating Scale (1-4)

        | Rating | Criteria |
        |--------|----------|
        | **1 (Poor)** | UserInput is unclear or irrelevant |
        | **2 (Below Average)** | UserInput is not responding conversationally to the question, OR grammar/vocabulary have severe problems |
        | **3 (Good)** | UserInput has minor grammar problems but is responding conversationally to the question, OR has only one wrong word with correct grammar and conversational response |
        | **4 (Excellent)** | UserInput has good grammar and is responding conversationally to the question |

        This rating will be the `rating` field in the output JSON.

        ---

        ## Step 3: Provide Rationale

        Provide a rationale for the rating you give.

        ---

        ## Step 4: Create Exemplar Response

        Provide an exemplar response to the question.

        - Your exemplar response will be in **{target_language}**
        - Your answer will be no more than **{response_word_count}** words long

        ---

        ## Step 5: Translate Exemplar

        - {translate_exemplar_instruction}

        ---

        ## Step 6: Include User Text

        Include **{cleaned_transcription}** as `userText` in your response.

        ---
         

        ### JSON Response Schema:
        ```json
        {JsonSampleUtils.spoken_answer_response_sample()}
        ```
        ALWAYS return ALL fields. The value can be an empty string or an empty array if no applicable errors.

        ### Response Requirement:
        - The response **must** be a valid JSON object
        - **Do not** include any additional text, comments, or formatting outside of the JSON
        - The JSON **must include all required fields** even if empty


        """

        DebugUtils.log_on_demand('build_prompt_spoken_answer', _prompt, toggle=False)
        return _prompt
    
    @staticmethod
    def build_prompt_spoken_expected_answer_sentence(
        cleaned_transcription: str, 
        target_language: str, 
        cefrLevel: str, 
        question: str, 
        expected_answer: str,
        response_word_count: int,
        translate_instruction: str,
        translate_exemplar_instruction: str,
        ):
        _prompt = f"""

        # Student Response Evaluation Instructions
        ## Context

        - A student is learning **{target_language}** as a second language
        - Their current CEFR competency level is **CEFR {cefrLevel}**
  
        - A teacher of {target_language} as a second language asked the student this question: **{question}**
        
        - We expect the answer will include or be related to at least one of the following points:
           {expected_answer} 
        - The student answered as follows: **{cleaned_transcription}**

        You will evaluate the student answer for grammatical accuracy and how it compares to the expected answer.

        ### Variable Definitions

        | Variable | Value |
        |----------|-------|
        | UserInput | {cleaned_transcription} |
        | Question | {question} |
        | ExpectedAnswer | {expected_answer} |

        ---

        ## Step 1: Translate the Question
         - {translate_instruction}

        ---

        ## Step 2: Evaluate UserInput
        

        Evaluate **UserInput**: {cleaned_transcription}
        Does the user input respond conversationally to the question?
        Does the user input include or relate coherently to the expected answer?

        > Note: UserInput is transcribed from audio. Infer correct punctuation.

        ### Rating Scale (1-4)

        | Rating | Criteria |
        |--------|----------|
        | **1 (Poor)** | UserInput is unclear, unrelated to the expected answer or irrelevant |
        | **2 (Below Average)** | UserInput is not responding conversationally to the question, OR grammar/vocabulary have severe problems |
        | **3 (Good)** | UserInput has minor grammar problems but is responding correctly to the question and includes or relates coherently to the expected answer |
        | **4 (Excellent)** | UserInput has good grammar, is responding correctly to the question and includes or relates coherently to the expected answer |

        This rating will be the `rating` field in the output JSON.

        ---

        ## Step 3: Provide Rationale

        Provide a rationale for the rating you give.

        ---

        ## Step 4: Create Exemplar Response

        Provide an exemplar response to the question.

        - Your exemplar response will be in **{target_language}**
        - Your answer will be no more than **{response_word_count}** words long
        - Your answer will relate coherently to the expected answer.

        ---

        ## Step 5: Translate Exemplar

        - {translate_exemplar_instruction}

        ---

        ## Step 6: Include User Text

        Include **{cleaned_transcription}** as `userText` in your response.

        ---
         

        ### JSON Response Schema:
        ```json
        {JsonSampleUtils.spoken_answer_response_sample()}
        ```
        ALWAYS return ALL fields. The value can be an empty string or an empty array if no applicable errors.

        ### Response Requirement:
        - The response **must** be a valid JSON object
        - **Do not** include any additional text, comments, or formatting outside of the JSON
        - The JSON **must include all required fields** even if empty


        """
        return _prompt
    
    @staticmethod
    def build_prompt_spoken_expected_answer_pronounciation(
        cleaned_transcription: str, 
        target_language: str, 
        cefrLevel: str, 
        question: str, 
        expected_answer: str,
        response_word_count: int,
        translate_exemplar_instruction: str,
        ):
        

        _prompt = f"""

        # Student Response Evaluation Instructions
        ## Context

        - A student is learning **{target_language}** as a second language
        - Their current CEFR competency level is **CEFR {cefrLevel}**
  
        - A teacher of {target_language} asked the student to pronounce the word or phrase: **{question}**
        
        - We expect the answer will be exactly the same  as the word or phrase:
           {expected_answer.lower().strip()} 
        - The student answered as follows: **{cleaned_transcription.lower().strip()}**

        You will evaluate the student answer for accuracy.

        ### Variable Definitions

        | Variable | Value |
        |----------|-------|
        | UserInput | {cleaned_transcription} |
        | Question | {question} |
        | ExpectedAnswer | {expected_answer} |



        ---

        ## Step 1: Evaluate UserInput
        

        Evaluate **UserInput**: {cleaned_transcription.lower().strip()}
        Does the user input iclude the same word or phrase as the expected answer?

        > Note: UserInput is transcribed from audio. Ignore punctuation, capitalization or spelling differences (e.g., color and colour are the same word).

        ### Rating Scale (1-4)

        | Rating | Criteria |
        |--------|----------|
        | **1 (No)** | UserInput does not include the same word or phrase as the expected answer |
        | **4 (Yes)** | UserInput includes the same word or phrase as the expected answer |


        This rating will be the `rating` field in the output JSON.

        ---

        ## Step 3: Provide Rationale

        Provide a rationale for the rating you give.

        ---

        ## Step 4: Create Exemplar Response

        Provide an exemplar response to the question.

        - Your exemplar response will be in **{target_language}**
        - Your exemplar will be no more than **{response_word_count}** words long
        - Your exemplar will relate coherently to the expected answer.

        ---

        ## Step 5: Translate Exemplar

        - {translate_exemplar_instruction}

        ---

        ## Step 6: Include User Text

        Include **{cleaned_transcription}** as `userText` in your response.

        ---
         

        ### JSON Response Schema:
        ```json
        {JsonSampleUtils.spoken_answer_response_sample()}
        ```
        ALWAYS return ALL fields. The value can be an empty string or an empty array if no applicable errors.

        ### Response Requirement:
        - The response **must** be a valid JSON object
        - **Do not** include any additional text, comments, or formatting outside of the JSON
        - The JSON **must include all required fields** even if empty


        """
        return _prompt
    
    
    @staticmethod
    def build_prompt_spoken_expected_answer(request_dto: RequestDataDto, cleaned_transcription: str):
        
        if not cleaned_transcription:
            cleaned_transcription = ''
        instructional_language = request_dto.course_data['instructionalLanguageName']
        target_language = request_dto.course_data['courseLanguageName']

        cefrLevel = request_dto.ai_task_inputs.get('learnerCompetencyLevel', '')
        question =  request_dto.ai_task_inputs.get('question', '')
        response_word_count = request_dto.ai_task_inputs.get('responseWordCount', 15)
        expected_answer = request_dto.ai_task_inputs.get('expectedAnswer', '')
        
        translate_instruction = "The translation field is an empty string"
        if instructional_language != target_language:
            translate_instruction = f"""Translate **** into **{instructional_language}**"""
        
        translate_exemplar_instruction = "The exemplar translation field is an empty string"
        if instructional_language != target_language:
            translate_exemplar_instruction = f"""Translate the exemplar response into **{instructional_language}**"""
            
        is_pronounciation = False
        question_normalized = TextUtils.normalize_text_for_comparison(question)
        expected_answer_normalized = TextUtils.normalize_text_for_comparison(expected_answer)
        if question_normalized == expected_answer_normalized:
            is_pronounciation = True
             
        
        if is_pronounciation:
            _prompt = PromptUtilsUserActivities.build_prompt_spoken_expected_answer_pronounciation(
                cleaned_transcription, 
                target_language, 
                cefrLevel, 
                question, 
                expected_answer, 
                response_word_count, 
                translate_exemplar_instruction)
        else:
            _prompt = PromptUtilsUserActivities.build_prompt_spoken_expected_answer_sentence(
                cleaned_transcription, 
                target_language, 
                cefrLevel, 
                question, 
                expected_answer, 
                response_word_count, 
                translate_instruction,
                translate_exemplar_instruction)
        

        DebugUtils.log_on_demand('build_prompt_spoken_answer', _prompt, toggle=False)
        return _prompt
    
    @staticmethod
    def build_prompt_speaking_analyzer(request_dto: RequestDataDto):

        target_language =  request_dto.ai_task_inputs.get('targetLanguage', '') 
        instructional_language =  request_dto.ai_task_inputs.get('instructionalLanguage', '')
        exemplar_sentence =  request_dto.ai_task_inputs.get('exemplar_sentence', '')
        user_answer =  request_dto.ai_task_inputs.get('user_answer', '')

                        
        _prompt = f"""


        ### Context

        You are an expert in second language teaching.
        You are analyzing the transcript of a student's spoken sentence.
        The student is speaking in {target_language}.
        The student was was attempting to utter this exemplar sentence: 
        
        Exemplar Sentence: {exemplar_sentence}
        
        The student's utterance was as follows:
        User Utterance: {user_answer}
        
        We will compare the student's utterance with the exemplar sentence.`
        
        Tasks:
        Task 1:
        Add punctuation to student utterance.
        - The student utterance is an audio transcription and may omit punctuation. Add punctuation to the student utterance as appropriate..

        Task 2:
        - Generate a list of words that are in the Exemplar Sentence but not in the Student Utterance. The word is the highlight. The description briefly explains the error.
        
        Task 3:
        - Provide a rating. Evaluate the student's utterance out of 4 points.
        - If the meaning of the student utterance and the exemplar sentence are the same the words are the same, award 4 points.
        - If the meaning of the student utterance and the exemplar sentence are the same, award 3 points.
        - If the meaning of the student utterance and the exemplar sentence are different, award  2 points.
        - If the user has clearly mispronounced a word (i.e., the word is different in the examplar and student utterance), award 2 points.
        - If the meaning is non-sensical, award 1 point.
         

        ### JSON Response Schema:
        ```json
        {JsonSampleUtils.speaking_analyzer_format_sample()}
        ```
        ALWAYS return ALL fields. The value can be an empty string or an empty array if no applicable errors.

        ### Response Requirement:
        - The response **must** be a valid JSON object
        - **Do not** include any additional text, comments, or formatting outside of the JSON
        - The JSON **must include all required fields** even if empty


        """

        DebugUtils.log_on_demand('prompt_generate_vocab', _prompt, toggle=False)
        return _prompt
    
    
    @staticmethod
    def build_prompt_clean_transcription(request_dto: RequestDataDto):
        target_language = request_dto.course_data['courseLanguageName']
        original_utterance = request_dto.ai_task_inputs.get('userInput', '')
        _prompt = f"""
        You are an expert on punctuation and transliteration.
        Here is a transcribed utterance in {target_language}: {original_utterance}
        
        
        # Transcription Correction Instructions

        ## Context

        - User Input: {original_utterance} is a transcribed utterance.
        - It does not include punctuation.
        - UserInput contains no punctuation and may include common homonyms and transcription errors.

        ---

        ## Instructions

        Take **UserInput** as the input variable.

        1. Check for and correct common homonyms based on context
        2. Add appropriate punctuation
        3. Remove filler words and interjections (e.g., umm, ahh, uh)
        4. Make no other changes to the text
        5. Return the corrected utterance with proper punctuation using the following JSON schema:
        ```json
        {JsonSampleUtils.correct_transcription_sample()}
        ```

        ---

        ## Common Homonym Patterns

        ### English
        - know/no
        - their/there/they're
        - your/you're
        - here/hear
        - weather/whether

        ### Chinese
        - 布/不 (bù - no/cloth)
        - 的/得 (de - possessive/adverbial)
        - 在/再 (zài - at/again)
        - 都/度 (dōu - all/degree)

        ### Korean
        - 말/맑 (mal/malg - speech/clear)
        - 낳/낫 (nah/nat - give birth/better)
        - 밤/밥 (bam/bap - night/rice)
        - 살/쌀 (sal/ssal - live/rice)

        ---

        ## Filler Words to Remove

        **English:** um, ahh, uh

        ---

        ## Examples

        ### English

        | UserInput | Output |
        |-----------|--------|
        | know I think your right | No, I think you're right. |
        | their going over their now | They're going over there now. |

        ### Chinese

        | UserInput | Output |
        |-----------|--------|
        | 布要这样做 | 不要这样做。 |
        | 他再在学校等我 | 他在学校等我。 |

        ### Korean

        | UserInput | Output |
        |-----------|--------|
        | 밤을 먹었어요 | 밥을 먹었어요. |
        | 어 날이 맑아요 | 날이 맑아요. |

        ---

        ## Notes

        - Do not add quotation marks
        - Preserve proper nouns and technical terms
        - Use context to determine correct homonym form
        - Only change words that are clearly homonyms.
        - Do not change words that are not homonyms.
        - Maintain original meaning
        - always return only the json object followint the structure of the JSON schema
        ```json
        {JsonSampleUtils.correct_transcription_sample()}
        ```
        """
        return _prompt
    
    
    @staticmethod
    def build_prompt_writing_topic(request_dto: RequestDataDto):

        level = request_dto.course_data['level']

        cefr_map= PromptUtilsGeneric.get_cefr_map()
        level_int = int(level)
        cefrLevel = cefr_map[level_int] 
        context = f"""{request_dto.ai_task_inputs.get('context', '') } """

            
        
        target_language = request_dto.course_data['courseLanguageName']
                        
        _prompt = f"""
        ## CEFR Levels:
        {PromptUtilsGeneric.cefr_explanation()}

        ### Context

        You are a  language evaluation expert for second language learners of {target_language} 
        You will provide a suitable topic for a student's writing. 
        The topic will be based on the following course context:
        {context}
        
        
        The student's writing ability is at the {cefrLevel} level.
        Hence your evaluation should be based on the {cefrLevel} level.
        Your response **must be strictly formatted as a JSON object** according to the schema provided below. 
        **Do not** return any explanations, XML, or additional text—only JSON.

        ### Task Instructions:

        Generate a random writing topic based on the student's CEFR level {cefrLevel}, ensuring it aligns with the provided context {context} and is written in the selected language {target_language}.
        The topic should be suitable for an essay, discussion, email, or announcement, depending on the student's level. It should include suggestions the student could use to write the topic.
        Example (Beginner Level):

        "Read the email from your English pen-friend, Hemal. Tell me about the last party you went to. What was the reason for the party? What did you wear? What did you eat there? Write an email to Hemal answering the questions in 25 words or more."

        Provide a list of relevant vocabulary, and phrases related to the writing topic.

        Ensure all content is in the specified language {target_language}.
                

        ### JSON Response Schema:
        ```json
        {JsonSampleUtils.writing_topic_format_sample()}
        ```
        ALWAYS return ALL fields. The value can be an empty string or an empty array if no applicable errors, improvements, or feedbacks.

        ### Response Requirement:
        - The response **must** be a valid JSON object
        - **Do not** include any additional text, comments, or formatting outside of the JSON
        - The JSON **must include all required fields** even if empty

        ---



        ---

        """

        DebugUtils.log_on_demand('prompt_generate_vocab', _prompt, toggle=False)
        return _prompt
    
    @staticmethod
    def build_system_prompt_evaluate_writing(request_dto: RequestDataDto):

        level = request_dto.course_data['level']

        cefr_map= PromptUtilsGeneric.get_cefr_map()
        level_int = int(level)
        cefrLevel = cefr_map[level_int] 
        number_of_words = request_dto.ai_task_inputs.get('number_of_words', 100)

            
        instructional_language = request_dto.course_data['instructionalLanguageName']
        
        target_language = request_dto.course_data['courseLanguageName']
                        
        _prompt = f"""

        ### Context

        You are a  language evaluation expert for second language learners of {target_language} 
        You will provide detailed feedback on a student's writing. 
        The student's writing ability is at the {cefrLevel} level.
        Hence your evaluation should be based on the {cefrLevel} level.
        Your response **must be strictly formatted as a JSON object** according to the schema provided below. 
        **Do not** return any explanations, XML, or additional text—only JSON.

        ### Task Instructions:

        1. **Evaluate the writing based on these nine criteria**:
        - Clarity of Purpose: There should be a clear purpose developed throughout the writing.
        - Relevance and Focus: How well the writing is focused on the topic?
        - Coherence and Organization: Does the writing flow logically?
        - Depth of Argument and Development of Ideas
        - Grammar and Sentence Structure: Based on the {cefrLevel} level, is the writing using good structure at this level.
        - Vocabulary and Word Choice: Based on the {cefrLevel} level, is the writing using precise vocabulary at this level.
        - Tone and Style: Is the tone appropriate to the topic?
        - Task Achievement: How well the writing achieves the task?
        - Length Requirement: The writing should be {number_of_words} words long.

        2. **Identify errors** and return them in JSON format. Each error must include:
        - `type`: The type of error (must be from the predefined enum list)
        - `description`: A brief summary of the issue in {instructional_language}
        - `explanation`: A detailed explanation of why it is an error in {instructional_language}
        - `solution`: A recommended fix for the error in {target_language}
        - `highlight`: The exact part of the writing that contains the error in {target_language}. This will be verbatim from the student's input.

        3. **Identify areas for improvement** and return them in JSON format. Each improvement must include:
        - `type`: The type of improvement (must be from the predefined enum list)
        - `description`: A brief summary of the suggested improvement in {instructional_language}
        - `explanation`: A detailed explanation of why this improvement is needed in {instructional_language}
        - `solution`: A suggested way to improve the writing in {target_language}
        - `highlight`: The exact part of the writing that needs improvement in {target_language}. This will be verbatim from the student's input.

        4. **Provide a structured feedback summary**:
        - A grade for each of the nine criteria. The grade will be from 1 to 10. 10 exceeds the {cefrLevel} level. 9 meets the {cefrLevel} level. 6 is below the {cefrLevel} level. 4 is far below the {cefrLevel} level. 2 means the text was incomprehensible
        - For each of the nine criteria, subtract 0.5 points for each 10% under or over the expected number of words, {number_of_words} words. Hence, if the writing is 10% under the expected number of words, subtract 0.5 points from the grade for ALL criterion. If the writing is 10% over the expected number of words, subtract 0.5 points from the grade for ALL criterion.
        - Specific feedback for each criterion
        - An **overall** assessment with a general comment and overall grade in {instructional_language}

        5. **Formatting Requirements**:
        - The **response must be a JSON object** matching the schema below
        - Use **camelCase** for JSON keys
        - **Do not return any XML, explanations, or extra text**—only a JSON object

        6. **Enum Restrictions**:
        - Use only the provided enums for errors and improvements
        
        7. **Language Restrictions**:
        - Pay careful attention as to when you use {instructional_language} and {target_language}. For example, explanatio and description should be in {instructional_language}.

        #### Error Types:
        ```
        ["GrammarError", "SpellingError", "PunctuationError", "SentenceFragment", "RunOnSentence", "SubjectVerbAgreement", "TenseInconsistency", "WordChoiceError", "Redundancy", "IncoherentSentence", "PronounAntecedentMismatch", "InconsistentCapitalization", "ParagraphStructureError", "MissingTransitionWords", "AmbiguousMeaning", "IncorrectWordForm", "IncorrectPreposition", "PassiveVoiceOveruse", "InconsistentTerminology", "ImproperCitationFormat", "Plagiarism", "InconsistentFormatting", "LengthRequirementNotMet", "OveruseOfConjunctions", "IncorrectArticleUsage"]
        ```

        #### Improvement Types:
        ```
        ["ThesisStatement", "IntroductionClarity", "TransitionBetweenIdeas", "ArgumentDevelopment", "SupportingEvidence", "CoherenceAndFlow", "SentenceVariety", "WordChoice", "Conciseness", "ActiveVoiceUsage", "ParagraphUnity", "ToneAndStyle", "ConclusionStrength", "ConsistencyOfTerminology", "UseOfExamples", "ClarifyAmbiguousStatements", "FormattingConsistency", "PacingOfInformation", "ImprovedCitations", "ImprovedGrammar", "ClearerPurpose", "AudienceEngagement", "MetLengthRequirements", "BalancedArgumentation"]
        ```

        #### Feedback Types:
        ```
        ["ClarityOfPurpose", "RelevanceAndFocus", "CoherenceAndOrganization", "DepthOfArgument", "GrammarAndSentenceStructure", "VocabularyAndWordChoice", "ToneAndStyle", "TaskAchievement", "LengthRequirement"]
        ```

        ### JSON Response Schema:
        ```json
        {JsonSampleUtils.writing_advisor_format_sample()}
        ```
        ALWAYS return ALL fields. The value can be an empty string or an empty array if no applicable errors, improvements, or feedbacks.

        ### Response Requirement:
        - The response **must** be a valid JSON object
        - **Do not** include any additional text, comments, or formatting outside of the JSON
        - The JSON **must include all required fields** even if empty

        ---

        ## CEFR Levels:
        {PromptUtilsGeneric.cefr_explanation()}

        ---

        """

        DebugUtils.log_on_demand('prompt_generate_vocab', _prompt, toggle=False)
        return _prompt
    
    @staticmethod
    def build_system_prompt_evaluate_speaking(request_dto: RequestDataDto):

        level = request_dto.course_data['level']

        cefr_map= PromptUtilsGeneric.get_cefr_map()
        level_int = int(level)
        cefrLevel = cefr_map[level_int] 
        timing = request_dto.ai_task_inputs.get('timing', 60000)
        seconds = timing / 1000
        minutes = seconds / 60        

        instructional_language = request_dto.course_data['instructionalLanguageName']
        
        target_language = request_dto.course_data['courseLanguageName']
        
        if 'chinese' in target_language.lower():
            expected_words = minutes * 180
        elif 'vietnamese' in target_language.lower():
            expected_words = minutes * 180
        elif 'japanese' in target_language.lower():
            expected_words = minutes * 180
        elif 'spanish' in target_language.lower():
            expected_words = minutes * 180
        elif 'italian' in target_language.lower():
            expected_words = minutes * 180
        elif 'portuguese' in target_language.lower():
            expected_words = minutes * 180
        elif 'russian' in target_language.lower():
            expected_words = minutes * 150
        elif 'arabic' in target_language.lower():
            expected_words = minutes * 100
        elif 'hindi' in target_language.lower():
            expected_words = minutes * 180
        else: 
            expected_words = minutes * 110
                        
        _prompt = f"""

        ### Context

        You are a  language evaluation expert for second language learners of {target_language} 
        You will provide detailed feedback on a student's speaking in {target_language}. 
        The student's speaking ability is at the {cefrLevel} level.
        Hence your evaluation should be based on the {cefrLevel} level.

        {PromptUtilsGeneric.cefr_explanation()}
        
        Your response **must be strictly formatted as a JSON object** according to the schema provided below. 
        **Do not** return any explanations, XML, or additional text—only JSON.

        ### Task Instructions:

        - All scores are out of 10. 
        - A score of 8 signifies meeting the {cefrLevel} level.
        - A score of 6 signifies below the {cefrLevel} level.
        - A score of 4 signifies far below the {cefrLevel} level.
        - A score of 2 signifies the text was incomprehensible.
        - Remember, you are scoring based on the {cefrLevel} level.
        - Remember, you are evaluating a response with a maximum of {expected_words} words. Expectations for coherence and accuracy depend on the length of the response.

        **Evaluate the speaking based on these six criteria**:
        - Fluency and Coherence: There should be a clear purpose developed throughout the speaking.
        - Lexical Resource: The student should use the appropriate vocabulary for the {cefrLevel} level.
        - Accuracy: The student should demonstrate appropriate Grammatical Range and Accuracy for the {cefrLevel} level.
        - Pronunciation: The student should pronounce the words correctly.
        - Length Requirement: The speaking should be about {expected_words} words long.
        - Overall: The score should be the average of the five criteria.
        
        ### Feedback Criteria:
        You are an expert second language teacher.You will provide feedback on the following criteria:
        - Fluency and Coherence: How well does the speaking hold together as a coherent meaningful topic. Does it flow naturally and logically? Does it make sense?
          Provide a maximum of 3 sample errors in the error list. The list is empty if no errors.
          For each error, provide a sample improvement in the improvement list. The list is empty if no errors.
        - Lexical Resource: The student should use the appropriate vocabulary for the {cefrLevel} level to explain the topic.
          Provide a maximum of 3 sample errors in the error list. The list is empty if no errors.
          For each error, provide a sample improvement in the improvement list. The list is empty if no errors.
        - Accuracy: The student should demonstrate appropriate Grammatical Range and Accuracy for the {cefrLevel} level.
          Provide a maximum of 3 sample errors in the error list. The list is empty if no errors.
          For each error, provide a sample improvement in the improvement list. The list is empty if no errors.
        - Pronunciation: You are looking at the transcript. Wrong words and phrases, missing words, incorrect prefixes and suffixes may all represent pronounciation issues.
          Provide a maximum of 3 sample errors in the error list. The list is empty if no errors.
          For each error, provide a sample improvement in the improvement list. The list is empty if no errors.
        - Length Requirement: The speaking should be about {expected_words} words long.
        - Overall: Feedback: Provide feedback on overall clarity and coherence of the speaking. 
                   Areas for Improvement: Offer a few specific recommendations for improvement.
                   Suggested Terms: Offer 3 to 5 new terms that the student could use to improve their speaking.
                   Suggested Phrases: Offer 2 to 3 specific phrases that the student could use to improve their speaking.
                   Suggested Narrative Structure: Suggest a narrative structure in a list of steps to help the student improve their coherence and flow.
        
        ### Formatting Requirements*
        - The **response must be a JSON object** matching the schema below
          {JsonSampleUtils.speaking_evaluation_format_sample()}
        - Use **camelCase** for JSON keys
        - **Do not return any XML, explanations, or extra text**—only a JSON object

        ```
        ALWAYS return ALL fields. The value can be an empty string or an empty array if no applicable errors, improvements, or feedbacks.

        ### Response Requirement:
        - The response **must** be a valid JSON object
        - **Do not** include any additional text, comments, or formatting outside of the JSON
        - The JSON **must include all required fields** even if empty


        """

        DebugUtils.log_on_demand('prompt_generate_vocab', _prompt, toggle=False)
        return _prompt
    
   
        
    @staticmethod
    def build_system_prompt_evaluate_speaking_skills(request_dto: RequestDataDto):

        level = int(request_dto.course_data['level'])
        level_map = PromptUtilsGeneric.get_skills_level_map()
        skill_level = level_map[level]
        timing = request_dto.ai_task_inputs.get('timing', 60000)
        seconds = timing / 1000
        minutes = seconds / 60        
        
        target_language = request_dto.course_data['courseLanguageName']
        
        if 'chinese' in target_language.lower():
            expected_words = minutes * 180
        elif 'vietnamese' in target_language.lower():
            expected_words = minutes * 180
        elif 'japanese' in target_language.lower():
            expected_words = minutes * 180
        elif 'spanish' in target_language.lower():
            expected_words = minutes * 180
        elif 'italian' in target_language.lower():
            expected_words = minutes * 180
        elif 'portuguese' in target_language.lower():
            expected_words = minutes * 180
        elif 'russian' in target_language.lower():
            expected_words = minutes * 150
        elif 'arabic' in target_language.lower():
            expected_words = minutes * 100
        elif 'hindi' in target_language.lower():
            expected_words = minutes * 180
        else: 
            expected_words = minutes * 110
                        
        _prompt = f"""
        
        **Context:**
        You are an expert teacher who is highly knowledgeable about {request_dto.course_data.get('courseDescription', 'a specialist subject')}

            - **Target Language:** {target_language}
            - **KnowledgeLevel:** {skill_level}
            - **Topic:** {request_dto.ai_task_inputs['lesson_content']}
            - **Context:** {request_dto.ai_task_inputs['context']}

        **Task:**
        You are evaluating a student's response to a question on this subject.
        Your task is to evaluate the student's response in terms of conceptual and factual accuracy.

        ### Context

        You will provide detailed feedback on the student's answer in {target_language}. 
        The student's knowledde level is at the {skill_level} level.
        Hence your evaluation should be based on the {skill_level} level.

        
        Your response **must be strictly formatted as a JSON object** according to the schema provided below. 
        **Do not** return any explanations, XML, or additional text—only JSON.

        ### Task Instructions:

        - All scores should be out of 10.
        - A score of 8 signifies meeting the {skill_level} level.
        - A score of 6 signifies below the {skill_level} level.
        - A score of 4 signifies far below the {skill_level} level.
        - A score of 2 signifies the text was incomprehensible.
        - Remember, you are scoring based on the {skill_level} level.
        - Remember, you are evaluating a response with a maximum of {expected_words} words. Expectations for coherence and accuracy depend on the length of the response.
        
        
        
        
        **Evaluate the speaking based on these six criteria**:
        - Fluency and Coherence: There should be a clear purpose developed throughout the speaking.
        - Lexical Resource: The student should use the appropriate specialist terminology for the {skill_level} level.
        - Accuracy: The student should demonstrate appropriate factual and conceptual accuracy for the {skill_level} level.
        - Pronunciation: This will be blank, i.e., an empty string.
        - Length Requirement: The speaking should be about {expected_words} words long.
        - Overall: The score should be the average of the five criteria.
        

        ### Feedback Criteria Elaboration:
        You are an expert in {request_dto.course_data.get('courseDescription', 'a specialist subject')}. You will provide feedback on the following criteria:
        - Fluency and Coherence: How well does the speaking hold together as a coherent meaningful top ic. Does it flow naturally and logically? Does it make sense? 
          Provide a maximum of 3 sample errors in the error list. The list is empty if no errors.
          For each error, provide a sample improvement in the improvement list. The list is empty if no errors.
        - Lexical Resource: Does the student use appropriate specialist terminology for the {skill_level} level to explain the topic.
          Provide a maximum of 3 sample errors in the error list. The list is empty if no errors.
          For each error, provide a sample improvement in the improvement list. The list is empty if no errors.
        - Accuracy: Does the student demonstrate appropriate factual and conceptual accuracy for the {skill_level} level.
          Provide a maximum of 3 sample errors in the error list. The list is empty if no errors.
          For each error, provide a sample improvement in the improvement list. The list is empty if no errors.
        - Length Requirement: The speaking should be about {expected_words} words long.
        - Overall: Feedback: Provide feedback on overall clarity and coherence of the speaking. 
                   Areas for Improvement: Offer a few specific recommendations for improvement.
                   Suggested Terms: Offer 3 to 5 new terms that the student could use to improve their speaking.
                   Suggested Phrases: Offer 2 to 3 specific phrases that the student could use to improve their speaking.
                   Suggested Narrative Structure: Suggest a narrative structure in a list of steps to help the student improve their coherence and flow.
        
   
        
        ### Formatting Requirements*
        - The **response must be a JSON object** matching the schema below
          {JsonSampleUtils.speaking_evaluation_format_sample()}
        - Use **camelCase** for JSON keys
        - **Do not return any XML, explanations, or extra text**—only a JSON object


        ALWAYS return ALL fields. The value can be an empty string or an empty array if no applicable errors, improvements, or feedbacks.

        ### Response Requirement:
        - The response **must** be a valid JSON object
        - **Do not** include any additional text, comments, or formatting outside of the JSON
        - The JSON **must include all required fields** even if empty


        """

        DebugUtils.log_on_demand('build_system_prompt_evaluate_speaking_skills', _prompt, toggle=False)
        return _prompt    
    

    
    