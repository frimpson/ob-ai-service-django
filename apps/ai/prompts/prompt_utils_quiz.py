class PromptUtilsQuiz:
    
    @staticmethod
    def build_prompt_for_multiple_choice(topic: str, difficulty: str, target_language: str, context: str = "",
                                        course_data: dict = None, lesson_title: str = None, lesson_content: str = None):
        """
        Build prompt for multiple choice question generation
        """
        difficulty_guidance = {
            "easy": "Basic recall and comprehension. Questions should test fundamental facts and definitions.",
            "medium": "Application and analysis. Questions should require understanding concepts and applying knowledge.",
            "hard": "Synthesis and evaluation. Questions should require critical thinking and deeper analysis."
        }
        
        guidance_text = difficulty_guidance.get(
            difficulty, 
            f"Appropriate for {difficulty} proficiency level. Questions should be suitable for students at this level."
        )
        
        # Build enhanced context with course/lesson information
        context_parts = []
        if course_data:
            if course_data.get('courseTitle'):
                context_parts.append(f"Course: {course_data['courseTitle']}")
            if course_data.get('courseDescription'):
                context_parts.append(f"Course Description: {course_data['courseDescription']}")
            if course_data.get('level'):
                context_parts.append(f"Course Level: {course_data['level']}")
        
        if lesson_title:
            context_parts.append(f"Lesson: {lesson_title}")
        if lesson_content:
            context_parts.append(f"Lesson Content: {lesson_content}")
        
        if context:
            context_parts.append(f"Additional Context: {context}")
        
        context_text = "\n".join(context_parts) if context_parts else ""
        if context_text:
            context_text = f"\n{context_text}"
        
        prompt = f"""You are an expert educator creating a quiz question.
Topic: {topic}
Difficulty: {difficulty} - {guidance_text}
Language: {target_language}{context_text}

Create ONE high-quality multiple choice quiz question following these requirements:

1. Question Quality:
   - Clear, unambiguous wording
   - Appropriate for {difficulty} difficulty level
   - Relevant to "{topic}"
   - No trick questions
   - Question should be in {target_language}

2. Answer Guidelines:
   - Exactly 4 answer options
   - Correct answer must be definitively correct
   - Incorrect answers (distractors) should be plausible but clearly wrong
   - Avoid "all of the above" or "none of the above"
   - All answers should be in {target_language}

3. Provide a brief explanation (2-3 sentences) of why the correct answer is right. Explanation should be in {target_language}.

Output valid JSON ONLY (no other text):
{{
  "question": "your question here?",
  "answers": [
    {{"text": "Option 1", "is_correct": true}},
    {{"text": "Option 2", "is_correct": false}},
    {{"text": "Option 3", "is_correct": false}},
    {{"text": "Option 4", "is_correct": false}}
  ],
  "explanation": "Why Option 1 is correct...",
  "difficulty": "{difficulty}",
  "topic": "{topic}"
}}

Requirements:
- Exactly 4 answer options
- Exactly 1 correct answer (is_correct: true)
- All fields must be present
- Output must be valid JSON only"""
        
        return prompt
    
    @staticmethod
    def build_prompt_for_true_false(topic: str, difficulty: str, target_language: str, context: str = "",
                                    course_data: dict = None, lesson_title: str = None, lesson_content: str = None):
        """
        Build prompt for true/false question generation
        """
        difficulty_guidance = {
            "easy": "Basic recall and comprehension. Statements should test fundamental facts.",
            "medium": "Application and analysis. Statements should require understanding concepts.",
            "hard": "Synthesis and evaluation. Statements should require critical thinking."
        }
        
        guidance_text = difficulty_guidance.get(
            difficulty, 
            f"Appropriate for {difficulty} proficiency level. Statements should be suitable for students at this level."
        )
        
        # Build enhanced context with course/lesson information
        context_parts = []
        if course_data:
            if course_data.get('courseTitle'):
                context_parts.append(f"Course: {course_data['courseTitle']}")
            if course_data.get('courseDescription'):
                context_parts.append(f"Course Description: {course_data['courseDescription']}")
            if course_data.get('level'):
                context_parts.append(f"Course Level: {course_data['level']}")
        
        if lesson_title:
            context_parts.append(f"Lesson: {lesson_title}")
        if lesson_content:
            context_parts.append(f"Lesson Content: {lesson_content}")
        
        if context:
            context_parts.append(f"Additional Context: {context}")
        
        context_text = "\n".join(context_parts) if context_parts else ""
        if context_text:
            context_text = f"\n{context_text}"
        
        prompt = f"""You are an expert educator creating a quiz question.
Topic: {topic}
Difficulty: {difficulty} - {guidance_text}
Language: {target_language}{context_text}

Create ONE high-quality true/false quiz question following these requirements:

1. Question Quality:
   - Clear, unambiguous statement (not a question)
   - Appropriate for {difficulty} difficulty level
   - Relevant to "{topic}"
   - Statement should be in {target_language}
   - Statement should be definitively true or false (not ambiguous)

2. Answer Guidelines:
   - Exactly 2 answers: "True" and "False"
   - One answer must be correct
   - Answers should be in {target_language}

3. Provide a brief explanation (2-3 sentences) of why the statement is true or false. Explanation should be in {target_language}.

Output valid JSON ONLY (no other text):
{{
  "question": "Statement to evaluate.",
  "answers": [
    {{"text": "True", "is_correct": true}},
    {{"text": "False", "is_correct": false}}
  ],
  "explanation": "Why this is true/false...",
  "difficulty": "{difficulty}",
  "topic": "{topic}"
}}

Requirements:
- Exactly 2 answer options (True/False)
- Exactly 1 correct answer (is_correct: true)
- Question field should be a statement, not a question
- All fields must be present
- Output must be valid JSON only"""
        
        return prompt
    
    @staticmethod
    def build_prompt_for_fill_in_blank(topic: str, difficulty: str, target_language: str, context: str = "",
                                       course_data: dict = None, lesson_title: str = None, lesson_content: str = None):
        """
        Build prompt for fill-in-the-blank question generation
        """
        difficulty_guidance = {
            "easy": "Basic recall. Fill in common words or simple facts.",
            "medium": "Application. Fill in concepts or terms requiring understanding.",
            "hard": "Synthesis. Fill in complex terms or concepts requiring deeper knowledge."
        }
        
        guidance_text = difficulty_guidance.get(
            difficulty, 
            f"Appropriate for {difficulty} proficiency level. Fill in words or terms suitable for students at this level."
        )
        
        # Build enhanced context with course/lesson information
        context_parts = []
        if course_data:
            if course_data.get('courseTitle'):
                context_parts.append(f"Course: {course_data['courseTitle']}")
            if course_data.get('courseDescription'):
                context_parts.append(f"Course Description: {course_data['courseDescription']}")
            if course_data.get('level'):
                context_parts.append(f"Course Level: {course_data['level']}")
        
        if lesson_title:
            context_parts.append(f"Lesson: {lesson_title}")
        if lesson_content:
            context_parts.append(f"Lesson Content: {lesson_content}")
        
        if context:
            context_parts.append(f"Additional Context: {context}")
        
        context_text = "\n".join(context_parts) if context_parts else ""
        if context_text:
            context_text = f"\n{context_text}"
        
        prompt = f"""You are an expert educator creating a quiz question.
Topic: {topic}
Difficulty: {difficulty} - {guidance_text}
Language: {target_language}{context_text}

Create ONE high-quality fill-in-the-blank quiz question following these requirements:

1. Question Quality:
   - Question contains exactly one blank placeholder: _____
   - Clear, unambiguous wording
   - Appropriate for {difficulty} difficulty level
   - Relevant to "{topic}"
   - Question should be in {target_language}

2. Answer Guidelines:
   - Provide multiple acceptable answers (at least 2-3 variants)
   - Include case variations (e.g., "Paris" and "paris")
   - Include common synonyms or alternative phrasings if applicable
   - All acceptable answers should be marked is_correct: true
   - Answers should be in {target_language}

3. Provide a brief explanation (2-3 sentences) explaining the correct answer. Explanation should be in {target_language}.

Output valid JSON ONLY (no other text):
{{
  "question": "The capital of France is _____.",
  "answers": [
    {{"text": "Paris", "is_correct": true}},
    {{"text": "paris", "is_correct": true}},
    {{"text": "PARIS", "is_correct": true}}
  ],
  "explanation": "Paris is the capital and largest city of France.",
  "difficulty": "{difficulty}",
  "topic": "{topic}"
}}

Requirements:
- Question must contain exactly one _____ placeholder
- Multiple acceptable answers (at least 2, preferably 3-4)
- All acceptable answers marked is_correct: true
- All fields must be present
- Output must be valid JSON only"""
        
        return prompt
    
    @staticmethod
    def build_prompt_for_image_multiple_choice(topic: str, difficulty: str, target_language: str, context: str = "",
                                               course_data: dict = None, lesson_title: str = None, lesson_content: str = None):
        """
        Build prompt for image-based multiple choice question generation
        """
        difficulty_guidance = {
            "easy": "Basic visual recognition. Questions should test simple identification.",
            "medium": "Application and analysis. Questions should require understanding visual concepts.",
            "hard": "Synthesis and evaluation. Questions should require critical visual analysis."
        }
        
        guidance_text = difficulty_guidance.get(
            difficulty, 
            f"Appropriate for {difficulty} proficiency level. Visual questions should be suitable for students at this level."
        )
        
        # Build enhanced context with course/lesson information
        context_parts = []
        if course_data:
            if course_data.get('courseTitle'):
                context_parts.append(f"Course: {course_data['courseTitle']}")
            if course_data.get('courseDescription'):
                context_parts.append(f"Course Description: {course_data['courseDescription']}")
            if course_data.get('level'):
                context_parts.append(f"Course Level: {course_data['level']}")
        
        if lesson_title:
            context_parts.append(f"Lesson: {lesson_title}")
        if lesson_content:
            context_parts.append(f"Lesson Content: {lesson_content}")
        
        if context:
            context_parts.append(f"Additional Context: {context}")
        
        context_text = "\n".join(context_parts) if context_parts else ""
        if context_text:
            context_text = f"\n{context_text}"
        
        prompt = f"""You are an expert educator creating a quiz question.
Topic: {topic}
Difficulty: {difficulty} - {guidance_text}
Language: {target_language}{context_text}

Create ONE high-quality image-based multiple choice quiz question following these requirements:

1. Question Quality:
   - Clear, unambiguous wording
   - Appropriate for {difficulty} difficulty level
   - Relevant to "{topic}"
   - Question should be in {target_language}
   - Question should reference images that will be generated

2. Answer Guidelines:
   - Exactly 4 answer options
   - Each answer should have both text and an image description
   - Correct answer must be definitively correct
   - Incorrect answers (distractors) should be plausible but clearly wrong
   - All answer text should be in {target_language}

3. Image Requirements:
   - Provide clear descriptions for images that should be generated
   - Main question image (optional): Describe what image should accompany the question
   - Answer images: Describe what each answer option image should show
   - Images should be relevant and educational

4. Provide a brief explanation (2-3 sentences) of why the correct answer is right. Explanation should be in {target_language}.

Output valid JSON ONLY (no other text):
{{
  "question": "Which image shows X?",
  "media_request": {{
    "question_image": "Description of image for question (optional)",
    "answer_images": [
      "Description of image for answer 1",
      "Description of image for answer 2",
      "Description of image for answer 3",
      "Description of image for answer 4"
    ]
  }},
  "answers": [
    {{"text": "Option 1", "is_correct": true, "image_description": "Description of image for answer 1"}},
    {{"text": "Option 2", "is_correct": false, "image_description": "Description of image for answer 2"}},
    {{"text": "Option 3", "is_correct": false, "image_description": "Description of image for answer 3"}},
    {{"text": "Option 4", "is_correct": false, "image_description": "Description of image for answer 4"}}
  ],
  "explanation": "Why Option 1 is correct...",
  "difficulty": "{difficulty}",
  "topic": "{topic}"
}}

Requirements:
- Exactly 4 answer options
- Exactly 1 correct answer (is_correct: true)
- Each answer must have image_description field
- media_request field with image descriptions
- All fields must be present
- Output must be valid JSON only"""
        
        return prompt

    @staticmethod
    def build_prompt_for_listening_multiple_choice(topic: str, difficulty: str, target_language: str, context: str = "",
                                                  course_data: dict = None, lesson_title: str = None, lesson_content: str = None):
        """
        Build prompt for listening multiple choice question generation
        """
        difficulty_guidance = {
            "easy": "Simple short conversations or statements. Basic vocabulary and slow pace.",
            "medium": "Medium length conversations. Everyday topics and normal pace.",
            "hard": "Complex monologues or dialogues. Abstract topics and natural fast pace."
        }
        
        guidance_text = difficulty_guidance.get(
            difficulty, 
            f"Appropriate for {difficulty} proficiency level. Listening content should be suitable for students at this level."
        )
        
        # Build enhanced context with course/lesson information
        context_parts = []
        if course_data:
            if course_data.get('courseTitle'):
                context_parts.append(f"Course: {course_data['courseTitle']}")
            if course_data.get('courseDescription'):
                context_parts.append(f"Course Description: {course_data['courseDescription']}")
            if course_data.get('level'):
                context_parts.append(f"Course Level: {course_data['level']}")
        
        if lesson_title:
            context_parts.append(f"Lesson: {lesson_title}")
        if lesson_content:
            context_parts.append(f"Lesson Content: {lesson_content}")
        
        if context:
            context_parts.append(f"Additional Context: {context}")
        
        context_text = "\n".join(context_parts) if context_parts else ""
        if context_text:
            context_text = f"\n{context_text}"
        
        prompt = f"""You are an expert educator creating a listening comprehension quiz question.
Topic: {topic}
Difficulty: {difficulty} - {guidance_text}
Language: {target_language}{context_text}

Create ONE high-quality listening multiple choice quiz question following these requirements:

1. Listening Content (Script):
   - Create a short text script (dialogue or monologue) to be converted to audio
   - Length: 20-50 words (appropriate for {difficulty})
   - Content should be in {target_language}
   - Clear, natural language suitable for audio comprehension

2. Question Quality:
   - Question regarding the listening script content
   - Clear, unambiguous wording
   - Associated with the script content
   - Question should be in {target_language}

3. Answer Guidelines:
   - Exactly 4 answer options
   - Correct answer must be definitively correct based on the script
   - Incorrect answers (distractors) should be plausible but clearly wrong
   - All answers should be in {target_language}

4. Provide a brief explanation. Explanation should be in {target_language}.

Output valid JSON ONLY (no other text):
{{
  "listening_script": "The text to be spoken...",
  "question": "What did the speaker say about...?",
  "answers": [
    {{"text": "Option 1", "is_correct": true}},
    {{"text": "Option 2", "is_correct": false}},
    {{"text": "Option 3", "is_correct": false}},
    {{"text": "Option 4", "is_correct": false}}
  ],
  "explanation": "Why Option 1 is correct...",
  "difficulty": "{difficulty}",
  "topic": "{topic}"
}}

Requirements:
- listening_script field must be present (this is the text for TTS)
- Exactly 4 answer options
- Exactly 1 correct answer (is_correct: true)
- All fields must be present
- Output must be valid JSON only"""
        
        return prompt

