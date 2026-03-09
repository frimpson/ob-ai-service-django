class JsonSampleUtils:
    @staticmethod
    def vocab_format_sample():
        return  """{
            "vocabularies": {
                "instruction": "Learn these words and phrases",
                "index": 0,
                "type": "lessonInput",
                "data": [
                    {
                        "index": 0,
                        "jsonData": {
                            "value": "",
                            "phonetic": "",
                            "explanation":"",
                            "mediaData": {},
                            "part_of_speech": "",
                            "voice_id": "",
                        }
                    },{
                        "index": 1,
                        "jsonData": {
                            "value": "",
                            "phonetic": "",
                            "explanation":"",
                            "mediaData": {},
                            "part_of_speech": "",
                            "voice_id": "",
                        }
                    }
                ]
            }
        }"""
        
    @staticmethod
    def writing_topic_format_sample():
        return """{
            "topic": "A suitable topic for the CEFR level. You can write about suggestion 1"
            "vocabularies": [
                {"value": "vocabulary 1", "explanation": "explanation of the vocabulary"}, 
                {"value": "vocabulary 2", "explanation": "explanation of the vocabulary"}, 
                {"value": "vocabulary 3", "explanation": "explanation of the vocabulary"}],
            "phrases": [
                {"value": "phrase 1", "explanation": "explanation of the phrase"}, 
                {"value": "phrase 2", "explanation": "explanation of the phrase"}, 
                {"value": "phrase 3", "explanation": "explanation of the phrase"}]
        }"""
        
    @staticmethod
    def speaking_analyzer_format_sample():
        return """{
            "studentUtterance": "I am a stud not a teacher"
            "exemplarSentence": "I am a student, not a teacher.",
            "errors": [{"highlight": "student", "description": "explanation of the error"}],
            "rating": 2
        }"""
    
    @staticmethod
    def is_speaking_analyzer_valid(data):
        """
        Validates that the provided data matches the speaking analyzer format.
        
        Expected format:
        {
            "studentUtterance": "string (non-empty)",
            "exemplarSentence": "string (non-empty)",
            "studentUtteranceNoPunctuation": "string (non-empty)",
            "exemplarSentenceNoPunctuation": "string (non-empty)",
            "differing_words": [] (array, can be empty),
            "score": integer
        }
        
        Args:
            data: The data to validate (dict or JSON string)
            
        Returns:
            bool: True if valid, False otherwise
        """
        import json
        
        try:
            # If data is a string, parse it as JSON
            if isinstance(data, str):
                data = json.loads(data)
            
            # Check that data is a dictionary
            if not isinstance(data, dict):
                return False
            
            # Required string fields (non-empty)
            required_string_fields = [
                "studentUtterance",
                "exemplarSentence",
                "studentUtteranceNoPunctuation",
                "exemplarSentenceNoPunctuation"
            ]
            
            for field in required_string_fields:
                if field not in data:
                    return False
                if not isinstance(data[field], str) or len(data[field]) == 0:
                    return False
            
            # Check differing_words is a list (can be empty)
            if "differing_words" not in data:
                return False
            if not isinstance(data["differing_words"], list):
                return False
            
            # Check score is an integer
            if "score" not in data:
                return False
            if not isinstance(data["score"], int):
                return False
            
            return True
            
        except (json.JSONDecodeError, ValueError, TypeError):
            return False
        
    @staticmethod
    def writing_advisor_format_sample():
        return {
        "topic": "string",
        "errors": [
            {
            "type": "string",
            "description": "string",
            "explanation": "string",
            "solution": "string",
            "highlight": "string"
            }
        ],
        "improvements": [
            {
            "type": "string",
            "description": "string",
            "explanation": "string",
            "solution": "string",
            "highlight": "string"
            }
        ],
        "feedbacks": [
            {
            "type": "string",
            "description": "string",
            "explanation": "string",
            "solution": "string",
            "grade": "string"
            }
        ],
        "overall": {
            "feedback": "string",
            "grade": "string"
        }
    }
        
        
    @staticmethod
    def speaking_evaluation_format_sample():
        return {
        "topic": "string",
        "fluencyAndCoherence": 
            {
                "score": 8,
                "feedback": "",
                "sampleErrors": [],
                "sampleImprovements": []
            },
            "lexicalResource": 
            {
                "score": 8,
                "feedback": "",
                "sampleErrors": [],
                "sampleImprovements": []
            },
            "accuracy": 
            {
                "score": 8,
                "feedback": "",
                "sampleErrors": [],
                "sampleImprovements": []
            },
            "pronunciation": 
            {
                "score": 8,
                "feedback": "",
                "sampleErrors": [],
                "sampleImprovements": []
            },
            "lengthRequirement": 
            {
                "score": 8,
                "feedback": "",
                "sampleErrors": [],
                "sampleImprovements": []
            },
            "overall":{
                "score": 8,
                "feedback": "",
                "areasForImprovement":"",
                "suggestedTerms":[],
                "suggestedPhrases":[],
                "suggestedNarrativeStructure": []
            }
                                
    }
        
    @staticmethod
    def core_language_objectives_format_sample():
        return {
            "vocabulary": [
                {"value": "", "explanation": "", "frequency": "0 - 1000", "index": 0},
                {
                    "value": "",
                    "explanation": "",
                    "frequency": "1001 - 2000",
                    "index": 1,
                },
                {"value": "", "explanation": "", "frequency": "3001 - 4000", "index": 2},
            ]
        }

    @staticmethod
    def lesson_input_format_sample():
        return {
            "index": 0,
            "data": [],
            "jsonData": {"value": "", "explanation": "", "mediaData": {}, "phonetic": ""},
        }

    @staticmethod
    def lesson_input_set_format_sample():
        return {
            "instruction": "Instruction for vocab set",
            "index": 0,
            "data": [
                {
                    "index": 0,
                    "data": [],
                    "jsonData": {"value": "", "explanation": "", "mediaData": {}, "phonetic": ""},
                }
            ],
        }

    @staticmethod
    def writing_advisor_format_sample():
        return {
            "topic": "string",
            "errors": [
                {
                    "type": "string",
                    "description": "string",
                    "explanation": "string",
                    "solution": "string",
                    "highlight": "string",
                }
            ],
            "improvements": [
                {
                    "type": "string",
                    "description": "string",
                    "explanation": "string",
                    "solution": "string",
                    "highlight": "string",
                }
            ],
            "feedbacks": [
                {
                    "type": "string",
                    "description": "string",
                    "explanation": "string",
                    "solution": "string",
                    "grade": "string",
                }
            ],
            "overall": {"feedback": "string", "grade": "string"},
        }

    @staticmethod
    def core_language_objectives_format_sample():
        return {
            "vocabulary": [
                {
                    "value": "",
                },
                {
                    "value": "",
                },
                {
                    "value": "",
                },
            ],
            "grammarFocus": [
                {"example": "He goes to school", "grammarFocus": "present simple"},
                {"example": "I love going to the beach", "grammarFocus": "verb gerund"},
            ],
        }

    @staticmethod
    def dialog_format_sample():
        return {
            "context": "Dialog context",
            "introduction": "Dialog Introduction",
            "index": 0,
            "lines": [
                {
                    "index": 0,
                    "content": "Dialog Line content 1",
                    "gender": "male",
                    "speaker_id": "id",
                    "start": "00:00:00",
                    "end": "00:00:00",
                },
                {
                    "index": 1,
                    "content": "Dialog Line content 2",
                    "gender": "female",
                    "speaker_id": "id",
                    "start": "00:00:00",
                    "end": "00:00:00",
                },
            ],
            "vocabularies": {
                "instruction": "A clear and concise instruction",
                "index": 0,
                "type": "lessonInput",
                "data": [
                    {
                        "index": 0,
                        "jsonData": {
                            "value": "",
                            "phonetic": "",
                            "explanation":"",
                            "mediaData": {},
                            "part_of_speech": "",
                            "voice_id": "",
                        }
                    },{
                        "index": 1,
                        "jsonData": {
                            "value": "",
                            "phonetic": "",
                            "explanation":"",
                            "mediaData": {},
                            "part_of_speech": "",
                            "voice_id": "",
                        }
                    }
                ]
            }
        }

    @staticmethod
    def parts_of_speech():
        return [
            "Proper Noun",
            "Concrete Noun",
            "Abstract Noun",
            "Collective Noun",
            "Gerund",
            "Pronoun",
            "Adjective",
            "Verb",
            "Adverb",
            "Preposition",
            "Conjunction",
            "Interjection",
            "Articles",
            "Phrase",
        ]

    @staticmethod
    def true_false_sample():
        return {
            "instruction": "Instruction for true false's drill",
            "index": 0,
            "data": [
                {
                    "index": 0,
                    "data": ["汽车 means 'car' in Chinese"],
                    "jsonData": {
                        "explanation": "汽车 is a Chinese word that means 'car'",
                        "correct": True,
                    },
                    "correctIndex": 0,
                },
                {
                    "index": 0,
                    "data": ["公共汽车 means 'car' in Chinese"],
                    "jsonData": {
                        "explanation": "公共汽车 is a Chinese word that means 'bus'",
                        "correct": False,
                    },
                    "correctIndex": 0,
                },
            ],
        }

    @staticmethod
    def true_false_dialog_sample():
        return {
            "instruction": "Instruction for true false drill",
            "index": 0,
            "data": [
                {
                    "index": 0,
                    "data": ["The man likes to eat ice cream"],
                    "jsonData": {
                        "explanation": "The man likes to eat pizza",
                        "correct": False,
                    },
                    "correctIndex": 1,
                },
                {
                    "index": 0,
                    "data": ["A dog has a tail"],
                    "jsonData": {
                        "explanation": "Yes, a dog has a tail",
                        "correct": True,
                    },
                    "correctIndex": 0,
                },
            ],
        }

    @staticmethod
    def multiple_choice_sample():
        return {
            "instruction": "Instruction for multiple choice's drill",
            "index": 0,
            "data": [
                {
                    "index": 0,
                    "jsonData": {
                        "question": "question for multiple choices drill?",
                        "answers": ["answer 1", "answer 2"],
                        "correctAnswer": "answer 1",
                    },
                    "correctIndex": 0,
                }
            ],
        }

    @staticmethod
    def speaking_analyzer_sample():
        return """
        {
            "instruction": "Instruction for multiple choice's drill",
            "data": [
                {
                    "jsonData": {
                        "statement": "我在喝咖啡",
                        "definition": "I am drinking coffee"
                    },
                    "activityType": "speakingAnalyzer",
                    "index": 0
                }
            ]
        }"""
        
    @staticmethod
    def multiple_choice_set_listening_vocabulary_sample():
        return {
            "instruction": "Instruction for multiple choice's drill",
            "index": 0,
            "data": [
                {
                    "index": 0,
                    "jsonData": {
                        "question": "The man ate a hamburger",
                        "answers": ["hamburger", "woman", "apple", "banana"],
                        "correctAnswer": "hamburger",
                    },
                    "correctIndex": 0,
                },
                {
                    "index": 1,
                    "jsonData": {
                        "question": "We went to the park yesterday",
                        "answers": ["park", "restaurant", "library", "museum"],
                        "correctAnswer": "park",
                    },
                    "correctIndex": 0,
                },
                {
                    "index": 2,
                    "jsonData": {
                        "question": "There was a big storm last night",
                        "answers": ["storm", "sun", "rain", "wind"],
                        "correctAnswer": "storm",
                    },
                    "correctIndex": 0,
                },
            ],
        }
        
    @staticmethod 
    def multiple_choice_set_listening_pronunciation_sample():
        return {
            "instruction": "What sound did you hear?",
            "index": 0,
            "data": [
                {
                    "index": 0,
                    "jsonData": {
                        "question": "We waited",
                        "answers": ["waited", "baited", "wetted", "later"],
                        "correctAnswer": "waited",
                    },
                    "correctIndex": 0,
                },
                {
                    "index": 1,
                    "jsonData": {
                        "question": "They stayed in a hotel",
                        "answers": ["stayed", "played", "stay", "play"],
                        "correctAnswer": "park",
                    },
                    "correctIndex": 0,
                },
                {
                    "index": 2,
                    "jsonData": {
                        "question": "He washed his hands",
                        "answers": ["washed", "wished", "washing", "wishes"],
                        "correctAnswer": "washed",
                    },
                    "correctIndex": 0,
                },
            ],
        }

    @staticmethod
    def multiple_choice_set_sample():
        return {
            "instruction": "Instruction for multiple choice's drill",
            "index": 0,
            "data": [
                {
                    "index": 0,
                    "jsonData": {
                        "question": "I have a cat",
                        "answers": ["answer 1", "answer 2"],
                        "correctAnswer": "answer 1",
                    },
                    "correctIndex": 0,
                },
                {
                    "index": 1,
                    "jsonData": {
                        "question": "She has a dog",
                        "answers": ["answer 1", "answer 2"],
                        "correctAnswer": "answer 1",
                    },
                    "correctIndex": 0,
                },
                {
                    "index": 2,
                    "jsonData": {
                        "question": "They have a car",
                        "answers": ["answer 1", "answer 2"],
                        "correctAnswer": "answer 1",
                    },
                    "correctIndex": 0,
                },
            ],
        }

    @staticmethod
    def spoken_answer_set_sample():
        return {
            "instruction": "Instruction for spoken answer",
            "index": 0,
            "data": [
                {
                    "index": 0,
                    "jsonData": {
                        "question": "a question",
                    },
                },
                {
                    "index": 1,
                    "jsonData": {
                        "question": "another question",
                    },
                },
            ],
        }

    @staticmethod
    def spoken_expected_answer_set_sample():
        return {
            "instruction": "Instruction for spoken answer",
            "index": 0,
            "data": [
                {
                    "index": 0,
                    "jsonData": {"question": "What time is the game", "answer": "3PM, mid-afternoon, around three this afternoon"},
                },
                {
                    "index": 1,
                    "jsonData": {"question": "Where did they eat", "answer": "cafe, coffee shop, bistro"},
                },
            ],
        }
        
    @staticmethod
    def spoken_expected_answer_word_set_sample():
        return {
            "instruction": "Instruction for spoken answer",
            "index": 0,
            "data": [
                {
                    "index": 0,
                    "jsonData": {"question": "Dog", "answer": "Dog"},
                },
                {
                    "index": 1,
                    "jsonData": {"question": "Cat", "answer": "Cat"},
                },
            ],
        }
        
    @staticmethod
    def spoken_expected_answer_pronounciation_set_sample():
        return {
            "instruction": "Instruction for spoken answer",
            "index": 0,
            "data": [
                {
                    "index": 0,
                    "jsonData": {"question": "我的妈妈", "answer": "我的妈妈"},
                },
                {
                    "index": 1,
                    "jsonData": {"question": "吃饭", "answer": "吃饭"},
                },
            ],
        }

    @staticmethod
    def spoken_answer_item_sample():
        return {
            "index": 0,
            "jsonData": {
                "question": "Is this a question?",
            },
        }

    @staticmethod
    def multiple_choice_item_sample():
        return {
            "index": 0,
            "jsonData": {
                "question": "question for multiple choices drill?",
                "answers": ["answer 1", "answer 2"],
                "correctAnswer": "answer 1",
            },
            "correctIndex": 0,
        }

    @staticmethod
    def flashcard_set_sample():
        return {
            "instruction": "Instruction ",
            "index": 0,
            "data": [
                {
                    "index": 0,
                    "data": [
                        "pattern1_SyntaxExamplePrompt1",
                        "pattern1_SyntaxExample1",
                    ],
                    "jsonData": {"mediaData": {}},
                },
                {
                    "index": 1,
                    "data": [
                        "pattern1_SyntaxExamplePrompt2",
                        "pattern1_SyntaxExample2",
                    ],
                    "jsonData": {"mediaData": {}},
                },
                {
                    "index": 2,
                    "data": [
                        "pattern1_SyntaxExamplePrompt3",
                        "pattern1_SyntaxExample3",
                    ],
                    "jsonData": {"mediaData": {}},
                },
                {
                    "index": 3,
                    "data": [
                        "pattern1_SyntaxExamplePrompt4",
                        "pattern1_SyntaxExample4",
                    ],
                    "jsonData": {"mediaData": {}},
                },
                {
                    "index": 4,
                    "data": [
                        "pattern2_SyntaxExamplePrompt1",
                        "pattern2_SyntaxExample1",
                    ],
                    "jsonData": {"mediaData": {}},
                },
                {
                    "index": 5,
                    "data": [
                        "pattern2_SyntaxExamplePrompt2",
                        "pattern2_SyntaxExample2",
                    ],
                    "jsonData": {"mediaData": {}},
                },
                {
                    "index": 6,
                    "data": [
                        "pattern2_SyntaxExamplePrompt3",
                        "pattern2_SyntaxExample3",
                    ],
                    "jsonData": {"mediaData": {}},
                },
                {
                    "index": 7,
                    "data": [
                        "pattern2_SyntaxExamplePrompt4",
                        "pattern2_SyntaxExample4",
                    ],
                    "jsonData": {"mediaData": {}},
                },
                {
                    "index": 8,
                    "data": [
                        "pattern3_SyntaxExamplePrompt1",
                        "pattern3_SyntaxExample1",
                    ],
                    "jsonData": {"mediaData": {}},
                },
                {
                    "index": 9,
                    "data": [
                        "pattern3_SyntaxExamplePrompt2",
                        "pattern3_SyntaxExample2",
                    ],
                    "jsonData": {"mediaData": {}},
                },
                {
                    "index": 10,
                    "data": [
                        "pattern3_SyntaxExamplePrompt3",
                        "pattern3_SyntaxExample3",
                    ],
                    "jsonData": {"mediaData": {}},
                },
                {
                    "index": 11,
                    "data": [
                        "pattern3_SyntaxExamplePrompt4",
                        "pattern3_SyntaxExample4",
                    ],
                    "jsonData": {"mediaData": {}},
                },
            ],
        }

    @staticmethod
    def flashcard_item_sample():
        return {
            "index": 0,
            "data": ["pattern1_SyntaxExamplePrompt1", "pattern1_SyntaxExample1"],
            "jsonData": {"mediaData": {}},
        }
        
    @staticmethod
    def flashcard_kanji_item_sample():
        return {

            "instruction": "Instruction ",
            "index": 0,
            "data": [
                {
                    "index": 0,
                    "data": ["好", "好 good"],
                    "jsonData": {"phonetic":"hǎo","mediaData":{}}
                },
                {
                    "index": 1,
                    "data": ["你", "你 you"],
                    "jsonData": {"phonetic":"nǐ","mediaData":{}}
                },
            ]
        }

    @staticmethod
    def flashcard_item_inverted_sample():
        return {
            "index": 0,
            "data": ["pattern1_SyntaxExample1", "pattern1_SyntaxExamplePrompt1 ||| pattern1_SyntaxExample1"],
            "jsonData": {"mediaData": {}},
        }

    @staticmethod
    def placement_test_sample():
        return """{
            "instruction": "Choose the best answer for each question",
            "title": "t1",
            "description" : "d1",
            "index": 0,
            "data": [
                {
                    "index": 0,
                    "jsonData": {
                        "question": "今天是____",
                        "answers": ["星期一", "一星期, "一个月", "末周"],
                        "correctAnswer": "星期一",
                        "cefrLevel": "N/A"
                    },
                    "correctIndex": 0
                },
                {
                    "index": 0,
                    "jsonData": {
                        "question": "你住在____",
                        "answers": ["哪里", "什么, "怎么", "免外"],
                        "correctAnswer": "哪里",
                        "cefrLevel": "N/A"
                    }, 
                    "correctIndex":  0
                }

            ]
        }"""
        
    @staticmethod
    def spoken_answer_response_sample():
        return """{
            "rating": 3,
            "translation": "我父亲是医生",
            "exemplar": "My father is an engineer",
            "exemplarTranslation": "我父亲是工程师",
            "ratingRationale": "The user input is a clear and concise response to the question.",
            "userText": "My father is a doctor"
        }"""
        
    @staticmethod
    def correct_transcription_sample():
        return """{
            "originalUtterance": "I didn't no but now I do",
            "correctTranscription": "I didn't know, but now I do.",
            }"""

    @staticmethod
    def evaluation_test_sample():
        return """{
            "instruction": "Choose the best answer for each question",
            "title": "t1",
            "description" : "d1",
            "index": 0,
            "data": [
                {
                    "index": 0,
                    "jsonData": {
                        "question": "今天是____",
                        "answers": ["星期一", "一星期, "一个月", "末周"],
                        "correctAnswer": "星期一",
                        "cefrLevel": ""
                    },
                    "correctIndex": 0
                },
                {
                    "index": 0,
                    "jsonData": {
                        "question": "你住在____",
                        "answers": ["哪里", "什么, "怎么", "免外"],
                        "correctAnswer": "哪里",
                        "cefrLevel": ""
                    }, 
                    "correctIndex":  0
                }

            ]
        }"""

    @staticmethod
    def _evaluation_sample():
        return """{
                "instruction": "Choose the best answer for each question",
                "title": "t1",
                "description" : "d1",
                "index": 0,
                "data": [
                    {
                        "index": 0,
                        "jsonData": {
                            "question": "今天是____",
                            "answers": ["星期一", "一星期, "一个月", "末周"],
                            "correctAnswer": "星期一",
                        },
                        "correctIndex": 0
                    },
                    {
                        "index": 0,
                        "jsonData": {
                            "question": "你住在____",
                            "answers": ["哪里", "什么, "怎么", "免外"],
                            "correctAnswer": "q1o1",
                        }, 
                        "correctIndex":  0
                    }

                ]
            }"""

    @staticmethod
    def _placement_test_sample_listening():
        return """{
            "instruction": "Choose the best answer for each question",
            "title": "tbd",
            "description" : "d1",
            "index": 0,
            "data": [
                {
                    "index": 0,
                    "jsonData": {
                        "question": "My name is Fred",
                        "answers": ["What is your name", "Where do you live", "Is this your bed?", "How old are you?"],
                        "correctAnswer": "What is your name?",
                        "cefrLevel": "A1"
                    },
                    "correctIndex": 0
                },
                {
                    "index": 0,
                    "jsonData": {
                        "question": "I'd love a drink of water",
                        "answers": ["What can I get you?", "Where is your bottle?", "What does she want?", "How is your drink?"],
                        "correctAnswer": "What can I get you?",
                        "cefrLevel": "A1"
                    }, 
                    "correctIndex":  0
                }

            ]
        }"""

    @staticmethod
    def _cefr_sample_format():
        return """{

            "cefr_levels": [
                {
                    "cefr_level": "A1",
                    "example sentences": ["s1", "s2", "s3", "s4", "s5", "s6"]

                },
                {
                    "cefr_level": "A2",
                    "example sentences": ["s1", "s2", "s3", "s4", "s5", "s6"]
                }

            ]
        }"""

    @staticmethod
    def _course_planner_sample():
        return """{
            "title": "Course Title",
            "description": "Course description",
            "learningOutcome": "Learning Outcome",
            "selfStudyModules": "Self-Study Modules",
            "liveClassObjective": "Live Class Objective",
            "introductionVideoNarrative": "Introduction Video Narrative",
            "assessmentStrategy": "Assessment Strategy",
            "sections": [
                {
                    "title": "Section 1",
                    "index": 0,
                    "lessons": [
                        {
                            "index": 0,
                            "title": "Lesson 1 Title",
                            "context": "Lesson 1 Context",
                            "jsonData":{
                                "keyVocabulary": [
                                    {
                                        "word": "vocabulary word",
                                        "definition": "definition",
                                        "example": "example sentence"
                                    }
                                ],
                                "essentialPhrases": [
                                    {
                                        "phrase": "phrase",
                                        "meaning": "meaning",
                                        "usage": "when to use this phrase"
                                    }
                                ],
                                "lessonObjectives": [
                                    "Lesson Objective 1"
                                ],
                                "setting": [
                                    "Setting 1"
                                ],
                                "grammarFocus": [
                                    {
                                        "concept": "a concept",
                                        "explanation": "an explanation",
                                        "example": "An Example"
                                    }
                                ]
                            }
                        },
                        {
                            "index": 1,
                            "title": "Lesson 2 Title",
                            "context": "Lesson 2 Context",
                            "jsonData":{
                                "keyVocabulary": [
                                    {
                                        "word": "vocabulary word",
                                        "definition": "definition",
                                        "example": "example sentence"
                                    }
                                ],
                                "essentialPhrases": [
                                    {
                                        "phrase": "phrase",
                                        "meaning": "meaning",
                                        "usage": "when to use this phrase"
                                    }
                                ],
                                "lessonObjectives": [
                                    "Lesson Objective 1"
                                ],
                                "setting": [
                                    "Setting 1"
                                ],
                                "grammarFocus": [
                                    {
                                        "concept": "concept",
                                        "explanation": "explanation",
                                        "example": "example 1"
                                    }
                                ]
                            }
                        }
                    ]
                }
            ]
        }"""

    @staticmethod
    def _dialogs_content_sample():
        return """{
          "dialogType": "Dialogue/Monologue",
          "dialogContent": "Dialog Content",
          "context": "Context"
      }"""

    @staticmethod
    def _dialogs_content_update_sample():
        return """{
          "dialogType": "Dialogue/Monologue",
          "dialogContent": "Dialog Content",
          "context": "Context"
          "answer": "It is 563 words long"
      }"""

    @staticmethod
    def _course_planner_lesson_content_sample():
        return """{
            "lessonId": id,
            "lessonObjectives": [
                "Lesson Objective 1"
            ],
            "setting": [
                "Setting 1"
            ],
            "keyVocabulary": [
                {
                    "word": "vocabulary word",
                    "definition": "definition",
                    "example": "example sentence"
                }
            ],
            "essentialPhrases": [
                {
                    "phrase": "phrase",
                    "meaning": "meaning",
                    "usage": "when to use this phrase"
                }
            ],
            "onlineContentAndPracticeActivities": {
                "practiceActivities": [
                    {
                        "title": "activity name",
                        "description": "activity description",
                        "instructions": ["step 1", "step 2", "step 3"]
                    }
                ],
            },
            "grammarFocus": [
                {
                "concept": "concept",
                "explanation": "explanation",
                "realLifeExamples": ["example 1", "example 2"]
                },
                {
                "concept": "concept",
                "explanation": "explanation",
                "realLifeExamples": ["example 1", "example 2"]
                }
            ],
            "languageTips": [
                "Language Tip 1"
            ],
            "estimatedLiveLessonTimeHours": "number",
            "estimatedOnlineStudyTimeHours": "number"
        }
        """

    @staticmethod
    def _course_planner_skill_lesson_content_sample():
        return """{
            "lessonId": id,
            "lessonObjectives": [
                "Lesson Objective 1"
            ],
            "setting": [
                "Setting 1"
            ],
            "onlineContentAndPracticeActivities": {
                "practiceActivities": [
                    {
                        "title": "activity name",
                        "description": "activity description",
                        "instructions": ["step 1", "step 2", "step 3"]
                    }
                ],
            },
            "estimatedLiveLessonTimeHours": "number",
            "estimatedOnlineStudyTimeHours": "number"
        }
        """

    @staticmethod
    def _course_planner_lesson_expanded_dialog_content_sample():
        return """{
            "originalDialogs: [
                {
                    "index": 0,
                    "title": "Original Dialog Title 1",
                    "context": "Original Dialog Context 1",
                    "content": "Original Dialog Content 1",
                    "focusPoints": [
                        "Focus Point 1"
                    ]
                }
            ]
        }
        """

    @staticmethod
    def _course_planner_skeleton_sample():
        return """
            Section i have x lessons, Section i+1 have y lessons, Section i+2 have z lessons,
        """

    @staticmethod
    def matching_set_sample():
        return {
            "instruction": "Instruction for matching",
            "index": 0,
            "data": [
                {
                    "index": 0,
                    "jsonData": {
                        "instruction": "a instruction",
                        "questions": [
                            {"id": "uuid", "text": "question 1", "answer": "answer 1"},
                            {"id": "uuid", "text": "question 2", "answer": "answer 2"},
                        ],
                    },
                },
                {
                    "index": 1,
                    "jsonData": {
                        "instruction": "a instruction",
                        "questions": [
                            {"id": "uuid", "text": "question 1", "answer": "answer 1"},
                            {"id": "uuid", "text": "question 2", "answer": "answer 2"},
                        ],
                    },
                },
            ],
        }
        
    @staticmethod
    def translate_inputs_sample():
        return{
            "activityId": "abkljgggggthy",
            "translations":[
                {
                    "value": "original word",
                    "explanation": "translation of the original word",
                },
                {
                    "value": "original word",
                    "explanation": "translation of the original word",
                },
                
            ]
                
            }

    @staticmethod
    def practice_what_you_know_sample():
        return{
            "index": 0,
            "instruction": "Instruction for practice what you know",
            "data": [
                {
                    "index": 0,
                    "jsonData": {
                        "part": "Part 1",
                        "topic": "Why does center of gravity affect athletic movements?",
                        "timing": 60000,
                        "description": "",
                        "instruction": "Instruction for practice what you know",
                        "suggestions": [
                            "efficient use of center of gravity",
                            "balanced movements"
                        ],
                        "suggestionTitle": "You may talk about:"
                    }
                },
                {
                    "index": 1,
                    "jsonData": {
                        "part": "Part 1",
                        "topic": "What are the key principles of bio-mechanics?",
                        "timing": 60000,
                        "description": "",
                        "instruction": "Instruction for practice what you know",
                        "suggestions": [
                            "biological structure",
                            "evolutionary development"
                        ],
                        "suggestionTitle": "You may talk about:"
                    }
                }
            ]
        }
