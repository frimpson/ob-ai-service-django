class JsonSampleCoursePlannerUtils:
    
        
    @staticmethod
    def core_language_objectives_format_sample():
        return { "vocabulary" :[
                {
                    "value": "",
                },
                {
                    "value": "",
                },
                {
                    "value": "",
                }
            ],
            "grammarFocus": [
                {
                    "example": "He goes to school",
                    "grammarFocus": "present simple"
                },
                {
                    "example": "I love going to the beach",
                    "grammarFocus": "verb gerund"
                }
            ]
        }
    
    @staticmethod
    def _course_planner_base_sample():
        return """{
            "title": "A suitable title for the course",
            "description": "A one or two sentence description of the topic and purpose of the course",
            "learningOutcome": "A concise learning outcome for the course",
            "selfStudyModules": "A description of the self-study modules for the course",
            "liveClassObjective": "A description of the live class objectives for the course",
            "introductionVideoNarrative": "A brief narrative (in {instructional_language}, 10-15 sentences) for an introductory video, outlining the course’s purpose, structure, and benefits for {targetProfile}.",
            "assessmentStrategy": "A description of the assessment strategy for the course",
            "sections": [
                {
                    "title": "A suitable title for the section",
                    "index": 0,
                    "id": "section_001",
                    "lessons": [
                        {
                            "index": 0,
                            "id": "lesson_001",
                            "title": "A suitable title for the lesson which is related to the section title and the lesson objectives",
                            "context": "A short description for this lesson content, ensuring alignment with {learningGoal} and {cefrLevel}",
                            "jsonData":{
                                "lessonObjectives": [
                                    "A clear concise learning objective 1",
                                    "A clear concise learning objective 2"
                                ],
                                "setting": [
                                    "A local park"
                                ]
                            }
                        },
                        {
                            "index": 1,
                            "id": "lesson_002",
                            "title": "Park Trails",
                            "context": "The family is walking on the trails",
                            "jsonData":{
                                "lessonObjectives": [
                                    "Present continuous structures",
                                    "Talk about daily leisure activities"
                                ],
                                "setting": [
                                    "A trail in the woods of a local park"
                                ],
                            }
                        }, 
                {
                    "title": "A suitable title for the section",
                    "index": 0,
                    "id": "section_002",
                    "lessons": [
                        {
                            "index": 0,
                            "id": "lesson_003",
                            "title": "A suitable title for the lesson which is related to the section title and the lesson objectives",
                            "context": "A short description for this lesson content, ensuring alignment with {learningGoal} and {cefrLevel}",
                            "jsonData":{
                                "lessonObjectives": [
                                    "A clear concise learning objective 1",
                                    "A clear concise learning objective 2"
                                ],
                                "setting": [
                                    "A local park"
                                ]
                            }
                        }
                    ]
                }
            ]
        }"""
        

    @staticmethod
    def _course_planner_sample():
        return """{
            "title": "A suitable title for the course",
            "description": "A one or two sentence description of the topic and purpose of the course",
            "learningOutcome": "A concise learning outcome for the course",
            "selfStudyModules": "A description of the self-study modules for the course",
            "liveClassObjective": "A description of the live class objectives for the course",
            "introductionVideoNarrative": "A brief narrative (in instructional_language, 10-15 sentences) for an introductory video, outlining the course’s purpose, structure, and benefits for {targetProfile}.",
            "assessmentStrategy": "A description of the assessment strategy for the course",
            "sections": [
                {
                    "title": "A suitable title for the section",
                    "index": 0,
                    "lessons": [
                        {
                            "index": 0,
                            "title": "A suitable title for the lesson which is related to the section title and the lesson objectives",
                            "context": "A short description for this lesson content, ensuring alignment with learningGoal and cefrLevel",
                            "jsonData":{
                                "keyVocabulary": [
                                    {
                                        "word": "a word related to lesson objectives and section title",
                                        "definition": "definition of the word ",
                                        "example": "Example sentence using the word "
                                    }
                                ],
                                "essentialPhrases": [
                                    {
                                        "phrase": "a phrase related to lesson objectives and section title",
                                        "definition": "definition of the word or phrase",
                                        "example": "Example sentence using the word or phrase"
                                    }
                                ],
                                "lessonObjectives": [
                                    "Clear concise learning objective 1",
                                    "Clear concise learning objective 2"
                                ],
                                "setting": [
                                    "Where the lesson is taking place, e.g., a park, an office etc"
                                ],
                                "grammarFocus": [
                                    {
                                        "concept": "A relevant grammar concept related to lesson objectives",
                                        "explanation": "an explanation",
                                        "example": "An Example"
                                    }
                                ]
                            }
                        },
                        {
                            "index": 1,
                            "title": "A suitable title for the lesson which is related to the section title and the lesson objectives",
                            "context": "A short description for this lesson content, ensuring alignment with {learningGoal} and {cefrLevel}",
                            "jsonData":{
                                "keyVocabulary": [
                                    {
                                        "word": "a word related to lesson objectives",
                                        "definition": "definition",
                                        "example": "example sentence"
                                    }
                                ],
                                "essentialPhrases": [
                                    {
                                        "phrase": "a phrase related to lesson objectives",
                                        "meaning": "meaning",
                                        "usage": "when to use this phrase"
                                    }
                                ],
                                "lessonObjectives": [
                                    "Clear concise learning objective 1",
                                    "Clear concise learning objective 2"
                                ],
                                "setting": [
                                    "What is the setting of the lesson, e.g., a park, an office etc"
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
    def _course_planner_pronunciation_sample():
        return """{
            "title": "A suitable title for the course",
            "description": "A one or two sentence description of the topic and purpose of the course",
            "learningOutcome": "A concise learning outcome for the course",
            "selfStudyModules": "A description of the self-study modules for the course",
            "liveClassObjective": "A description of the live class objectives for the course",
            "introductionVideoNarrative": "A brief narrative (in instructional_language, 10-15 sentences) for an introductory video, outlining the course’s purpose, structure, and benefits for {targetProfile}.",
            "assessmentStrategy": "A description of the assessment strategy for the course",
            "sections": [
                {
                    "title": "A suitable title for the section",
                    "index": 0,
                    "lessons": [
                        {
                            "index": 0,
                            "title": "A suitable title for the lesson which is related to the section title and the lesson objectives",
                            "context": "A short description for this lesson content, ensuring alignment with learningGoal and cefrLevel",
                            "jsonData":{
                                "keyVocabulary": [
                                    {
                                        "word": "a morpheme or simple word related to lesson objectives and section title",
                                        "definition": "none",
                                        "example": "same as word"
                                    }
                                ],
                                "essentialPhrases": [
                                    {
                                        "phrase": "a very basic phrase related to lesson objectives and section title",
                                        "meaning": "meaning of the phrase",
                                        "usage": "when to use this phrase"
                                    }
                                ],
                                "lessonObjectives": [
                                    "Clear concise learning objective 1",
                                    "Clear concise learning objective 2"
                                ],
                                "setting": [
                                    "Where the lesson is taking place, e.g., a park, an office etc"
                                ],
                                "grammarFocus": [
                                    {
                                        "concept": "none",
                                        "explanation": "none",
                                        "example": "none"
                                    }
                                ]
                            }
                        },
                        {
                            "index": 1,
                            "title": "A suitable title for the lesson which is related to the section title and the lesson objectives",
                            "context": "A short description for this lesson content, ensuring alignment with learningGoal and cefrLevel",
                            "jsonData":{
                                "keyVocabulary": [
                                    {
                                        "word": "a morpheme or simple word related to lesson objectives",
                                        "definition": "none",
                                        "example": "Example sentence using the word or phrase"
                                    }
                                ],
                                "essentialPhrases": [
                                    {
                                        "phrase": "a very basic phrase related to lesson objectives",
                                        "meaning": "meaning of the phrase",
                                        "usage": "when to use this phrase"
                                    }
                                ],
                                "lessonObjectives": [
                                    "Clear concise learning objective 1",
                                    "Clear concise learning objective 2"
                                ],
                                "setting": [
                                    "What is the setting of the lesson, e.g., a park, an office etc"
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
    def _course_planner_pronunciation__chinese_sample():
        return """{
            "title": "A suitable title for the course",
            "description": "A one or two sentence description of the topic and purpose of the course",
            "learningOutcome": "A concise learning outcome for the course",
            "selfStudyModules": "A description of the self-study modules for the course",
            "liveClassObjective": "A description of the live class objectives for the course",
            "introductionVideoNarrative": "A brief narrative (in instructional_language) 10-15 sentences for an introductory video, outlining the course's purpose, structure, and benefits for targetProfile.",
            "assessmentStrategy": "A description of the assessment strategy for the course",
            "sections": [
                {
                    "title": "A suitable title for the section",
                    "index": 0,
                    "lessons": [
                        {
                            "index": 0,
                            "title": "A suitable title for the lesson which is related to the section title and the lesson objectives",
                            "context": "A short description for this lesson content, ensuring alignment with learningGoal and cefrLevel",
                            "jsonData":{
                                "keyVocabulary": [
                                    {
                                        "pinyin_sample": "mā",
                                        "character_equivalent": "妈",
                                        "character_meaning": "mother",
                                    },
                                     {
                                        "pinyin_sample": "mǎ",
                                        "character_equivalent": "马",
                                        "character_meaning": "horse",
                                    },
                                     {
                                        "pinyin_sample": "mà",
                                        "character_equivalent": "骂",
                                        "character_meaning": "scold",    
                                        },
                                    {
                                        "pinyin_sample": "ma",
                                        "character_equivalent": "吗",
                                        "character_meaning": "question particle",
                                    },
                                    {
                                        "pinyin_sample": "mài",
                                        "character_equivalent": "卖",
                                        "character_meaning": "sell",
                                    },
                                    {
                                        "pinyin_sample": "mǎi",
                                        "character_equivalent": "买",
                                        "character_meaning": "buy",
                                    },
                                    {
                                        "pinyin_sample": "māi",
                                        "character_equivalent": "埋",
                                        "character_meaning": "bury",
                                    },
                                    {
                                        "pinyin_sample": "máng",
                                        "character_equivalent": "忙",
                                        "character_meaning": "busy",
                                    },
                                ],
                                "essentialPhrases": [
                                    {
                                        "phrase": "a very basic phrase related to lesson objectives and section title",
                                        "meaning": "meaning of the phrase",
                                        "usage": "when to use this phrase"
                                    }
                                ],
                                "lessonObjectives": [
                                    "Clear concise learning objective 1",
                                    "Clear concise learning objective 2"
                                ],
                                "setting": [
                                    "Where the lesson is taking place, e.g., a park, an office etc"
                                ],
                                "grammarFocus": [
                                    {
                                        "concept": "none",
                                        "explanation": "none",
                                        "example": "none"
                                    }
                                ]
                            }
                        },
                        {
                            "index": 1,
                            "title": "A suitable title for the lesson which is related to the section title and the lesson objectives",
                            "context": "A short description for this lesson content, ensuring alignment with learningGoal and cefrLevel",
                            "jsonData":{
                                "keyVocabulary": [
                                    {
                                        "pinyin_sample": "dé",
                                        "character_equivalent": "德",
                                        "character_meaning": "moral"
                                    },
                                    {
                                        "pinyin_sample": "de",
                                        "character_equivalent": "的",
                                        "character_meaning": "of particle"
                                     
                                    },
                                    {
                                        "pinyin_sample": "dà",
                                        "character_equivalent": "大",
                                        "character_meaning": "big"
                                    },
                                    {
                                        "pinyin_sample": "dǎ",
                                        "character_equivalent": "打",
                                        "character_meaning": "hit"
                                    },
                                    {
                                        "pinyin_sample": "dài",
                                        "character_equivalent": "带",
                                        "character_meaning": "bring"
                                    },
                                    {
                                        "pinyin_sample": "dàn",
                                        "character_equivalent": "但",
                                        "character_meaning": "but"
                                    },
                                    {
                                        "pinyin_sample": "dì",
                                        "character_equivalent": "地",
                                        "character_meaning": "ground"
                                    }
                                ],
                                "essentialPhrases": [
                                    {
                                        "phrase": "a very basic phrase related to lesson objectives",
                                        "meaning": "meaning of the phrase",
                                        "usage": "when to use this phrase"
                                    }
                                ],
                                "lessonObjectives": [
                                    "Clear concise learning objective 1",
                                    "Clear concise learning objective 2"
                                ],
                                "setting": [
                                    "What is the setting of the lesson, e.g., a park, an office etc"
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
            "estimatedLiveLessonTimeHours": "2",
            "estimatedOnlineStudyTimeHours": "3"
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
    def _summarize_structure_of_document_sample():
        return """{
            "sections": [
                {
                    "title": "Section title 1",
                    "id": "id of section",
                    "content_summary": "content summary of section",
                    "lessons": [
                        {
                            "title": "Lesson title 1",
                            "id": "id of lesson",
                            "content_summary": "content summary of lesson",
                            "keyTerms": [
                                {"term":"key term 1", "definition":"definition of key term 1"},
                                {"term":"key term 2", "definition":"definition of key term 2"},
                                {"term":"key term 3", "definition":"definition of key term 3"}
                            ],
                            "learning_focus": "learning focus of lesson"
                        },
                        {
                            "title": "Lesson title 2",
                            "id": "id of lesson",
                            "content_summary": "content summary of lesson",
                            "keyTerms": [
                                {"term":"key term 1", "definition":"definition of key term 1"},
                                {"term":"key term 2", "definition":"definition of key term 2"},
                                {"term":"key term 3", "definition":"definition of key term 3"}
                            ],
                            "learning_focus": "learning focus of lesson"
                        }
                    ]
                    
                }
            ]
                
        """

    @staticmethod
    def _course_planner_json_data_only_sample():
        """
        jsonData-only sample for language course planner lesson enrichment.
        Intended for single-lesson detail prompts where the model should return ONLY jsonData keys.
        """
        return """{
            "keyVocabulary": [
                {
                    "word": "example word",
                    "definition": "example definition",
                    "example": "example sentence"
                }
            ],
            "essentialPhrases": [
                {
                    "phrase": "example phrase",
                    "meaning": "example meaning",
                    "usage": "example usage"
                }
            ],
            "grammarFocus": [
                {
                    "concept": "example concept",
                    "explanation": "example explanation",
                    "example": "example sentence"
                }
            ],
            "languageTips": [
                "example language tip"
            ]
        }"""

    @staticmethod
    def _course_planner_pronunciation_json_data_only_sample():
        """
        jsonData-only sample for pronunciation course planner lesson enrichment (non-Chinese).
        """
        return """{
            "keyVocabulary": [
                {
                    "word": "example morpheme",
                    "definition": "none",
                    "example": "same as word"
                }
            ],
            "essentialPhrases": [
                {
                    "phrase": "example phrase",
                    "meaning": "example meaning",
                    "usage": "example usage"
                }
            ],
            "grammarFocus": [
                {
                    "concept": "none",
                    "explanation": "none",
                    "example": "none"
                }
            ],
            "languageTips": [
                "example language tip"
            ]
        }"""

    @staticmethod
    def _course_planner_pronunciation_chinese_json_data_only_sample():
        """
        jsonData-only sample for pronunciation course planner lesson enrichment (Chinese).
        Uses pinyin_sample/character_equivalent/character_meaning keys which are later normalized.
        """
        return """{
            "keyVocabulary": [
                {
                    "pinyin_sample": "mā",
                    "character_equivalent": "妈",
                    "character_meaning": "ma (1st tone)"
                },
                {
                    "pinyin_sample": "mǎ",
                    "character_equivalent": "马",
                    "character_meaning": "ma (3rd tone)"
                },
                {
                    "pinyin_sample": "mà",
                    "character_equivalent": "骂",
                    "character_meaning": "ma (4th tone)"
                },
                {
                    "pinyin_sample": "ba",
                    "character_equivalent": "吧",
                    "character_meaning": "ba (neutral tone)"
                },
                {
                    "pinyin_sample": "pā",
                    "character_equivalent": "拍",
                    "character_meaning": "pa (1st tone)"
                },
                {
                    "pinyin_sample": "pǎ",
                    "character_equivalent": "爬",
                    "character_meaning": "pa (3rd tone)"
                },
                {
                    "pinyin_sample": "pà",
                    "character_equivalent": "怕",
                    "character_meaning": "pa (4th tone)"
                }
            ],
            "essentialPhrases": [
                {
                    "phrase": "example phrase",
                    "meaning": "example meaning",
                    "usage": "example usage"
                }
            ],
            "grammarFocus": [
                {
                    "concept": "none",
                    "explanation": "none",
                    "example": "none"
                }
            ],
            "languageTips": [
                "example language tip"
            ]
        }"""

    @staticmethod
    def _course_planner_skills_json_data_only_sample():
        """
        jsonData-only sample for skills course planner lesson enrichment.
        Matches the skills prompt convention: grammarFocus fields empty strings, languageTips empty array.
        """
        return """{
            "keyVocabulary": [
                {
                    "word": "example term",
                    "definition": "example definition",
                    "example": "example sentence"
                }
            ],
            "essentialPhrases": [
                {
                    "phrase": "example phrase",
                    "meaning": "example meaning",
                    "usage": "example usage"
                }
            ],
            "grammarFocus": [
                {
                    "concept": "",
                    "explanation": "",
                    "example": ""
                }
            ],
            "languageTips": []
        }"""
