class JsonSampleClassroomTestUtils:
   

    @staticmethod
    def vocab_multiple_choice_sample():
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
    def matching_terminology_sample():
        return {
            "instruction": "Instruction for matching activity",
            "index": 0,
            "data": [
                {
                    "index": 0,
                    "jsonData": {
                        "prompts": [{"prompt": "dog", "code": "A"}, {"prompt": "cat", "code": "B"}],
                        "answers": [{"option": "狗", "code": "A"}, {"option": "猫", "code": "B"}],
                    },
                }
            ],
        }

    @staticmethod
    def reading_comprehension_sample():
        return {
            "instruction": "Instruction for multiple choice's drill",
            "readingPassage": "Once upon a time, there was a boy who loved a girl, and her name was Olivia.",
            "index": 0,
            "data": [
                {
                    "index": 0,
                    "jsonData": {
                        "question": "How did the boy feel",
                        "answers": ["He felt love.", "He felt sad.", "He felt hungry.", "He felt happy."],
                        "correctAnswer": "He felt love.",
                    },
                    "correctIndex": 0,
                }
            ],
        }
        
    @staticmethod
    def reading_comprehension_blank_sample():
        return {
            "instruction": "Instruction for multiple choice's drill",
            "readingPassage": "Network security is the practice __________ and systems from attack, damage, or unauthorized access. The main goal is __________ the network and protect the data from being compromised.",
            "index": 0,
            "data": [
                {
                    "index": 0,
                    "jsonData": {
                        "question": "",
                        "answers": ["of protecting networks", "of hacking networks", "of monitoring computers", "of computing networks"],
                        "correctAnswer": "of protecting networks",
                    },
                    "correctIndex": 0,
                },
                {
                    "index": 1,
                    "jsonData": {
                        "question": "",
                        "answers": ["to prevent unauthorized access to ", "to ensure the data is being compromised on", "to monitor methods of attack on", "to identify non-performant nodes on"],
                        "correctAnswer": "to prevent unauthorized access",
                    },
                    "correctIndex": 0,
                }
            ],
        }
        
    @staticmethod
    def sentence_listening_comprehension_sample():
        return {
            "instruction": "Instruction for multiple choice's drill",
            "index": 0,
            "data": [
                {
                    "index": 0,
                    "jsonData": {
                        "question": "I went to the bank yesterday.",
                        "answers": ["我昨天去银行。", "我没有去银行.", "我没有开车.", "我会去银行"],
                        "correctAnswer": "我昨天去银行。",
                        "mediaData": {}
                    },
                    "correctIndex": 0,
                }
            ],
        }

    @staticmethod
    def grammar_multiple_choice_sample():
        return {
            "instruction": "Instruction for multiple choice's drill",
            "index": 0,
            "data": [
                {
                    "index": 0,
                    "jsonData": {
                        "question": "I _______ the bank yesterday.",        
                        "answers": ["went to", "goes to.", "have go at.", "went at"],
                        "correctAnswer": "went to",
                        "mediaData": {}
                    },
                    "correctIndex": 0,
                }
            ],
        }
        
    @staticmethod
    def written_short_answer_sample():
        return {
            "instruction": "Instruction for written short answer",
            "index": 0,
            "data": [
                {
                    "index": 0,
                    "jsonData": {
                        "question": "Where did you go yesterday.",        
                        "mediaData": {}
                    },
                    "correctIndex": 0,
                }
            ],
        }