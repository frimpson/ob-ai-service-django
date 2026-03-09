from apps.ai.utils.json_sample_course_planner_utils import JsonSampleCoursePlannerUtils
from apps.ai.utils.debug_utils import DebugUtils
from apps.ai.utils.file_reader_utils import FileReaderUtils
from apps.ai.utils.json_sample_utils import JsonSampleUtils
from apps.ai.prompts.prompt_utils_generic import PromptUtilsGeneric
import logging

class PromptUtilsCoursePlannerPronounciation:
    
    logger = logging.getLogger('prompt_utils_course_planner')
    
    @staticmethod
    def build_prompt_generate_course_planner(request_dto, structured_prompt, target_language, instructional_language, level):
        ai_inputs = request_dto.ai_task_inputs if hasattr(request_dto, 'ai_task_inputs') else {}
        prompt = ai_inputs.get('prompt')
        title = ai_inputs.get('title')
        learningGoal = f"Introducing phonetics and phonetic script for {target_language} {ai_inputs.get('learningGoal')}"
        targetProfile = ai_inputs.get('targetProfile')
        level_int = int(level)
        cefr_map= PromptUtilsGeneric.get_cefr_map()
        cefrLevel = cefr_map[level_int]
        
        DebugUtils.log_on_demand('build_prompt_generate_course_planner structured_prompt ', structured_prompt, toggle=False)
           

            
        format = JsonSampleCoursePlannerUtils._course_planner_base_sample()


        
        prompt = f"""
            Context:
            You are an expert instructional designer specializing in creating detailed lesson plans for  scripts and pronounciation.
            You will teach the script and pronounciation for {target_language} to students who are native speakers of {instructional_language}.
            The focus is on building morphemes and simple words.
            
            You will follow standard, well-established {target_language} curriculum for teaching scripts and pronounciation. Pay attention to progression from one lesson to the next.
            For tonal languages (e.g., Chinese, Thai, Vietnamese), introduce the tone patterns in the first few lessons
            Learning goal of the course is as follows: {learningGoal}
            Students are native speakers of {instructional_language}."""
            
        if structured_prompt is not None and structured_prompt != "":
            prompt += f"""
            Curriculum structure:
            The syllabus structure will be as follows: {structured_prompt}. 
            Apply the id of the syllabus structure to each section and lesson you create.
            All lessons must have a id.
            The pattern is section_001 and lesson_001.
            Lesson Titles will be exactly the same as the lesson titles in the structure.
            """
            
        prompt += f"""
            - Each lesson will introduce five to six sounds, morphemes or simple words and their corresponding symbols.
            - The number of lessons depends on the script complexity. The more complex the phonetic script, the more lessons you will create.
            - The lesson focuses on presenting morphemes or simple words and their corresponding symbols.
            - Introduce sounds of symbol combinations, such as 'zhe' in pinyin or 'the' in English
            - ALWAYS present morphemes or simple words and their corresponding symbols. 
            - NEVER present standalone consonants.
            - Explanations are ONLY in languageTips.
            Learning Objectives:
            - The students will recognize all characters in the script.
            - The students will be able to pronounce all common morphemes and a few simple words.

            Instructions:
            - Generate a course syllabus with the following format: {str(format)}. This format is called coursePlannerJsonFormat
            """
        
        prompt += f"""
            - The course syllabus should include:
                - Course metadata: 
                    - title: A concise course title reflecting {title} and {target_language}.
                    - description: A brief overview of the course, including its purpose, {cefrLevel}, and relevance to {targetProfile}.
                    - introductionVideoNarrative: A brief narrative (in {instructional_language}, 10-15 sentences) for an introductory video, outlining the course’s purpose, structure, and benefits for {targetProfile}.
                    - learningOutcome: Specific, measurable outcomes aligned with {learningGoal} and {cefrLevel} (e.g., "Students will be able to introduce themselves in {target_language}").
                    - selfStudyModules: A description of self-study components (e.g., online exercises, vocabulary apps, or readings) to support independent learning.
                    - liveClassObjective: Goals for live classes (e.g., interactive speaking practice, group discussions) tailored to {targetProfile} and {cefrLevel}.
                    - assessmentStrategy: A mix of formative (e.g., quizzes, participation) and summative (e.g., final presentation, written exam) assessments tied to {learningGoal}
                - Sections breakdown: 
                    - title: A thematic title for the section (e.g., “Greetings and Introductions” for A1).
                    - index: A number indicating the section's position in the course. This is mandatory.
                    - lessons: Exactly four lessons per section, each with:
                        - index: A number from 0 to 3 indicating the lesson's position in the section. This is mandatory. Isolated from other sections.
                        - title: The sounds taught in the lesson in {target_language}.
                        - context: A short description for this lesson content, ensuring alignment with {learningGoal} and {cefrLevel}.
                        {PromptUtilsCoursePlannerPronounciation.base_lesson_structure(cefrLevel, target_language, instructional_language, learningGoal, targetProfile)}

                        
            - Incorporate modern language teaching strategies (e.g., communicative approach, task-based learning) in dialogContent and liveClassObjective.
            
            Validate:
            - Your response strictly matches coursePlannerJsonFormat.
            - Your response is valid JSON only.
            - Lessons within each section reinforce similar content for repetitive learning.
            - lessonObjectives are level-appropriate for {cefrLevel}.
            - lessonObjectives progress in complexity from one lesson to the next.
            - selfStudyModules and liveClassObjective support {learningGoal} and {targetProfile}.
            - For dialogType 'Dialogue', dialogContent must include a newline character (\\n) after each character's sentence.
            - lessonObjectives, setting, and languageTips are culturally appropriate and level-appropriate for {cefrLevel}.
            - There are 5 or 6 new written characters, sounds or morphemes for each lesson.
            """.strip()
            

        
        DebugUtils.log_on_demand('build_prompt_generate_course_planner', prompt, toggle=False)

        return prompt
    
    @staticmethod
    def build_prompt_generate_course_planner_details(request_dto, json_base_response, target_language, instructional_language, level, syllabus_structure):
        ai_inputs = request_dto.ai_task_inputs if hasattr(request_dto, 'ai_task_inputs') else {}
        prompt = ai_inputs.get('prompt')
        title = ai_inputs.get('title')
        learningGoal = ai_inputs.get('learningGoal')
        targetProfile = ai_inputs.get('targetProfile')
        level_int = int(level)
        cefr_map= PromptUtilsGeneric.get_cefr_map() 
        cefrLevel = cefr_map[level_int]
           
        format = JsonSampleCoursePlannerUtils._course_planner_pronunciation_sample()
        
        is_chinese = False
        if 'chinese' in target_language.lower():
            format = JsonSampleCoursePlannerUtils._course_planner_pronunciation__chinese_sample()
            is_chinese = True
        
        
        vocab_provided = False
        if request_dto.ai_task_inputs.get('vocabularyLists') is not None:
            vocabulary_lists_prompt = f"""Prioritize key vocabulary found in the relevant lesson of {request_dto.ai_task_inputs.get('vocabularyLists')} """
            vocab_provided = True
        
        
        prompt = f"""
            Context:
            
            The existing syllabus for phonetics and phonetic script for {target_language} is as follows:
            {json_base_response}
           
            We are adding details to the above syllabus for {target_language} as a secondlanguage course designed for {targetProfile} on this topic {title}. 
            The focus is on building morphemes and simple words.
            For tonal languages (e.g., Chinese, Thai, Vietnamese), systematically introduce the tone patterns in the first few lessons
            Students are native speakers of {instructional_language}."""
            

        prompt += f"""
            - Carefully construct systematic lesson plans for each phonetic sound, morpheme or simple word and  corresponding symbols.

            Instructions:
            - DO NOT change the existing course syllabus content. Only add details to the existing course syllabus.
            - Add detail to the existing course syllabus with the following format: {str(format)}. This format is called coursePlannerJsonFormat"""
            
        if vocab_provided:
            prompt += f"""
                - {vocabulary_lists_prompt}
                """

        prompt += f"""- Specifically, for each lesson you will add:
               {PromptUtilsCoursePlannerPronounciation.core_lesson_structure(cefrLevel, target_language, instructional_language, learningGoal, targetProfile)}
            """
        prompt += f"""
                        
            - Ensure content within each section reinforce similar content for repetitive learning, as specified in the context.
            
            Validate:
            - Your response strictly matches coursePlannerJsonFormat.
            - Your response is valid JSON only.
            - You created keyVocabulary, essentialPhrases,  grammarFocus, and languageTips for each lesson.
            - keyVocabulary, essentialPhrases,  grammarFocus, and languageTips are level-appropriate for {cefrLevel}.
            - keyVocabulary, essentialPhrases,  grammarFocus, and languageTips match the json format specified in coursePlannerJsonFormat.
            - lessonObjectives are level-appropriate for {cefrLevel}.
            
            """.strip()
            
        if is_chinese:
            prompt += f"""
                - For Chinese, the keyVocabulary must include:
                    - pinyin_sample: ONLY include a pinyin morpheme e.g., mā.
                    - character_equivalent: A chinese character that is accurately and uniquely represented by the pinyin.ONLY use the equivalent Chinese character. e.g., 妈. 
                    - character_meaning: the meaning of the character
                """
            
        DebugUtils.log_on_demand('build_prompt_generate_course_planner_details`', prompt, toggle=False)

        return prompt

    @staticmethod
    def build_prompt_generate_single_lesson_details(
        request_dto,
        section: dict,
        lesson: dict,
        section_index: int,
        lesson_index: int,
        syllabus_structure,
        target_language: str,
        instructional_language: str,
        level,
        lesson_vocabulary: dict | None = None,
    ) -> str:
        ai_inputs = request_dto.ai_task_inputs if hasattr(request_dto, 'ai_task_inputs') else {}
        title = ai_inputs.get('title')
        learningGoal = ai_inputs.get('learningGoal')
        targetProfile = ai_inputs.get('targetProfile')
        level_int = int(level)
        cefr_map = PromptUtilsGeneric.get_cefr_map()
        cefrLevel = cefr_map[level_int]

        base_json_data = lesson.get("jsonData", {})

        vocab_provided = lesson_vocabulary is not None
        vocabulary_lists_prompt = ""
        if vocab_provided:
            terms_str = ", ".join(lesson_vocabulary[:50])
            vocabulary_lists_prompt = f"Prioritize key vocabulary for this lesson: {terms_str}"

        is_chinese = 'chinese' in (target_language or '').lower()
        output_format = JsonSampleCoursePlannerUtils._course_planner_pronunciation_json_data_only_sample()
        if is_chinese:
                output_format = JsonSampleCoursePlannerUtils._course_planner_pronunciation_chinese_json_data_only_sample()
           
        

        prompt = f"""
            Context:
            You are enriching exactly one lesson inside an existing phonetics/pronunciation course syllabus.

            Course topic: {title}
            Target profile: {targetProfile}
            Learning goal: {learningGoal}
            Target language: {target_language}
            Instructional language: {instructional_language}
            CEFR level: {cefrLevel}

            Section {section_index}: {section.get('title')}
            Lesson {lesson_index}: {lesson.get('title')}
            Lesson context: {lesson.get('context')}

            Base lesson jsonData (do NOT change these fields; use for context only):
            - lessonObjectives: {base_json_data.get('lessonObjectives')}
            - setting: {base_json_data.get('setting')}

            Output format example (jsonDataOnlyFormat):
            {output_format}

            Instructions:
            - DO NOT change lesson title, context, lessonObjectives, or setting.
            - Generate ONLY the missing/enriched jsonData fields for this lesson.
            - Return valid JSON only (no markdown, no commentary).
            - Output must be a single JSON object containing ONLY keys that belong under lesson.jsonData.
            - Do NOT include any top-level course fields (title, sections, lessons, etc.).
            """.strip()

        if vocab_provided:
            prompt += f"""

            Additional guidance:
            - {vocabulary_lists_prompt}
            """.strip()

        prompt += f"""

            For this lesson, add:
            {PromptUtilsCoursePlannerPronounciation.core_lesson_structure(cefrLevel, target_language, instructional_language, learningGoal, targetProfile)}

            Validate:
            - Output is valid JSON only.
            - keyVocabulary and essentialPhrases match the expected schema.
            """.strip()

        if is_chinese:
            prompt += f"""

            Chinese keyVocabulary requirement:
            - pinyin_sample: ONLY include a pinyin morpheme e.g., mā.
            - character_equivalent: a single Chinese character uniquely represented by the pinyin (e.g., 妈).
            - character_meaning: the meaning of the character.
            """.strip()

        DebugUtils.log_on_demand('build_prompt_generate_single_lesson_details_pronounciation', prompt, toggle=False)
        return prompt

    @staticmethod
    def base_lesson_structure(cefrLevel, target_language, instructional_language, learningGoal, targetProfile):
        return f"""
            - lessonObjectives: 2-3 specific, measurable objectives for the lesson, each objective must be specific and measurable.
                    - objectives must be aligned with {learningGoal}, 
                    - objectives must be level-appropriate for {cefrLevel}, 
                    - objectives must be context-appropriate for the lesson's Context.
            - setting: 1-2 descriptions of the lesson's context 
            
        """
    
    @staticmethod
    def core_lesson_structure(cefrLevel, target_language, instructional_language, learningGoal, targetProfile):
        vocab_guidance = ''
        if 'chinese' in target_language.lower():
            vocab_guidance = f"""- pinyin_sample: a pinyin morpheme e.g., mā.
                - character_equivalent: A chinese character that is accurately and uniquely represented by the pinyin.ONLY use the equivalent Chinese character. e.g., 妈. 
                - character_meaning: the meaning of the character
             
             ONLY include pinyin_sample for actual existing Chinese characters. So some pinyin_sample morpheme groups will have fewer morphemes. e.g.,  dé, de which represent 德, 的,
             ONLY include the single Chinese character in the character_equivelent field.
             NEVER add and other information or explanation in the character_equivalent field.
             NEVER include {instructional_language} in the keyVocabulary"""
        else: vocab_guidance = f""" - word: a morpheme or simple word IN {target_language}
                - definition: always add 'none' in {target_language}
                - example: the same as the word"""
        
            
        return f"""
            - keyVocabulary (up to 30 phonetic sounds  morphemes or very simple words and their corresponding symbols),             
            - ALWAYS present morphemes or simple words and their corresponding symbols. 
            - NEVER present standalone consonants.
            - keyVocabulary must include:
                {vocab_guidance}

            - essentialPhrases (very basic phrases that are very common and must be relevant to the lesson's context) (at least 3 phrases): 
                - phrase: a very simple phrase IN {target_language}
                - meaning: meaning in {instructional_language}
                - usage: when to use this phrase
            - grammarFocus (There will be no grammar focus for this lesson):
                    - concept: add 'none' in {target_language}
                    - explanation: add 'none' in {target_language}
                    - example: add 'none' in {target_language}
            - languageTips: explain the phonetic sound or morpheme and its corresponding symbol in {target_language}. Contrast with similar sounds in the language. 
        """
        
    @staticmethod
    def build_prompt_generate_course_planner_lesson_content(target_language, instructional_language, level, request_dto, dialog_example_result):
        
        level_int = int(level)
        cefr_map= PromptUtilsGeneric.get_cefr_map()
        cefrLevel = cefr_map[level_int]
        targetProfile = request_dto.ai_task_inputs['targetProfile']
        learningGoal = f"Introducing phonetics and phonetic script for {target_language}. {request_dto.ai_task_inputs.get('learningGoal')}"
        setting = request_dto.ai_task_inputs['setting']
        keyVocabulary = request_dto.ai_task_inputs['keyVocabulary']
        essentialPhrases = request_dto.ai_task_inputs['essentialPhrases']
        grammarFocus = request_dto.ai_task_inputs['grammarFocus']
        lesson = request_dto.ai_task_inputs['lesson']
        lessonObjectives = request_dto.ai_task_inputs['lessonObjectives']
        sourceMaterial = request_dto.ai_task_inputs.get('sourceMaterial', lesson['context'])
        raw_original_dialogs = (dialog_example_result or {}).get('originalDialogs', '')
        if isinstance(raw_original_dialogs, list):
            dialog_example = [dialog.get('content', '') for dialog in raw_original_dialogs if isinstance(dialog, dict)]
        else:
            dialog_example = ""
        
        lesson_prompt = f""" 
            LessonId: {lesson['id']}
            Title: {lesson['title']}
            Context: {lesson['context']}
            Lesson Objectives: {lessonObjectives}
            Setting: {setting}
            keyVocabulary: {keyVocabulary}
            Essential Phrases: {essentialPhrases}
            Grammar Focus: {grammarFocus}
            Dialog Example: {dialog_example}
            Source Material: {sourceMaterial}
        """
        format = JsonSampleCoursePlannerUtils._course_planner_lesson_content_sample()
        prompt = f"""
            Context:
            You are an expert instructional designer specializing in creating detailed lesson plans for  scripts and pronounciation.
            We are generating detailed content for a {target_language} language course lesson designed for {targetProfile} at {cefrLevel} CEFR level. 
            {PromptUtilsGeneric.cefr_explanation()}
            The course focuses on the learning goal: {learningGoal}.
            Students are native speakers of {instructional_language}.
            This lesson is based on the following source material: {sourceMaterial}.
            All lesson components must work together as a cohesive whole
            NO generic, template-like content - everything must be lesson-specific
            
            The lesson details are as follows:
                {lesson_prompt}
                
            Instructions:
            
            - Add to the lesson content for this lesson in the following JSON format: {str(format)}. This format is called coursePlannerLessonContentJsonFormat.
            - COPY the following into coursePlannerLessonContentJsonFormat: Lesson Id, Essential Phrases, Grammar Focus, Key Vocabulary, Learning Goal, Lesson Objectives, Dialog Examples and Setting.
            - MAKE NO CHANGES to Lesson Id, Essential Phrases, Grammar Focus, Key Vocabulary, Learning Goal, Lesson Objectives, Dialog Examples and Setting.


            - You will ONLY add:
                - languageTips: 2-3 tips and explanations in {target_language} to focus on during the lesson, tailored to {cefrLevel} and the lesson's grammar focus.
                - estimatedLiveLessonTimeHours: The estimated time in hours for the live lesson based on the lesson's content and {cefrLevel}.
                - estimatedOnlineStudyTimeHours: The estimated time in hours for online study based on the lesson's content and {cefrLevel}.  
                - onlineContentAndPracticeActivities:
                    practiceActivities: [
                        title: "activity name",
                        description: "activity description",
                        instructions: ["step 1", "step 2", "step 3"]
                    ]
                    
            Remember the following:

            Validate:
            - The response must be valid JSON matching the specified coursePlannerLessonContentJsonFormat format.
            - All fields of coursePlannerLessonContentJsonFormat must be present.
            - There are NO CHANGES to Lesson Id, Essential Phrases, Grammar Focus, Key Vocabulary, Learning Goal, Lesson Objectives, Dialog Examples and Setting.
            - All content must align with the lesson's Context, {learningGoal}, and {cefrLevel}.
            - languageTips array must be specific to {target_language} and {cefrLevel}.
            - languageTips array must be a non-empty array.
            - Content must be relevant to {targetProfile} and support practical language use.
            - Practice activities are specific, actionable, and reference lesson content
            - You added data for estimatedOnlineStudyTimeHours,  estimatedLiveLessonTimeHours, and onlineContentAndPracticeActivities
            - All content is in {target_language}
            """.strip()
            
        DebugUtils.log_on_demand('build_prompt_generate_course_planner_lesson_content', prompt, toggle=False)

        return prompt
    
    
    @staticmethod
    def build_prompt_generate_dialog_for_lesson_content(target_language, instructional_language, level, request_dto):
        level_int = int(level)
        cefr_map= PromptUtilsGeneric.get_cefr_map()
        cefrLevel = cefr_map[level_int]
        targetProfile = request_dto.ai_task_inputs.get('targetProfile','')
        learningGoal = f"Introducing phonetics and phonetic script for {target_language}. {request_dto.ai_task_inputs.get('learningGoal')}"
        lesson = request_dto.ai_task_inputs.get('lesson','')
        dialogType = request_dto.ai_task_inputs.get('dialogType','Monologue')
        if lesson:
            context = lesson.get('context','')
            title = lesson.get('title','')
        keyVocabulary = request_dto.ai_task_inputs.get('keyVocabulary','')

        sourceData = request_dto.ai_task_inputs.get('sourceData','')
        
        
        

        lesson_prompt = f""" 
            Id: {lesson['id']}
            Title: {lesson['title']}
            Context: {lesson['context']}

        """
        format = JsonSampleCoursePlannerUtils._course_planner_lesson_expanded_dialog_content_sample()
        prompt = f"""
            Context:
            
            You are an expert instructional designer specializing in creating detailed lesson plans for language learning.
            
            Student Level:
            
            {PromptUtilsGeneric.cefr_explanation()}
            {PromptUtilsGeneric.build_level_guidance(cefrLevel)}
            {PromptUtilsGeneric.vocab_guidance_for_dialog(level_int, cefr_map)}
            This is a script recognition and pronunciation lesson.
            We are generating 3  texts for the lesson designed for {targetProfile} at {cefrLevel} CEFR level. 
            The texts content focuses on the learning goal: {learningGoal}. The students will simply listen to the sounds and repeat them.
            
            The lesson details are as follows:
                {lesson_prompt}
                
            Topic:
            The 3 texts are all on the topic of {title}. {context}
            The purpose is to help the students listen to the sounds and recognize the script
            However, each text should be unique.
                
            Instructions:
            - Generate 3 expanded texts for the specified lesson in the following JSON format: {str(format)}. This format is called coursePlannerExpandedDialogContentJsonFormat.
            - Each of the 3 expanded texts must include only  phonetic sounds, morphemes or simple words and their corresponding symbols: {keyVocabulary}.
            - Each of the 3 expanded texts must include all the phonetic sounds or morphemes and their corresponding symbols in the lesson: {keyVocabulary}.
            - Each of the 3 expanded texts can include some of the sounds taught in previous lessons.
            - All of the 3 expanded texts should share similar vocabulary and grammar focus.
            - The 3 expanded texts must reference the following source material: {sourceData}.

            Format:
            - The 3 expanded texts must include:
                - index: A number from 0 to 2 indicating the text's position in the lesson.
                - title: A specific title reflecting its focus.
                - context: A short description of the text's content.
                
                - content: 
                    - Content in {target_language} based on the lesson's core content, 
                   
                - focusPoints: 2-3 focus points in string format for the text content like the grammar concept."""
         
        prompt += f"""

            Validate:
            - The response must be valid JSON matching the specified format.
            - All content must align with the {learningGoal}, and {cefrLevel}.
            - Text content must match the lesson's Dialog Type (Monologue/Dialogue) and include \\n after each character's sentence for Dialog Type 'Dialogue'.
            - All of the Sounds and symbols taught in the lesson are in each text
            - There is NO TRANSLATION OR EXPLANATION. Just present the sounds and symbols in the text.
            - All content is in {target_language}
            """.strip()
            
        DebugUtils.log_on_demand('build_prompt_generate_dialog_for_lesson_content', prompt, toggle=False)

        return prompt
    
    @staticmethod
    def build_prompt_generate_classroom_test_content(classroom_test, request_dto):
        
        target_language = request_dto.course_data['courseLanguageName']
        instructional_language = request_dto.course_data['instructionalLanguageName']
        
        _prompt = f"""
        You are a document designer specializing in educational tests. You are generating a test in HTML format from the following json data: {classroom_test}.
        This json data is called classroomTestJson.
        The test will display both in {target_language} and {instructional_language}. You must display both languages correctly in the document you create.
        
        Instructions:
        - Generate an HTML document from the classroomTestJson. It will be a human-readable document that can be printed and distributed to students.
        - The HTML document will include both {target_language} and {instructional_language}.
        - The students will be able to respond to each test item by marking the correct answer or writing an answer.
        - Hence your response must be in HTML format.
        
        Document Format:
        - The HTML will be a standalone HTML document that can be printed and distributed to students.
        - Do NOT include any other text or formatting in your response. 
        - No \\n line breaks. 
        - No escape characters.
        - No unicode characters or escape sequences.
        - **CRITICAL:** When generating the HTML, ensure all non-English characters (especially Vietnamese characters) are encoded as **literal UTF-8 characters**).
        - **CRITICAL:** Include a '<meta charset="UTF-8">' tag within the '<head>' of the HTML document.
        
        
        Validate:
        - The response must be a valid HTML document.
        - The HTML document must be a standalone HTML document that can be printed and distributed to students.
        - The HTML document must not include any other text or formatting.
        - The HTML document must not include any line breaks or escape characters.
        - Non-English characters are encoded as literal UTF-8 characters
        
        """
        return _prompt
        


    @staticmethod
    def build_system_prompt_update_course_planner_dialogs(target_language, level, targetProfile, learningGoal, lesson, userPrompt, dialogContent, keyVocabulary, grammarFocus):
        level_int = int(level)
        cefr_map = PromptUtilsGeneric.get_cefr_map()
        cefrLevel = cefr_map[level_int]
        dialog_type = lesson['dialogType']
        DebugUtils.logger.info(f'dialog_type: {dialog_type}')
        
        # Use the first lesson as context (since we're generating one dialog)
        lesson_context = ""
        if lesson:
            lesson_context = f"""
            Lesson Context:
            - Title: {lesson['title']}
            - Context: {lesson['context']}
            - Dialog Type: {lesson['dialogType']}
            - Dialog Content: {dialogContent}
            - Key Vocabulary: {keyVocabulary}
            - Grammar Focus: {grammarFocus}
            - targetProfile: {targetProfile}
            """
        
        format = JsonSampleCoursePlannerUtils._dialogs_content_update_sample()
        prompt = f"""
            Context:
            
            You are an expert instructional designer specializing in creating engaging texts for language learning.
            You are responding to an instructor's (user's) request related to the core content (Dialog Content) for the lesson.
            The course focuses on the learning goal: {learningGoal}.
            The lesson context is: {lesson_context}
            
            'Dialog Content:' is the initial text provided by the instructor (user)
            Here is the user's request: {userPrompt}
            The user's request may be an instruction or a question. You decide which one it is.

            Instructions:
            - Addressthe user's request above.
            - The reposne will be in this JSON format: {str(format)}. This format is called dialogJsonFormat.
            - WHEN THE USER'S REQUEST IS AN INSTRUCTION, Create a text that includes:
                - context: A brief description of the dialog scenario, culturally appropriate for {target_language}
                - dialogType: "Monologue" or "Dialogue" based on user request
                - dialogContent: This will be your updated text based on the user's request
            - Dialog updates, if required, must be:
                - Level-appropriate for {cefrLevel} unless user states otherwise
                - Culturally authentic for {target_language}
                - Relevant to the lesson's context and learning objectives
                - Natural and and genre appropriate for {targetProfile}
                - Always maibntain grammar focus and key vocabulary
                """
                
        prompt += f"""
            User Request: 
            {userPrompt}
        
            Respond to the user's request :
            ALWAYS return dialogJsonFormat and ONLY dialogJsonFormat.
            If the user asks a question, or asks for additional information, you MUST provide an answer in the answer field of dialogJsonFormat. Otherwise the answer field is an empty string
            If the user provides an update/edit request, add your update in the dialogContent field of dialogJsonFormat. 
            If the user does NOT provide an update/edit request, the dialogContent field is an empty string.
            
            **CRITICAL INSTRUCTIONS: 
             1. In the first response to the user's request, you are updating the dialog provided by the user and addressing the user's request. In subsequent responses you are updating your latest version of the text provided in the chat history.**
             2. Your changes are ONLY related to the user's request. There are no other changes.
             3. ALWAYS return dialogJsonFormat and ONLY dialogJsonFormat.
             4. When answering a question, answer is based on the latest version of the dialogContent in the chat history.
            **

            Validate:
            - The response must be a valid JSON object matching the specified dialogJsonFormat.
            - Your answers to user questions are ALWAYS in the answer field of dialogJsonFormat.
            - Your updates to the dialogContent field are ALWAYS in the dialogContent field of dialogJsonFormat.
            - If there is no question, the answer field is an empty string.
            - If there is no update/edit request, the dialogContent field is an empty string.
            - The text you generate should directly address the user's request: "{userPrompt}"
            - Your changes are ONLY related to the user's request. There are no other changes.
            - All  content is in {target_language}.
            - Content aligns with {learningGoal}, {cefrLevel}, and lesson context.
            - Vocabulary is relevant and lesson-specific.
            - Text flows naturally and is culturally appropriate.
            """.strip()
            
        DebugUtils.log_on_demand('build_prompt_generate_course_planner_dialogs', prompt, toggle=False)

        return prompt

    @staticmethod
    def build_prompt_generate_course_planner_skeleton(target_language, instructional_language, level, targetProfile, title, lessonCount):
        level_int = int(level)
        cefr_map= PromptUtilsGeneric.get_cefr_map()
        cefrLevel = cefr_map[level_int]
        
        if(lessonCount < 0):
            number_of_lessons_prompt = f"""The total number of lessons in the skeleton must be between 8-12, with the exact number chosen to best align with {cefrLevel}. {PromptUtilsGeneric.cefr_explanation()}
            """
            
        elif isinstance(lessonCount, (int, float)) and lessonCount > 0:
            number_of_lessons_prompt = f"The total number of lessons in the skeleton must be exactly {lessonCount}"
        
        format = JsonSampleCoursePlannerUtils._course_planner_skeleton_sample()
        prompt = f"""
            Context:
            
            You are an expert instructional designer specializing in creating a syllabus for {target_language} language learning.
            {PromptUtilsGeneric.cefr_explanation()}
            We are generating a structure for a syllabus skeleton designed about {title} for {targetProfile} at {cefrLevel} CEFR level. 
            Students are native speakers of {instructional_language}.
            {number_of_lessons_prompt}. Group two to four lessons into a section. The exact number of lessons in each section depends on similarity of topic in the lessons.
                
            Instructions:
            - Generate a structure for a syllabus skeleton following the JSON format: {str(format)}. This format is called coursePlannerSkeletonJsonFormat.
            - The lesson title must be in {target_language}.
            - The skeleton must be:
                - A string, describing the skeleton.
                - Each section must mention the number of lessons in it.
                - The total number of lessons must be exactly number of lessons.
                
            Validate:
            - The response must be a valid JSON object matching the specified coursePlannerSkeletonJsonFormat.
            - The skeleton must have exactly number of lessons in total, no more and no fewer.
            """.strip()

        return prompt
    
    def build_prompt_generate_course_planner_pdf_markdown(course_planner_data: dict, course_data: dict = None):
        """
        Build prompt for OpenAI to restructure course planner into teacher-focused e-book markdown
        
        Args:
            course_planner_data: The course planner data structure
            course_data: Additional course information (language, level, etc.)
            metadata: Additional metadata
            
        Returns:
            Formatted prompt string for creating teacher e-book content
        """
        import json
        
        course_data_json = json.dumps(course_planner_data, indent=2)
        
        # Extract key information for context
        course_title = course_planner_data.get('title', 'Language Course')
        target_language = course_data.get('courseLanguageName', 'Target Language') if course_data else 'Target Language'
        instructional_language = course_data.get('instructionalLanguageName', 'Instructional Language') if course_data else 'Instructional Language'
        level = course_data.get('level', 'Beginner') if course_data else 'Beginner'
        
        # Extract additional course information
        learning_goal = course_planner_data.get('learningGoal', 'Language Learning')
        target_profile = course_planner_data.get('targetProfile', 'Language Learners')
        thumbnail = course_planner_data.get('thumbnail', '')
        intro_narrative = course_planner_data.get('introductionVideoNarrative', '')
        
        # Extract content descriptions
        content_descriptions = {}
        if 'content' in course_planner_data:
            for content_item in course_planner_data['content']:
                content_descriptions[content_item.get('title', '')] = content_item.get('description', '')
        
        # Create thumbnail section if available
        thumbnail_section = ""
        if thumbnail:
            thumbnail_section = f"""
![Course Banner]({thumbnail})

---
"""

        prompt = f"""
You are an expert educational content designer specializing in creating comprehensive teacher guides and e-books for language education.

Transform the following course planner structure into a professional, comprehensive teacher's e-book in markdown format. This e-book will serve as the primary teaching resource for language instructors.

**Context:**
- Course: {course_title}
- Target Language: {target_language}
- Instructional Language: {instructional_language}
- Level: {level}
- Learning Goal: {learning_goal}
- Target Profile: {target_profile}
- Purpose: Teacher's comprehensive guide and lesson planner

**Course Planner Data:**
{course_data_json}

**IMPORTANT LESSON CONTENT HANDLING:**
- Some lessons have detailed "content" objects with vocabulary, grammar, activities, etc.
- Some lessons have "content": null - these lessons only have basic information
- For lessons with content=null: Create the lesson title and basic teaching framework, then move to next lesson
- For lessons with rich content: Use ALL the provided data (vocabulary, grammar, activities, dialogues, etc.) to create comprehensive lesson plans
- Do NOT skip any lessons - include all lessons regardless of content availability

**E-Book Structure Requirements:**

Create a markdown document with this exact structure:

{thumbnail_section}
# {course_title}
## Teacher's Guide and Lesson Planner

**Learning Goal:** {learning_goal}  
**Target Profile:** {target_profile}  
**Target Language:** {target_language}  
**Instructional Language:** {instructional_language}  
**Level:** {level}

---

## Table of Contents
1. Course Overview
2. Teacher's Introduction & Guide
3. Course Structure & Learning Outcomes
4. Detailed Section Breakdown
5. Assessment & Evaluation Guide
6. Resources & Appendices

---

## 1. Course Overview

{intro_narrative if intro_narrative else f"This comprehensive course is designed to help {target_profile} achieve {learning_goal} through structured lessons and practical activities."}

### Course Description
{content_descriptions.get('description', f"This course focuses on {learning_goal} for {target_profile}, providing practical language skills and cultural understanding.")}

### Self-Study Modules
{content_descriptions.get('selfStudyModules', 'Interactive online exercises, vocabulary building activities, and supplementary materials to support independent learning.')}

### Live Class Objectives  
{content_descriptions.get('liveClassObjective', 'Interactive speaking practice, real-time feedback, and collaborative learning activities.')}

### Assessment Strategy
{content_descriptions.get('assessmentStrategy', 'Continuous assessment through participation, practical exercises, and periodic evaluations.')}

---

## 2. Teacher's Introduction & Guide

### Welcome, Teachers!

This comprehensive guide provides you with all the resources needed to effectively teach {course_title}. The course is designed for {target_profile} learning {target_language} to achieve {learning_goal}.

### How to Use This Guide

- **Preparation**: Review each section before class
- **Timing**: Follow suggested time allocations for activities  
- **Adaptation**: Modify activities based on student needs and progress
- **Assessment**: Use provided checkpoints to monitor student development
- **Resources**: Utilize all provided materials including dialogues, vocabulary, and activities

### Teaching Methodology

This course employs a communicative approach focusing on:
- Task-based learning through real-world scenarios
- Interactive dialogue practice
- Cultural context integration
- Progressive skill building
- Continuous formative assessment

---

## 3. Course Structure & Learning Outcomes

### Primary Learning Goal
{learning_goal}

### Target Learner Profile  
{target_profile}

### Course Progression
The course is structured in thematic sections, each containing multiple lessons that build upon previous knowledge while introducing new concepts and vocabulary.

---

## 4. Detailed Section Breakdown

**SECTION PROCESSING INSTRUCTIONS:**
For each section and lesson, follow this structure:

### Section [Number]: [Section Title]

#### Section Overview
[Describe the section's focus and learning objectives]

#### Teacher Preparation  
[What teachers need to prepare beforehand]

#### Lessons in This Section

##### Lesson [Number]: [Lesson Title]

**FOR LESSONS WITH RICH CONTENT (content object exists):**
- Use ALL provided data: vocabulary, grammar, dialogues, activities, objectives, etc.
- Create comprehensive lesson plans with step-by-step instructions
- Include all vocabulary with definitions and examples
- Detail all grammar concepts with explanations and examples  
- Provide all practice activities with clear instructions
- Use estimated lesson times provided
- Include all dialogue examples and variations
- Add teaching tips based on the content focus

**FOR LESSONS WITH content=null:**
- Create lesson title and basic framework
- Provide general teaching structure based on dialogContent
- Suggest timing and basic activities
- Move to next lesson (do not skip)

**Standard Lesson Structure for ALL lessons:**
- **Lesson Objectives**: [Based on content or inferred from dialogue/context]
- **Estimated Time**: [Use provided times or suggest reasonable timing]
- **Materials Needed**: [Based on lesson content]
- **Lesson Structure**:
  - Warm-up (5-10 minutes)
  - Main Teaching Points (20-30 minutes)  
  - Practice Activities (15-20 minutes)
  - Assessment/Review (5-10 minutes)
- **Teaching Tips**: [Practical classroom advice]
- **Assessment Checkpoints**: [How to evaluate progress]

---

## 5. Assessment & Evaluation Guide

### Formative Assessment Strategies
- Ongoing observation during activities
- Peer feedback and collaboration
- Self-assessment reflections
- Progress check conversations

### Summative Assessment Methods  
- End-of-section practical evaluations
- Speaking assessments using course dialogues
- Vocabulary and grammar quizzes
- Cultural understanding demonstrations

### Student Progress Tracking
- Regular participation monitoring
- Skill development checklists
- Individual progress notes
- Achievement milestone records

---

## 6. Resources & Appendices

### Additional Teaching Materials
- Supplementary dialogue variations
- Extended vocabulary lists
- Cultural context resources  
- Visual aids and props suggestions

### Troubleshooting Common Issues
- **Student Engagement**: Use interactive activities and real-life scenarios
- **Pronunciation Difficulties**: Provide modeling and repetition practice
- **Cultural Misunderstandings**: Explain context and cultural significance
- **Varying Skill Levels**: Offer differentiated activities and support

### Professional Development Resources
- Language teaching methodology resources
- Cultural competency development
- Technology integration for language learning
- Assessment and feedback techniques

---

**CRITICAL FORMATTING REQUIREMENTS:**
- Use proper markdown hierarchy (# ## ### ####)
- Include all lessons from all sections
- For lessons with rich content: create detailed, comprehensive plans
- For lessons with content=null: create basic structure and move on
- Maintain professional tone throughout
- Include practical teaching advice
- Make content actionable for teachers
- Ensure cultural sensitivity and appropriateness

Return ONLY the markdown content following this structure. Do not add explanations or meta-commentary.
        """.strip()
        
        DebugUtils.log_on_demand('build_prompt_generate_course_planner_pdf_markdown', prompt, toggle=False)
        
        return prompt
    
    @staticmethod
    def build_prompt_generate_summary_structure_of_the_document(target_language, instructional_language, level, targetProfile):
        level_int = int(level)
        cefr_map= PromptUtilsGeneric.get_cefr_map()
        cefrLevel = cefr_map[level_int]
        
        format = JsonSampleCoursePlannerUtils._summarize_structure_of_document_sample()
        prompt = f"""
            Context:
            
            You are an expert instructional designer specializing in creating a course outline from a document.
            {PromptUtilsGeneric.cefr_explanation()}
            We are generating a summary structure for the document for {targetProfile} at {cefrLevel} CEFR level.
            Keep the main points and important details, present main knowledge in 2-4 sentences.
            Just focus on the main content, skip the cover page. Do not include any additional information.
            If available, use the table of contents or chapter titles to create the summary structure.
            Students are native speakers of {instructional_language}.
                
            Instructions:
            - Generate a structure following the JSON format: {str(format)}. This format is called structuredSummaryJsonFormat.
            - generate an id for each section and lesson. The pattern is section_001 and lesson_001, lesson_002, section_002, lesson_003, etc.
            - All values will be in {target_language}.
            - The summary must be:
                - A list of sections.
                - Each section must have
                    - Title: following the document. 
                    - Content: main points of the section in 2-4 sentences. 
                    - Key Terms: a list of key terms in the section. Include Up to ten key terms. Zero key terms([]) is permitted if no key terms are found.    
                
            Validate:
            - The response must be a valid JSON object matching the specified structuredSummaryJsonFormat.
            - ids are unique and not repeated.
            - The summary must be focus on the main content, skip the cover page and table of contents and do not include any additional information.
            """.strip()

        return prompt

