from apps.ai.utils.json_sample_course_planner_utils import JsonSampleCoursePlannerUtils
from apps.ai.utils.debug_utils import DebugUtils
from apps.ai.prompts.prompt_utils_generic import PromptUtilsGeneric
import logging

class PromptUtilsCoursePlannerSkills:
    
    logger = logging.getLogger('prompt_utils_course_planner')
    
    
    
    @staticmethod
    def build_prompt_generate_skill_course_planner(request_dto, structured_prompt, lessonCount, target_language, instructional_language, level):
        ai_inputs = request_dto.ai_task_inputs if hasattr(request_dto, 'ai_task_inputs') else {}
        prompt = ai_inputs.get('prompt')
        title = ai_inputs.get('title')
        learningGoal = ai_inputs.get('learningGoal')
        targetProfile = ai_inputs.get('targetProfile')
        documents = ai_inputs.get('documents') or []
        level = int(level)
        level_map = PromptUtilsGeneric.get_skills_level_map()
        skill_level = level_map[level]
        valid_lesson_count = ""
        
        if structured_prompt is None or len(structured_prompt) == 0:
            if(lessonCount <= 0):
                valid_lesson_count = f"- The syllabus must have 8-12 lessons, with the exact number chosen to best align with {learningGoal} and {skill_level}. Ensuring each section contains 2-4 lessons"
            elif isinstance(lessonCount, (int, float)) and lessonCount > 0:
                valid_lesson_count = f"- There will be exactly {lessonCount} lessons in the syllabus. Group related lessons into sections with 2 to 4 lessons per section"
        else:
            valid_lesson_count = f"- The number of lessons must be optimized based on the syllabus structure provided below."
            
        documents_prompt = ""
        if documents is not None and len(documents) > 0:
            documents_prompt = f"- The syllabus must be based on the following document content: {documents}."

        format = JsonSampleCoursePlannerUtils._course_planner_base_sample()
        prompt = f"""
            Context:

            We are creating a detailed syllabus in {target_language} that teaches a skills course designed for {targetProfile} on this topic: {title}. 
            The syllabus should focus on {skill_level} competency. 
            Learning goal of the course is as follows: {learningGoal}"""
            
        prompt += f"""Student Level:
            Ensure the syllabus is suited to {skill_level} learners of {title}.
            Ensure the syllabus is in {target_language}.

            """
        
        if structured_prompt is not None and structured_prompt != "":
            prompt += f"""
            Syllabus Structure:
            The syllabus structure will be as follows: 
            Apply the id of the syllabus structure to each section and lesson you create.
            All lessons must have a id.
            The pattern is section_001 and lesson_001.
            Lesson Titles will be copied exactly from lesson titles in the syllabus structure.
            
            {structured_prompt}.
            
        Source Material:
        
            """
            
        if documents_prompt is not None and documents_prompt != "":
                prompt += f"- {documents_prompt}."
        else:
            prompt += f"""- Select authentic, level-appropriate resources for {target_language} and {skill_level} (e.g., textbooks, podcasts, videos, or articles) that align with {title} and {learningGoal}.
            """
            
        prompt += f"""

            Instructions:
            - No matter the language of the source material, the course syllabus must be in {target_language}.
            - Generate a course syllabus in {target_language} and return in exactly this json format: {str(format)}. This format is called coursePlannerJsonFormat
            """
        if lessonCount > 0: 
            prompt += f"""
            - There are exactly {lessonCount} lessons in the syllabus. {valid_lesson_count}
            """
        else:
            prompt += f"""
            - {valid_lesson_count}
            """.strip()
        prompt += f"""
            - The course syllabus should include:
                - Course metadata: 
                    - title: A concise course title reflecting {title} and {target_language}.
                    - description: A brief overview of the course, including its purpose, its level ({skill_level}), and relevance to {targetProfile}.
                    - introductionVideoNarrative: A brief narrative (in {target_language}, 10-15 sentences) for an introductory video, outlining the course’s purpose, structure, and benefits for {targetProfile}.
                    - learningOutcome: Specific, measurable outcomes aligned with {learningGoal} and {skill_level}.
                    - selfStudyModules: A description of self-study components (e.g., online exercises, terminology apps, or readings) to support independent learning.
                    - liveClassObjective: Goals for live classes (e.g., interactive speaking practice, group discussions) tailored to {targetProfile} and {skill_level}.
                    - assessmentStrategy: A mix of formative (e.g., quizzes, participation) and summative (e.g., final presentation, written exam) assessments tied to {learningGoal}
                - Sections breakdown: 
                    - title: A thematic title for the section (e.g., “Greetings and Introductions” for A1).
                    - index: A number indicating the section's position in the course. This is mandatory.
                    - lessons: Exactly four lessons per section, each with:
                        - index: A number from 0 to 3 indicating the lesson's position in the section. This is mandatory. Isolated from other sections.
                        - title: A specific lesson title reflecting its focus.
                        - context: A short description for this lesson content, ensuring alignment with {learningGoal} and {skill_level}.
                        {PromptUtilsCoursePlannerSkills.base_lesson_structure_skills(skill_level, target_language, learningGoal, targetProfile)}

                        
            - Ensure lessons within each section reinforce similar content (e.g., vocabulary, grammar) for repetitive learning, as specified in the context.
            - Incorporate modern language teaching strategies (e.g., communicative approach, task-based learning) in dialogContent and liveClassObjective.
            
            Validate:
            - Your response is in coursePlannerJsonFormat.
            - Your response is valid JSON only.
            - Lessons within each section reinforce similar content for repetitive learning.
            - lessonObjectives are level-appropriate for {skill_level}.
            - lessonObjectives progress in complexity from one lesson to the next.
            - selfStudyModules and liveClassObjective support {learningGoal} and {targetProfile}.
            - For dialogType 'Dialogue', dialogContent must include a newline character (\\n) after each character's sentence.
            - keyVocabulary, essentialPhrases, lessonObjectives, setting, grammarFocus, and languageTips are culturally appropriate and level-appropriate for {skill_level} learners.
            - There are at least 3 and at most 7 keyVocabulary for each lesson.
            """.strip()
        if lessonCount > 0: 
            prompt += f"""
            - There are exactly {lessonCount} lessons in the syllabus.
            """.strip()
            
        DebugUtils.log_on_demand('build_prompt_generate_skill_course_planner', prompt, toggle=False)

        return prompt
    
    @staticmethod
    def build_prompt_generate_course_planner_details(request_dto, json_base_response, target_language, instructional_language, level):
        ai_inputs = request_dto.ai_task_inputs if hasattr(request_dto, 'ai_task_inputs') else {}
        prompt = ai_inputs.get('prompt')
        title = ai_inputs.get('title')
        learningGoal = ai_inputs.get('learningGoal')
        targetProfile = ai_inputs.get('targetProfile')
        documents = ai_inputs.get('documents') or []
        level = int(level)
        level_map = PromptUtilsGeneric.get_skills_level_map()
        skill_level = level_map[level]
           
        documents_prompt = ""
        if documents is not None and len(documents) > 0:
            documents_prompt = f"""- The syllabus should include reference to ideas and concepts in the following document content: 
            - Integrate into a coherent syllabus.
            {documents}."""
            
        format = JsonSampleCoursePlannerUtils._course_planner_sample()

        
        prompt = f"""
            Context:
            
            The existing syllabus is as follows:
            {json_base_response}
           
            We are adding details to the above syllabus which is teaching competence for {targetProfile} on this topic {title}. 
            The syllabus should focus on {skill_level}. """
        
        prompt+= """Source Material:"""
            
        if documents_prompt is not None and documents_prompt != "":
                prompt += f"- {documents_prompt}."
        else:
            prompt += f"""- Select authentic, level-appropriate resources for {target_language} and {skill_level} (e.g., textbooks, podcasts, videos, or articles) that align with {title} and {learningGoal}.
            
            """
        prompt += f"""
            Instructions:
            - DO NOT change the existing course syllabus content. Only add details to the existing course syllabus.
            - Add detail to the existing course syllabus with the following format: {str(format)}. This format is called coursePlannerJsonFormat
            - The course syllabus must be in {target_language}.
            - Specifically, for each lesson you will add:
               {PromptUtilsCoursePlannerSkills.core_lesson_structure_skills(skill_level, target_language, instructional_language, targetProfile)}
                                    
            Validate:
            - Your response strictly matches coursePlannerJsonFormat.
            - Your response is valid JSON only.
            - You created keyVocabulary, essentialPhrases,  grammarFocus, and languageTips for each lesson.
            - keyVocabulary, essentialPhrases,  grammarFocus, and languageTips are culturally appropriate and level-appropriate for {skill_level}.
            - There are at least 3 and at most 7 keyVocabulary for each lesson.
            """.strip()
            
        DebugUtils.log_on_demand('build_prompt_generate_course_planner', prompt, toggle=False)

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
        level = int(level)
        level_map = PromptUtilsGeneric.get_skills_level_map()
        skill_level = level_map[level]

        base_json_data = lesson.get("jsonData", {})
        output_format = JsonSampleCoursePlannerUtils._course_planner_skills_json_data_only_sample()

        prompt = f"""
            Context:
            You are enriching exactly one lesson inside an existing skills course syllabus.

            Course topic: {title}
            Target profile: {targetProfile}
            Learning goal: {learningGoal}
            Course language: {target_language}
            Skill level: {skill_level}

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

            For this lesson, add:
            {PromptUtilsCoursePlannerSkills.core_lesson_structure_skills(skill_level, target_language, learningGoal, targetProfile)}

            Validate:
            - Output is valid JSON only.
            - keyVocabulary and essentialPhrases match the expected schema.
            - Keep grammarFocus fields as empty strings and languageTips as an empty array per schema guidance.
            """.strip()

        if lesson_vocabulary is not None:
            terms_str = ", ".join(lesson_vocabulary[:50])
            vocabulary_guidance = f"Prioritize key vocabulary for this lesson: {terms_str}"
            prompt += f"""

            Additional guidance:
            - {vocabulary_guidance}
            """.strip()

        DebugUtils.log_on_demand('build_prompt_generate_single_lesson_details_skills', prompt, toggle=False)
        return prompt


    @staticmethod
    def base_lesson_structure_skills(skill_level, target_language, learningGoal, targetProfile):
        return f"""
            - lessonObjectives: 2-3 specific, measurable objectives for the lesson, each objective must be specific and measurable.
                    - objectives must be aligned with {learningGoal}, 
                    - objectives must be level-appropriate for {target_language} learners, 
                    - objectives must be context-appropriate for the lesson's Context.
            - setting: 1-2 descriptions of the lesson's context or environment, appropriate for {skill_level} and relevant to {targetProfile}.

        """
        
    @staticmethod
    def core_lesson_structure_skills(skill_level, target_language, learningGoal, targetProfile):
        return f"""
            - keyVocabulary (Key specialist terminology that may not be understood by {skill_level} learners) 
              Create a set of between  3 and 6 terms. For each term, you will provide:
                - word: vocabulary word IN {target_language}
                - definition: One or two sentence explanation in {target_language}
                - example: example sentence IN {target_language}
            - essentialPhrases (Key specialist phrases that capture key concepts and not be understood by {skill_level} learners) (at least 3 phrases):
              Create a set of between  2 and 4 phrases. For each phrase, you will provide:
                - phrase: phrase IN {target_language}
                - meaning: meaning in {target_language}
                - usage: when to use this phrase
            - grammarFocus (this will be populated by empty strings):
                    - concept: empty string
                    - explanation: empty string
                    - example: empty string
            - languageTips: This will be populated by an empty array.
        """
    
   
    
    @staticmethod
    def build_prompt_generate_skill_course_planner_lesson_content(target_language, level, request_dto, dialog_example_result):
        level = int(level)
        level_map = PromptUtilsGeneric.get_skills_level_map()
        skill_level = level_map[level]
        targetProfile = request_dto.ai_task_inputs['targetProfile']
        learningGoal = request_dto.ai_task_inputs['learningGoal']
        setting = request_dto.ai_task_inputs['setting']
        keyVocabulary = request_dto.ai_task_inputs['keyVocabulary']
        essentialPhrases = request_dto.ai_task_inputs['essentialPhrases']
        lesson = request_dto.ai_task_inputs['lesson']
        lessonObjectives = request_dto.ai_task_inputs['lessonObjectives']
        sourceMaterial = request_dto.ai_task_inputs.get('sourceMaterial', lesson['context'])
        title = lesson['title']
        
        raw_original_dialogs = (dialog_example_result or {}).get('originalDialogs', '')
        if isinstance(raw_original_dialogs, list):
            dialog_example = [dialog.get('content', '') for dialog in raw_original_dialogs if isinstance(dialog, dict)]
        else:
            dialog_example = ""
        
        lesson_prompt = f""" 
            Id: {lesson['id']}
            Title: {lesson['title']}
            Context: {lesson['context']}
            Lesson Objectives: {lessonObjectives}
            Setting: {setting}
            Key Terminology: {keyVocabulary}
            Essential Phrases: {essentialPhrases}
            Core Text: {dialog_example}
            Source Material: {sourceMaterial}
        """
        format = JsonSampleCoursePlannerUtils._course_planner_lesson_content_sample()
        prompt = f"""
            {lesson_prompt}
            Context:
            
            You are an expert instructional designer specializing in creating detailed lesson plans  about {title} , {learningGoal}.
            We are generating a detailed skills training lesson in {target_language} designed for {targetProfile} at {skill_level} in this topic. 
            The lesson objective is: {learningGoal}.
            This lesson is based on the following source material: {sourceMaterial}.
            All lesson components must work together as a cohesive whole
            NO generic, template-like content - everything must be lesson-specific
            
            The lesson details are as follows:
                {lesson_prompt}
                
            Instructions:
           - Copy the following into coursePlannerLessonContentJsonFormat: Lesson Id, Essential Phrases, Key Terminology, Learning Goal, Lesson Objectives, Dialog Examples and Setting.

            - Add to the lesson content for this lesson in the following JSON format: {str(format)}. This format is called coursePlannerLessonContentJsonFormat.
            
            - You will add:
                - estimatedLiveLessonTimeHours: The estimated time in hours for the live lesson based on the lesson's content and {skill_level} learners.
                - estimatedOnlineStudyTimeHours: The estimated time in hours for online study based on the lesson's content and {skill_level} learners.  
                - onlineContentAndPracticeActivities:
                    practiceActivities: [
                        title: "activity name",
                        description: "activity description",
                        instructions: ["step 1", "step 2", "step 3"]
                    ]
                    
            Remember the following:
            - Incorporate modern  teaching strategies (e.g., communicative approach, task-based learning) to ensure the content is engaging and practical.
            - Ensure all content is culturally appropriate for {target_language} and level-appropriate for {skill_level}.
            **CRITICAL INSTRUCTION: Course content must be in {target_language}.**

            Validate:
            - The response must be valid JSON matching the specified coursePlannerLessonContentJsonFormat format.
            - All content must align with the lesson's Context, {learningGoal}, and {skill_level}.
            - Content must be relevant to {targetProfile} and support practical application.
            - Practice activities are specific, actionable, and reference lesson content
            - All content is interconnected and cohesive
            - No generic, template-like descriptions
            - You added data for estimatedOnlineStudyTimeHours,  estimatedLiveLessonTimeHours, and onlineContentAndPracticeActivities
            """.strip()
            
        DebugUtils.log_on_demand('build_prompt_generate_course_planner', prompt, toggle=False)

        return prompt
    
    
    @staticmethod
    def build_prompt_generate_skill_dialog_for_lesson_content(target_language, level, request_dto):
        level = int(level)
        level_map = PromptUtilsGeneric.get_skills_level_map()
        skill_level = level_map[level]
        targetProfile = request_dto.ai_task_inputs.get('targetProfile','')
        learningGoal = request_dto.ai_task_inputs.get('learningGoal','')
        lesson = request_dto.ai_task_inputs.get('lesson','')
        dialogType = request_dto.ai_task_inputs.get('dialogType','Monologue')
        if lesson:
            context = lesson.get('context','')
            title = lesson.get('title','')
        keyVocabulary = request_dto.ai_task_inputs.get('keyVocabulary','')
        essentialPhrases = request_dto.ai_task_inputs.get('essentialPhrases','')
        sourceData = request_dto.ai_task_inputs.get('sourceData','')
        
        dialog_type = dialogType
        word_count = 600
        if level > 2:
            word_count = 800
        if level > 4:
            word_count = 1000
            
        lesson_prompt = f""" 
            Id: {lesson['id']}
            Title: {lesson['title']}
            Context: {lesson['context']}

        """
        format = JsonSampleCoursePlannerUtils._course_planner_lesson_expanded_dialog_content_sample()
        prompt = f"""
            Context:
            
            You are an expert instructional designer specializing in creating detailed {target_language} lesson plans on the specialist topic of {title} for {targetProfile} at {skill_level} in this {learningGoal}.
            You are creating a detailed skills training lesson in {target_language} designed for {targetProfile} at {skill_level} in this {learningGoal}. 
            
            Student Level:
            The learners are {skill_level} learners in this topic
            
            We are generating 3 expanded {target_language} texts for the lesson designed for {targetProfile} at {skill_level} knowledge level for this topic. 
            The texts content focuses on the learning goal: {learningGoal}.
            
            The lesson details are as follows:
                {lesson_prompt}
                
            Topic:
            The 3 texts are all on the topic of {title}. {context}
            However, each text should be different in meaning and unique.
                
            Instructions:
            - Generate 3 expanded texts for the specified lesson in the following JSON format: {str(format)}. This format is called coursePlannerExpandedDialogContentJsonFormat.
            - Each of the 3 expanded texts must include sentences using all the key terminology: {keyVocabulary}.
            - Each of the 3 expanded texts must include sentences using all the essential phrases: {essentialPhrases}.
            - All of the 3 expanded texts should share similar terminology and lesson objectives.
            - The 3 expanded texts must reference the following source material: {sourceData}.

            Format:
            - The 3 expanded texts must include:
                - index: A number from 0 to 2 indicating the dialog's position in the lesson.
                - title: A specific dialog title reflecting its focus.
                - context: A short description of the content.
                
                - content: 
                    - Text content in {target_language} based on the lesson's Dialog Type and Dialog Content, 
                    - Text content must be culturally appropriate for {target_language} and level-appropriate for {skill_level} learners.
                    - Enhancing the provided Dialog Content with increasing variations and details but still suitable for {skill_level} learners. Just enough to make it interesting and engaging.
                - focusPoints: 2-3 focus points in string format for the dialog content like the grammar concept."""
        if dialog_type == 'Monologue':
            prompt += f"""
                - The text will be a monologue/speech/presentation/narrative by one person.
                - For Monologue: Use approximately {word_count} words .
                    - Each text should contain a speech, presentation, or narrative by one person.
                    - ALL text MUST be monologue-based (single speaker content)
                    - ALL text MUST be in {target_language}
                    - Use two line breaks (\\n\\n) to separate the text into paragraphs.
                    
                """
        else:
            prompt += f"""
                - The text will be a dialogue between 2 people. 
                - For Dialogue: . 
                    - Each character's line must be followed by a newline character (\\n) for clear separation and have name of the character.
                    - The total length of the dialogue is {word_count} words.
                    - ALL texts MUST be dialogue-based conversations
                    - Each dialogue must be a conversation between 2 people.
                    - Format: "Person A: [speech]\\nPerson B: [speech]\\n...
                    - Count ONLY lines that start with "Person X:" or similar speaker indicators
                    - Stage directions, descriptions, or non-dialogue text do NOT count
                    - YOU MUST COUNT AND VERIFY each dialogue meets these exact requirements
                  """          
        prompt += f"""

            Validate:
            - The response must be valid JSON matching the specified format.
            - All content must align with the {learningGoal}, and {skill_level} learners.
            - Dialog content must match the lesson's Dialog Type and include \\n after each character's sentence for Dialog Type 'Dialogue'.
            - Content must be relevant to {targetProfile} and support practical language use.
            - All content is interconnected and cohesive
            - No generic, template-like descriptions
            - All content is in {target_language}
            """.strip()
            
        DebugUtils.log_on_demand('build_prompt_generate_dialog_for_lesson_content', prompt, toggle=False)

        return prompt

    

    