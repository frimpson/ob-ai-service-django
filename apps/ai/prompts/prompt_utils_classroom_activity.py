from apps.ai.prompts.prompt_utils_generic import PromptUtilsGeneric
from apps.ai.utils.debug_utils import DebugUtils
from apps.ai.utils.json_sample_utils import JsonSampleUtils


class PromptUtilsClassroomActivity:
    @staticmethod
    def build_prompt_for_classroom_flashcards(
        prompt: str,
        number_of_cards: int,
        course_language_name: str,
        instructional_language_name: str,
        level: int,
        include_images: str = "generate",
    ):
        """
        Build a prompt for generating classroom flashcards based on user's custom instructions

        Args:
            prompt: The user's custom prompt/instructions for flashcard generation
            number_of_cards: Number of flashcards to generate
            course_language_name: The course language being taught
            instructional_language_name: The instructional language for explanations
            level: Student level (e.g., '1', '2', 'beginner', 'intermediate')
            include_images: Whether to include images ("no", "later", etc.)

        Returns:
            str: The formatted prompt for AI generation
        """
        # Try to convert level to CEFR if it's numeric
        try:
            level_int = int(level)
            cefr_map = PromptUtilsGeneric.get_cefr_map()
            cefr_level = cefr_map.get(str(level_int), "A1")
            level_description = f"CEFR level {cefr_level}"
        except ValueError:
            # If not numeric, use the level as is
            cefr_level = level
            level_description = f"level {level}"

        prompt_text = f"""
        ### Context
        You are an expert language educator creating flashcards for language learners.
        The course is teaching **{course_language_name}** with instructions in **{instructional_language_name}**.
        The learners are at **{level_description}**.
        {PromptUtilsGeneric.generate_simplicity_statement(level)}
        - **Course Language**: {course_language_name} (the language being taught)
        - **Instructional Language**: {instructional_language_name} (the language for explanations)
        - **Student Level**: {level_description}

        ### User Request
        The user wants to generate flashcards with the following instructions:
        **"{prompt}"**

        ### Generation Parameters
        Based on the user's request above, generate flashcards with these specifications:
        - **Number of Flashcards**: {number_of_cards}

        ### Task
        Generate **{number_of_cards}** educational flashcards following the user's instructions above.
        Interpret the user's request and create flashcards that fulfill their requirements while adhering to the structured parameters provided.

        ### Flashcard Structure
        Each flashcard must have two sides:
        1. **Term (data[1])**: The question, term, or prompt in {course_language_name}
        2. **Definition (data[0])**: The answer, definition, or explanation in {instructional_language_name}

        ### Requirements

        #### Content Requirements:
        - All flashcard content must be appropriate for {level_description}
        - Generate content that fulfills the user's request: "{prompt}"
        - The term should be clear and concise
        - The definition should be accurate and helpful for learning
        - Avoid duplication - each flashcard must be unique
        - Content should be culturally appropriate and educational
        - Use **{course_language_name}** for the term and **{instructional_language_name}** for the definition
        """

        # Add image generation instruction
        if include_images.lower() == "later":
            prompt_text += """
        
        #### Image Generation:
        - **DO NOT generate any images for the flashcards**
        - Leave the mediaData field as an empty object {{}}
        - Images will be added later in a separate process
        """
        elif include_images.lower() == "no":
            prompt_text += """
        
        #### Image Generation:
        - **NO images are required for these flashcards**
        - Leave the mediaData field as an empty object {{}}
        """

        # Add JSON output format
        flashcard_item = JsonSampleUtils.flashcard_item_sample()
        flashcard_set = JsonSampleUtils.flashcard_set_sample()

        prompt_text += f"""

        ### Output Format
        
        #### Individual Flashcard Format:
        `{flashcard_item}`
        
        - **index**: Sequential number starting from 0
        - **data**: Array with two elements:
          - data[0]: The definition (back side) in {instructional_language_name}
          - data[1]: The term (front side) in {course_language_name}
        - **jsonData.mediaData**: Leave as empty object {{}}

        #### Complete Output Format:
        `{flashcard_set}`
        
        - **instruction**: A brief instruction explaining how to use these flashcards
        - **index**: Should be 0
        - **data**: Array containing all {number_of_cards} flashcard items

        ### Expected JSON Output Example:
        ```json
        {{
          "instruction": "Study these flashcards. Read the term and try to recall the definition.",
          "index": 0,
          "data": [
            {{
              "index": 0,
              "data": ["definition example 1 in {instructional_language_name}", "term example 1 in {course_language_name}"],
              "jsonData": {{"mediaData": {{}}}}
            }},
            {{
              "index": 1,
              "data": ["definition example 2 in {instructional_language_name}", "term example 2 in {course_language_name}"],
              "jsonData": {{"mediaData": {{}}}}
            }}
            // ... {number_of_cards - 2} more flashcards ...
          ]
        }}
        ```

        ### Validation Checklist:
        - Exactly {number_of_cards} flashcards in the data array
        - Each flashcard has a unique index (0 to {number_of_cards - 1})
        - Each flashcard has exactly 2 elements in the data array
        - No duplicate flashcards - all content is unique
        - All content is appropriate for {level_description}
        - Content fulfills the user's request: "{prompt}"
        - JSON structure matches the required format exactly
        - No additional fields or comments outside the JSON structure

        ### Important:
        - Output **only** valid JSON following the specified format
        - Do not include any explanations or text outside the JSON
        - Ensure all JSON is properly formatted and can be parsed
        """

        DebugUtils.log_on_demand("build_prompt_for_classroom_flashcards", prompt_text, toggle=False)

        return prompt_text

    @staticmethod
    def build_prompt_for_classroom_lesson_input(
        prompt: str,
        number_of_cards: int,
        course_language_name: str,
        instructional_language_name: str,
        level: int,
        include_images: str = "generate",
    ):
        """
        Build a prompt for generating lesson input (words and phrases) based on user's custom instructions

        Args:
            prompt: The user's custom prompt/instructions for word/phrase generation
            number_of_cards: Number of items to generate
            course_language_name: The course language being taught
            instructional_language_name: The instructional language for explanations
            level: Student level (e.g., '1', '2', 'beginner', 'intermediate')
            include_images: Whether to include images ("no", "later", etc.)

        Returns:
            str: The formatted prompt for AI generation
        """
        # Try to convert level to CEFR if it's numeric
        try:
            level_int = int(level)
            cefr_map = PromptUtilsGeneric.get_cefr_map()
            cefr_level = cefr_map.get(str(level_int), "A1")
            level_description = f"CEFR level {cefr_level}"
        except ValueError:
            # If not numeric, use the level as is
            cefr_level = level
            level_description = f"level {level}"

        prompt_text = f"""
        ### Context
        You are an expert language educator creating lesson input materials (vocabulary words and phrases) for language learners.
        The course is teaching **{course_language_name}** with instructions in **{instructional_language_name}**.
        The learners are at **{level_description}**.
        {PromptUtilsGeneric.generate_simplicity_statement(level)}
        - **Course Language**: {course_language_name} (the language being taught)
        - **Instructional Language**: {instructional_language_name} (the language for explanations)
        - **Student Level**: {level_description}

        ### User Request
        The user wants to generate lesson input materials with the following instructions:
        **"{prompt}"**

        ### Generation Parameters
        Based on the user's request above, generate lesson input with these specifications:
        - **Number of Items**: {number_of_cards}

        ### Task
        Generate **{number_of_cards}** essential terms (words or phrases) with their definitions following the user's instructions above.
        Interpret the user's request and create vocabulary items that fulfill their requirements while adhering to the structured parameters provided.

        ### CRITICAL STRUCTURE REQUIREMENTS
        **READ THIS CAREFULLY - THIS IS THE REQUIRED FORMAT:**
        
        Each item MUST follow this exact structure:
        ```json
        {{
          "index": 0,
          "data": [],  // ← MUST BE EMPTY ARRAY
          "jsonData": {{
            "value": "term here",      // ← The term (word/phrase) goes HERE
            "explanation": "definition here",    // ← The definition goes HERE
            "mediaData": {{}},
            "phonetic": ""  // ← Optional phonetic transcription
          }}
        }}
        ```
        
        **DO NOT PUT CONTENT IN THE data ARRAY. IT MUST BE EMPTY []**
        **ALL CONTENT GOES IN jsonData.value (term) AND jsonData.explanation (definition)**

        ### Item Structure
        Each item will store its content in the jsonData object:
        1. **jsonData.value**: The term (word or phrase) in {course_language_name}
        2. **jsonData.explanation**: The definition (translation or explanation) in {instructional_language_name}
        3. **data**: Must be an empty array []

        ### Requirements

        #### Content Requirements:
        - All content must be appropriate for {level_description}
        - Generate content that fulfills the user's request: "{prompt}"
        - Terms should be practical and frequently used
        - Definitions should be clear, concise translations or explanations
        - Prioritize everyday vocabulary that students can use immediately
        - Avoid duplication - each term must be unique
        - Include a mix of words and useful phrases where appropriate
        - Use **{course_language_name}** for terms and **{instructional_language_name}** for definitions
        """

        # Add image generation instruction
        if include_images.lower() == "later":
            prompt_text += """
        
        #### Image Generation:
        - **DO NOT generate any images for the items**
        - Leave the mediaData field as an empty object {{}}
        - Images will be added later in a separate process
        """
        elif include_images.lower() == "no":
            prompt_text += """
        
        #### Image Generation:
        - **NO images are required for these items**
        - Leave the mediaData field as an empty object {{}}
        """

        # Add JSON output format
        vocab_item = JsonSampleUtils.lesson_input_format_sample()
        vocab_set = JsonSampleUtils.lesson_input_set_format_sample()

        prompt_text += f"""

        ### Output Format
        
        #### Individual Item Format:
        `{vocab_item}`
        
        - **index**: Sequential number starting from 0
        - **data**: Must be an empty array []
        - **jsonData.value**: The term (word or phrase) in {course_language_name}
        - **jsonData.explanation**: The definition in {instructional_language_name}
        - **jsonData.mediaData**: Leave as empty object {{}}
        - **jsonData.phonetic**: Leave as empty string "" (optional phonetic transcription)

        #### Complete Output Format:
        `{vocab_set}`
        
        - **instruction**: A brief instruction explaining how to learn these terms
        - **index**: Should be 0
        - **data**: Array containing all {number_of_cards} items

        ### Expected JSON Output Example:
        ```json
        {{
          "instruction": "Learn these essential terms and their definitions for {course_language_name}.",
          "index": 0,
          "data": [
            {{
              "index": 0,
              "data": [],
              "jsonData": {{
                "value": "term example 1 in {course_language_name}",
                "explanation": "definition example 1 in {instructional_language_name}",
                "mediaData": {{}},
                "phonetic": ""
              }}
            }},
            {{
              "index": 1,
              "data": [],
              "jsonData": {{
                "value": "term example 2 in {course_language_name}",
                "explanation": "definition example 2 in {instructional_language_name}",
                "mediaData": {{}},
                "phonetic": ""
              }}
            }}
            // ... {number_of_cards - 2} more items ...
          ]
        }}
        ```

        ### Validation Checklist:
        - Exactly {number_of_cards} items in the data array
        - Each item has a unique index (0 to {number_of_cards - 1})
        - **Each item has an empty data array [] - NOT with content**
        - Each item has jsonData.value containing the term
        - Each item has jsonData.explanation containing the definition
        - Each item has jsonData.mediaData as an empty object {{}}
        - Each item has jsonData.phonetic as an empty string ""
        - No duplicate terms - all content is unique
        - All content is appropriate for {level_description}
        - Content fulfills the user's request: "{prompt}"
        - JSON structure matches the required format exactly
        - No additional fields or comments outside the JSON structure

        ### Important:
        - Output **only** valid JSON following the specified format
        - Do not include any explanations or text outside the JSON
        - Ensure all JSON is properly formatted and can be parsed
        - Focus on practical, commonly-used vocabulary
        - **CRITICAL**: The data array inside each item MUST be empty []
        - **CRITICAL**: The term (value) and definition (explanation) MUST be inside jsonData object
        """

        DebugUtils.log_on_demand(
            "build_prompt_for_classroom_lesson_input", prompt_text, toggle=False
        )

        return prompt_text

    @staticmethod
    def build_prompt_for_classroom_multiple_choice(
        prompt: str,
        number_of_questions: int,
        course_language_name: str,
        instructional_language_name: str,
        level: int,
    ):
        """
        Build a prompt for generating multiple choice questions for classroom activities based on user's custom instructions

        Args:
            prompt: The user's custom prompt/instructions for multiple choice question generation
            number_of_questions: Number of multiple choice questions to generate
            course_language_name: The course language being taught (target language)
            instructional_language_name: The instructional language for questions
            level: Student level (e.g., '1', '2', 'beginner', 'intermediate')

        Returns:
            str: The formatted prompt for AI generation
        """
        # Try to convert level to CEFR if it's numeric
        # level_description = f"level {level}"
        try:
            level_int = int(level)
            cefr_map = PromptUtilsGeneric.get_cefr_map()
            cefr_level = cefr_map.get(str(level_int), "A1")
            level_description = f"CEFR level {cefr_level}"
        except ValueError:
            # If not numeric, use the level as is
            cefr_level = level
            level_description = f"level {level}"
        # Get the JSON format sample
        format_sample = JsonSampleUtils.multiple_choice_sample()

        prompt_text = f"""
        ### Context
        You are an expert language educator creating a vocabulary multiple choice quiz for language learners.
        The course is teaching **{course_language_name}** with instructions in **{instructional_language_name}**.
        The learners are at **{level_description}**.
        {PromptUtilsGeneric.generate_simplicity_statement(level)}

        - **Course Language (Target Language)**: {course_language_name} (the language being taught)
        - **Instructional Language**: {instructional_language_name} (the language for questions)
        - **Student Level**: {level_description}

        ### User Request
        The user wants to generate a multiple choice quiz with the following instructions:
        **"{prompt}"**

        ### Generation Parameters
        Based on the user's request above, generate a quiz with these specifications:
        - **Number of Questions**: {number_of_questions}

        ### Task
        Generate a vocabulary multiple choice quiz with **{number_of_questions}** questions following the user's instructions above.
        Interpret the user's request and create quiz questions that fulfill their requirements while adhering to the structured parameters provided.

        ### Quiz Structure
        This is a vocabulary quiz where:
        - The **question** field gives the meaning of a word or short phrase in **{instructional_language_name}**
        - The **answers** field provides four possible words or short phrases in **{course_language_name}**
        - The first option in the answers array is always the correct answer
        - Each question tests vocabulary knowledge related to the user's request

        ### Requirements

        #### Content Requirements:
        - All quiz content must be appropriate for {level_description}
        - Generate content that fulfills the user's request: "{prompt}"
        - Questions should test vocabulary understanding
        - Each question should have exactly 4 answer options
        - The first answer (index 0) is always the correct answer
        - Other answer options should be plausible but incorrect
        - Avoid duplication - each question must be unique
        - Each answer string should be fewer than 140 characters
        - Questions must be in **{instructional_language_name}**
        - Answers must be in **{course_language_name}**

        ### Output Format
        
        #### Individual Question Format:
        Each question must follow this structure:
        ```json
        {{
          "index": 0,
          "jsonData": {{
            "question": "What does [meaning] mean?",
            "answers": ["correct answer", "wrong answer 1", "wrong answer 2", "wrong answer 3"],
            "correctAnswer": "correct answer"
          }},
          "correctIndex": 0
        }}
        ```
        
        - **index**: Sequential number starting from 0
        - **jsonData.question**: The question in {instructional_language_name}
        - **jsonData.answers**: Array of 4 options in {course_language_name}, first is correct
        - **jsonData.correctAnswer**: Must match the first option in answers array
        - **correctIndex**: Always 0 (since first answer is correct)

        #### Complete Output Format:
        `{format_sample}`
        
        - **instruction**: A brief instruction explaining the quiz
        - **index**: Should be 0
        - **data**: Array containing all {number_of_questions} question items

        ### Expected JSON Output Example:
        ```json
        {{
          "instruction": "Choose the correct {course_language_name} word or phrase that matches the meaning given in {instructional_language_name}.",
          "index": 0,
          "data": [
            {{
              "index": 0,
              "jsonData": {{
                "question": "What is the {course_language_name} word for [meaning in {instructional_language_name}]?",
                "answers": ["correct answer", "wrong answer 1", "wrong answer 2", "wrong answer 3"],
                "correctAnswer": "correct answer"
              }},
              "correctIndex": 0
            }},
            {{
              "index": 1,
              "jsonData": {{
                "question": "How do you say [meaning in {instructional_language_name}] in {course_language_name}?",
                "answers": ["correct answer", "wrong answer 1", "wrong answer 2", "wrong answer 3"],
                "correctAnswer": "correct answer"
              }},
              "correctIndex": 0
            }}
            // ... {number_of_questions - 2} more questions ...
          ]
        }}
        ```

        ### Validation Checklist:
        - Exactly {number_of_questions} questions in the data array
        - Each question has a unique index (0 to {number_of_questions - 1})
        - Each question has exactly 4 options in the answers array
        - The first answer (answers[0]) is always correct
        - The correctAnswer field matches answers[0]
        - correctIndex is always 0
        - Questions are in {instructional_language_name}
        - Answers are in {course_language_name}
        - All answers are fewer than 140 characters
        - All content is appropriate for {level_description}
        - Content fulfills the user's request: "{prompt}"
        - JSON structure matches the required format exactly
        - No additional fields or comments outside the JSON structure

        ### Important:
        - Output **only** valid JSON following the specified format
        - Do not include any explanations or text outside the JSON
        - Ensure all JSON is properly formatted and can be parsed
        - The first answer in the answers array must always be the correct one
        - The correctAnswer field must exactly match the first element in the answers array
        """

        DebugUtils.log_on_demand(
            "build_prompt_for_classroom_multiple_choice", prompt_text, toggle=False
        )

        return prompt_text

    @staticmethod
    def build_prompt_for_classroom_true_false(
        prompt: str,
        number_of_questions: int,
        course_language_name: str,
        instructional_language_name: str,
        level: int,
    ):
        """
        Build a prompt for generating true/false questions for classroom activities based on user's custom instructions

        Args:
            prompt: The user's custom prompt/instructions for true/false question generation
            number_of_questions: Number of true/false questions to generate
            course_language_name: The course language being taught (target language)
            instructional_language_name: The instructional language for explanations
            level: Student level (e.g., 1, 2, 3, etc.)

        Returns:
            str: The formatted prompt for AI generation
        """
        # Try to convert level to CEFR if it's numeric
        try:
            level_int = int(level)
            cefr_map = PromptUtilsGeneric.get_cefr_map()
            cefr_level = cefr_map.get(str(level_int), "A1")
            level_description = f"CEFR level {cefr_level}"
        except ValueError:
            # If not numeric, use the level as is
            cefr_level = level
            level_description = f"level {level}"

        # Get the JSON format sample
        format_sample = JsonSampleUtils.true_false_sample()

        prompt_text = f"""
        ### Context
        You are an expert language educator creating a vocabulary true/false quiz for language learners.
        The course is teaching **{course_language_name}** with instructions in **{instructional_language_name}**.
        The learners are at **{level_description}**.
        {PromptUtilsGeneric.generate_simplicity_statement(level)}

        - **Course Language (Target Language)**: {course_language_name} (the language being taught)
        - **Instructional Language**: {instructional_language_name} (the language for explanations)
        - **Student Level**: {level_description}

        ### User Request
        The user wants to generate a true/false quiz with the following instructions:
        **"{prompt}"**

        ### Generation Parameters
        Based on the user's request above, generate a quiz with these specifications:
        - **Number of Questions**: {number_of_questions}

        ### Task
        Generate a vocabulary true/false quiz with **{number_of_questions}** questions following the user's instructions above.
        Interpret the user's request and create quiz questions that fulfill their requirements while adhering to the structured parameters provided.

        ### Quiz Structure
        This is a vocabulary true/false quiz where:
        - Each question presents a word in **{course_language_name}** and states its meaning in **{instructional_language_name}**
        - The stated meaning may be correct (true) or incorrect (false)
        - Students must determine if the word-meaning pairing is correct

        ### Requirements

        #### Content Requirements:
        - All quiz content must be appropriate for {level_description}
        - Generate content that fulfills the user's request: "{prompt}"
        - Questions should test vocabulary understanding
        - Each question should be a clear statement about a word's meaning
        - Create a balanced mix of true and false statements
        - The **data** field contains the statement (should be no more than 120 characters)
        - The **correctIndex** indicates the answer: 0 = false, 1 = true
        - The **jsonData.correct** field is a boolean indicating the correct answer
        - The **jsonData.explanation** explains why the answer is true or false, in {instructional_language_name}

        ### Output Format

        #### Individual Question Format:
        Each question must follow this structure:
        ```json
        {{
          "index": 0,
          "data": ["word in {course_language_name} means 'meaning' in {instructional_language_name}"],
          "jsonData": {{
            "explanation": "Explanation of why this is true or false",
            "correct": true
          }},
          "correctIndex": 1
        }}
        ```

        - **index**: Sequential number starting from 0
        - **data**: Array with one string - the statement to evaluate (max 120 characters)
        - **jsonData.explanation**: Explanation in {instructional_language_name}
        - **jsonData.correct**: Boolean indicating if the statement is true or false
        - **correctIndex**: 0 if false, 1 if true

        #### Complete Output Format:
        `{format_sample}`

        - **instruction**: A brief instruction explaining the quiz
        - **index**: Should be 0
        - **data**: Array containing all {number_of_questions} question items

        ### Expected JSON Output Example:
        ```json
        {{
          "instruction": "Determine if each word-meaning pairing is true or false.",
          "index": 0,
          "data": [
            {{
              "index": 0,
              "data": ["Word1 means 'correct meaning' in {instructional_language_name}"],
              "jsonData": {{
                "explanation": "This is correct. Word1 indeed means 'correct meaning'.",
                "correct": true
              }},
              "correctIndex": 1
            }},
            {{
              "index": 1,
              "data": ["Word2 means 'wrong meaning' in {instructional_language_name}"],
              "jsonData": {{
                "explanation": "This is incorrect. Word2 actually means 'actual meaning'.",
                "correct": false
              }},
              "correctIndex": 0
            }}
            // ... {number_of_questions - 2} more questions ...
          ]
        }}
        ```

        ### Validation Checklist:
        - Exactly {number_of_questions} questions in the data array
        - Each question has a unique index (0 to {number_of_questions - 1})
        - Each question's data array contains exactly one statement string
        - Each statement is no more than 120 characters
        - correctIndex is 0 for false statements, 1 for true statements
        - jsonData.correct matches correctIndex (false if 0, true if 1)
        - Create a balanced mix of true and false statements
        - All explanations are in {instructional_language_name}
        - All content is appropriate for {level_description}
        - Content fulfills the user's request: "{prompt}"
        - JSON structure matches the required format exactly
        - No additional fields or comments outside the JSON structure

        ### Important:
        - Output **only** valid JSON following the specified format
        - Do not include any explanations or text outside the JSON
        - Ensure all JSON is properly formatted and can be parsed
        - correctIndex and jsonData.correct must be consistent
        """

        DebugUtils.log_on_demand("build_prompt_for_classroom_true_false", prompt_text, toggle=False)

        return prompt_text

    @staticmethod
    def build_prompt_for_classroom_reading_true_false(
        prompt: str,
        number_of_items: int,
        number_of_questions: int,
        course_language_name: str,
        instructional_language_name: str,
        level: int,
        include_images: str = "later",
    ):
        """
        Build a prompt for generating reading comprehension true/false questions for classroom activities.
        Unlike the vocabulary true/false quiz, this quiz includes reading passages that students must
        read and understand before answering true/false questions about the content.

        Args:
            prompt: The user's custom prompt/instructions for question generation
            number_of_items: Number of reading passages/paragraphs to generate (items in data array)
            number_of_questions: Number of true/false questions per paragraph
            course_language_name: The course language being taught (target language)
            instructional_language_name: The instructional language for explanations
            level: Student level (e.g., 1, 2, 3, etc.)
            include_images: Whether to include images ("later", "generate", "no")

        Returns:
            str: The formatted prompt for AI generation
        """
        # Try to convert level to CEFR if it's numeric
        try:
            level_int = int(level)
            cefr_map = PromptUtilsGeneric.get_cefr_map()
            cefr_level = cefr_map.get(str(level_int), "A1")
            level_description = f"CEFR level {cefr_level}"
        except ValueError:
            # If not numeric, use the level as is
            cefr_level = level
            level_description = f"level {level}"

        # Calculate total questions
        total_questions = number_of_items * number_of_questions

        prompt_text = f"""
        ### Context
        You are an expert language educator creating a reading comprehension true/false quiz for language learners.
        The course is teaching **{course_language_name}** with instructions in **{instructional_language_name}**.
        The learners are at **{level_description}**.
        {PromptUtilsGeneric.generate_simplicity_statement(level)}

        - **Course Language (Target Language)**: {course_language_name} (the language being taught)
        - **Instructional Language**: {instructional_language_name} (the language for explanations)
        - **Student Level**: {level_description}

        ### User Request
        The user wants to generate a reading comprehension true/false quiz with the following instructions:
        **"{prompt}"**

        ### Generation Parameters
        Based on the user's request above, generate a quiz with these specifications:
        - **Number of Items (Paragraphs)**: {number_of_items}
        - **Number of Questions per Item**: {number_of_questions}
        - **Total Questions**: {total_questions}

        ### Task
        Generate a reading comprehension true/false quiz with **{number_of_items}** reading passages, each with **{number_of_questions}** true/false questions.
        For each paragraph, create an engaging reading passage based on the user's request, then create true/false questions about that passage content.

        ### Quiz Structure
        This is a reading comprehension true/false quiz where:
        - Generate **{number_of_items}** reading passages (paragraphs) in **{course_language_name}** related to the user's topic
        - Each paragraph has its own set of **{number_of_questions}** true/false questions
        - Each statement may be true or false based on the corresponding paragraph
        - Students must read each passage and determine if each statement is correct

        ### Requirements

        #### Reading Passage (Paragraph) Requirements:
        - Each paragraph should be in **{course_language_name}**
        - Length should be appropriate for {level_description} (100-300 words per paragraph)
        - Content should be engaging and relevant to the user's request: "{prompt}"
        - Use vocabulary and grammar appropriate for the level
        - Each paragraph should cover a different aspect or subtopic of the main topic
        - Make paragraphs varied and interesting while staying on theme

        #### Question Requirements:
        - All quiz content must be appropriate for {level_description}
        - Questions should test comprehension of their corresponding paragraph
        - Each question should be a clear statement about the paragraph content
        - Create a balanced mix of true and false statements for each paragraph
        - Each question must have a unique UUID as the **id** field
        - The **question** field contains the statement text (should be no more than 120 characters)
        - The **answer** field is a boolean indicating if the statement is true or false
        """

        # Add image generation instruction
        if include_images.lower() == "later":
            prompt_text += """
        
        #### Image Generation:
        - **DO NOT generate any images for the paragraphs**
        - Leave the mediaData field as an empty object {{}}
        - Images will be added later in a separate process
        """
        elif include_images.lower() == "no":
            prompt_text += """
        
        #### Image Generation:
        - **NO images are required for these paragraphs**
        - Leave the mediaData field as an empty object {{}}
        """

        prompt_text += f"""

        ### Output Format

        #### Individual Question Format:
        Each question in the questions array must follow this structure:
        ```json
        {{
          "id": "unique-uuid-here",
          "answer": true,
          "question": "Statement about the reading passage content"
        }}
        ```

        - **id**: A unique UUID string for this question (e.g., "aa7cd5ed-8e67-4a42-a1ad-7abc5b34b9fb")
        - **answer**: Boolean - true if the statement is correct, false if incorrect
        - **question**: The statement to evaluate (max 120 characters)

        #### Individual Paragraph Item Format:
        Each paragraph item in the data array must follow this structure:
        ```json
        {{
          "index": 0,
          "data": [],
          "jsonData": {{
            "mediaData": {{}},
            "paragraph": "The reading passage text in {course_language_name}",
            "questions": [
              {{
                "id": "uuid-1",
                "answer": true,
                "question": "Statement 1"
              }},
              {{
                "id": "uuid-2",
                "answer": false,
                "question": "Statement 2"
              }}
            ]
          }}
        }}
        ```

        - **index**: Sequential number starting from 0
        - **data**: Must be an empty array []
        - **jsonData**: Object containing the paragraph and its questions
          - **mediaData**: Empty object {{}}
          - **paragraph**: The reading passage in {course_language_name}
          - **questions**: Array containing {number_of_questions} question items for this paragraph

        #### Complete Output Format:
        ```json
        {{
          "instruction": "Brief instruction explaining the quiz in {instructional_language_name}",
          "index": 0,
          "data": [
            {{
              "index": 0,
              "data": [],
              "jsonData": {{
                "mediaData": {{}},
                "paragraph": "First reading passage...",
                "questions": [/* {number_of_questions} questions */]
              }}
            }},
            {{
              "index": 1,
              "data": [],
              "jsonData": {{
                "mediaData": {{}},
                "paragraph": "Second reading passage...",
                "questions": [/* {number_of_questions} questions */]
              }}
            }}
            // ... total of {number_of_items} paragraph items
          ]
        }}
        ```

        - **instruction**: A brief instruction explaining the quiz in {instructional_language_name}
        - **index**: Should be 0
        - **data**: Array containing all {number_of_items} paragraph items

        ### Expected JSON Output Example:
        ```json
        {{
          "instruction": "Read each passage below, then determine if each statement is true or false based on the passage content.",
          "index": 0,
          "data": [
            {{
              "index": 0,
              "data": [],
              "jsonData": {{
                "mediaData": {{}},
                "paragraph": "A reading passage in {course_language_name} about the first subtopic. The passage should be engaging, level-appropriate, and contain clear information that can be tested in the true/false questions.",
                "questions": [
                  {{
                    "id": "aa7cd5ed-8e67-4a42-a1ad-7abc5b34b9fb",
                    "answer": true,
                    "question": "Statement that is true based on passage 1"
                  }},
                  {{
                    "id": "d0d0ca69-73a4-4c22-9a07-d742ce3cf083",
                    "answer": false,
                    "question": "Statement that is false based on passage 1"
                  }}
                ]
              }}
            }},
            {{
              "index": 1,
              "data": [],
              "jsonData": {{
                "mediaData": {{}},
                "paragraph": "A second reading passage in {course_language_name} about another subtopic. This passage covers different content from the first passage.",
                "questions": [
                  {{
                    "id": "b1c2d3e4-5f67-8a9b-c0d1-e2f3a4b5c6d7",
                    "answer": false,
                    "question": "Statement that is false based on passage 2"
                  }},
                  {{
                    "id": "c2d3e4f5-6a78-9b0c-d1e2-f3a4b5c6d7e8",
                    "answer": true,
                    "question": "Statement that is true based on passage 2"
                  }}
                ]
              }}
            }}
          ]
        }}
        ```

        ### Validation Checklist:
        - Exactly {number_of_items} paragraph items in the data array
        - Each paragraph item has a unique index (0 to {number_of_items - 1})
        - Each paragraph item's data array is empty []
        - Each jsonData.paragraph field contains a reading passage in {course_language_name}
        - Each paragraph length is appropriate for {level_description} (100-300 words)
        - Exactly {number_of_questions} questions in each jsonData.questions array
        - Each question has a unique UUID in the id field (unique across all paragraphs)
        - Each question's question field is no more than 120 characters
        - All statements relate directly to their corresponding paragraph content
        - answer is true for correct statements, false for incorrect statements
        - Create a balanced mix of true and false answers in each paragraph
        - Each jsonData.mediaData is an empty object {{}}
        - All content is appropriate for {level_description}
        - Content fulfills the user's request: "{prompt}"
        - Each paragraph covers a different aspect/subtopic of the main theme
        - JSON structure matches the required format exactly
        - No additional fields or comments outside the JSON structure

        ### Important:
        - Output **only** valid JSON following the specified format
        - Do not include any explanations or text outside the JSON
        - Ensure all JSON is properly formatted and can be parsed
        - Each paragraph item's data array MUST be empty []
        - All questions must be answerable from their corresponding paragraph content
        - Each question must have a valid UUID format for the id field
        - Each paragraph should be on a related but distinct subtopic
        """

        DebugUtils.log_on_demand(
            "build_prompt_for_classroom_reading_true_false", prompt_text, toggle=False
        )

        return prompt_text

    @staticmethod
    def build_prompt_for_classroom_listening_image_mc(
        prompt: str,
        number_of_questions: int,
        number_of_answers: int,
        course_language_name: str,
        instructional_language_name: str,
        level: int,
    ):
        """
        Build a prompt for generating listening image multiple choice questions for classroom activities based on user's custom instructions.
        Students listen to audio and select the matching image from options.
        This generates TEXT CONTENT only - audio and images will be generated separately.

        Args:
            prompt: The user's custom prompt/instructions for question generation
            number_of_questions: Number of questions to generate
            number_of_answers: Number of answer options per question
            course_language_name: The course language being taught (target language)
            instructional_language_name: The instructional language for instructions
            level: Student level (e.g., 1, 2, 3, etc.)

        Returns:
            str: The formatted prompt for AI generation
        """
        # Try to convert level to CEFR if it's numeric

        try:
            level_int = int(level)
            cefr_map = PromptUtilsGeneric.get_cefr_map()
            cefr_level = cefr_map.get(str(level_int), "A1")
            level_description = f"CEFR level {cefr_level}"
        except ValueError:
            cefr_level = level
            level_description = f"level {level}"

        # Generate dynamic answer placeholders based on number_of_answers
        def generate_answer_placeholders(num_answers: int, is_example: bool = False) -> str:
            """Generate answer array placeholders for the prompt examples."""
            answers = []
            if is_example:
                answers.append('{\n                "id": "answer-0",\n                "text": "Description of the correct image showing the word meaning"\n              }')
                for i in range(1, num_answers):
                    answers.append(f'{{\n                "id": "answer-{i}",\n                "text": "Description of distractor image {i}"\n              }}')
            else:
                answers.append('{\n                "id": "answer-0",\n                "text": "Description of correct matching image"\n              }')
                for i in range(1, num_answers):
                    answers.append(f'{{\n                "id": "answer-{i}",\n                "text": "Description of distractor image {i}"\n              }}')
            return ",\n              ".join(answers)

        answer_placeholders = generate_answer_placeholders(number_of_answers)
        answer_placeholders_example = generate_answer_placeholders(number_of_answers, is_example=True)

        prompt_text = f"""
        ### Context
        You are an expert language educator creating text content for a listening comprehension exercise.
        In this exercise, students will hear audio and select the matching image from options.
        **Your task is to generate the TEXT CONTENT only** - audio and images will be generated separately from your output.
        
        The course is teaching **{course_language_name}** with instructions in **{instructional_language_name}**.
        The learners are at **{level_description}**.
        {PromptUtilsGeneric.generate_simplicity_statement(level)}

        - **Course Language (Target Language)**: {course_language_name}
        - **Instructional Language**: {instructional_language_name}
        - **Student Level**: {level_description}

        ### User Request
        The user wants to generate a listening-image matching exercise with the following instructions:
        **"{prompt}"**

        ### Generation Parameters
        Based on the user's request above, generate questions with these specifications:
        - **Number of Questions**: {number_of_questions}
        - **Number of Answer Options**: {number_of_answers}

        ### Task
        Generate text content for a listening-image matching exercise with **{number_of_questions}** questions following the user's instructions above.
        Interpret the user's request and create content that fulfills their requirements while adhering to the structured parameters provided.

        ### What You Are Generating
        You are generating TEXT CONTENT that will be used as follows:
        - **jsonData.question**: Text in {course_language_name} that will be converted to audio later
        - **jsonData.answers**: Text descriptions that will be used to generate images later

        ### Requirements

        #### Content Requirements:
        - All content must be appropriate for {level_description}
        - Generate content that fulfills the user's request: "{prompt}"
        - Each question should have a clear, unambiguous word or phrase
        - The question text should be a single word or short phrase in {course_language_name}
        - Each answer description should represent a clearly distinguishable visual concept
        - The first answer is always the correct one
        - Distractor descriptions should be plausible but clearly different from the correct answer
        - All content should be visually representable (concrete nouns, actions, objects)

        #### Question Text (for audio):
        - The **jsonData.question** field contains text in {course_language_name}
        - Keep it simple and clear for the student level
        - This text will be converted to audio separately

        #### Answer Descriptions (for images):
        - The **jsonData.answers** array must contain exactly **{number_of_answers}** answer objects
        - Each answer object must have two fields:
          - **id**: A unique identifier in the format "answer-{{index}}" (e.g., "answer-0", "answer-1", etc.)
          - **text**: A clear and concise description of what the image should show
        - Descriptions should be detailed enough to generate distinct images
        - The first answer object (index 0, id "answer-0") is always the correct matching image
        - Example answer objects:
          - {{"id": "answer-0", "text": "A red apple on a wooden table"}}
          - {{"id": "answer-1", "text": "A yellow banana"}}

        ### Output Format

        #### Individual Question Format:
        Each question must follow this structure:
        ```json
        {{
          "index": 0,
          "jsonData": {{
            "question": "Word or phrase in {course_language_name}",
            "answers": [
              {answer_placeholders}
            ],
            "correctAnswer": "Description of correct matching image",
            "mediaData": {{}}
          }},
          "correctIndex": 0
        }}
        ```

        - **index**: Sequential number starting from 0
        - **jsonData.question**: Text in {course_language_name} (will be used for audio generation)
        - **jsonData.answers**: Array of exactly **{number_of_answers}** answer objects with "id" and "text" fields, first is correct
        - **jsonData.correctAnswer**: Must match the text field of the first answer object (answers[0].text)
        - **jsonData.mediaData**: Empty object (media will be generated separately)
        - **correctIndex**: Always 0 (first answer is correct)

        #### Complete Output Format:
        ```json
        {{
          "instruction": "Listen and select the matching image.",
          "index": 0,
          "data": [
            // Array of {number_of_questions} question items
          ]
        }}
        ```

        ### Expected JSON Output Example:
        ```json
        {{
          "instruction": "Listen to the word or phrase and select the image that matches what you hear.",
          "index": 0,
          "data": [
            {{
              "index": 0,
              "jsonData": {{
                "question": "Example word in {course_language_name}",
                "answers": [
                  {answer_placeholders_example}
                ],
                "correctAnswer": "Description of the correct image showing the word meaning",
                "mediaData": {{}}
              }},
              "correctIndex": 0
            }}
            // ... {number_of_questions - 1} more questions with index 1, 2, etc. ...
          ]
        }}
        ```

        ### Validation Checklist:
        - Exactly {number_of_questions} questions in the data array
        - Each question has a unique index (0 to {number_of_questions - 1})
        - Each question has exactly **{number_of_answers}** answer objects in the answers array
        - Each answer object has both "id" and "text" fields
        - Answer IDs follow the format "answer-0", "answer-1", "answer-2", etc.
        - The first answer (answers[0]) is always the correct one
        - The correctAnswer field matches answers[0].text exactly
        - correctIndex is always 0
        - All question text is in {course_language_name}
        - All answer text descriptions are clear and specific for image generation
        - All content is appropriate for {level_description}
        - Content fulfills the user's request: "{prompt}"
        - All content is visually representable
        - JSON structure matches the required format exactly

        ### Important:
        - Output **only** valid JSON following the specified format
        - Do not include any explanations or text outside the JSON
        - Ensure all JSON is properly formatted and can be parsed
        - Focus on vocabulary/concepts that can be clearly represented as images
        - Remember: You generate TEXT only, audio and images are created separately
        """

        DebugUtils.log_on_demand(
            "build_prompt_for_classroom_listening_image_mc", prompt_text, toggle=False
        )

        return prompt_text
