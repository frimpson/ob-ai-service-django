import logging
from apps.ai.utils.exception_utils import ExceptionUtils


class ClassroomTestActivityValidator:
    """
    Validator class for classroom test activities.
    Provides static methods to validate different types of test activities.
    """
    
    logger = logging.getLogger('ai')
    
    @staticmethod
    def is_valid_multiple_choices_activity(cleaned_data: dict) -> bool:
        """
        Validates the AI-generated multiple choice activity data against the expected structure
        from JsonSampleClassroomTestUtils.multiple_choice_sample()
        
        Expected structure:
        {
            "instruction": "string",
            "index": int,
            "data": [
                {
                    "index": int,
                    "jsonData": {
                        "question": "string",
                        "answers": ["string", ...],
                        "correctAnswer": "string"
                    },
                    "correctIndex": int
                }
            ]
        }
        """
        try:
            # Check top-level required fields
            if not isinstance(cleaned_data, dict):
                ClassroomTestActivityValidator.logger.error("cleaned_data is not a dictionary")
                return False
            
            required_fields = ['instruction', 'index', 'data']
            for field in required_fields:
                if field not in cleaned_data:
                    ClassroomTestActivityValidator.logger.error(f"Missing required field: {field}")
                    return False
            
            # Validate instruction
            if not isinstance(cleaned_data['instruction'], str) or not cleaned_data['instruction'].strip():
                ClassroomTestActivityValidator.logger.error("instruction must be a non-empty string")
                return False
            
            # Validate index
            if not isinstance(cleaned_data['index'], int):
                ClassroomTestActivityValidator.logger.error("index must be an integer")
                return False
            
            # Validate data array
            if not isinstance(cleaned_data['data'], list) or len(cleaned_data['data']) == 0:
                ClassroomTestActivityValidator.logger.error("data must be a non-empty list")
                return False
            
            # Validate each item in data array
            for i, item in enumerate(cleaned_data['data']):
                if not isinstance(item, dict):
                    ClassroomTestActivityValidator.logger.error(f"data[{i}] must be a dictionary")
                    return False
                
                # Check required fields in each data item
                item_required_fields = ['index', 'jsonData', 'correctIndex']
                for field in item_required_fields:
                    if field not in item:
                        ClassroomTestActivityValidator.logger.error(f"data[{i}] missing required field: {field}")
                        return False
                
                # Validate index
                if not isinstance(item['index'], int):
                    ClassroomTestActivityValidator.logger.error(f"data[{i}].index must be an integer")
                    return False
                
                # Validate correctIndex
                if not isinstance(item['correctIndex'], int):
                    ClassroomTestActivityValidator.logger.error(f"data[{i}].correctIndex must be an integer")
                    return False
                
                # Validate jsonData
                json_data = item['jsonData']
                if not isinstance(json_data, dict):
                    ClassroomTestActivityValidator.logger.error(f"data[{i}].jsonData must be a dictionary")
                    return False
                
                json_data_required = ['question', 'answers', 'correctAnswer']
                for field in json_data_required:
                    if field not in json_data:
                        ClassroomTestActivityValidator.logger.error(f"data[{i}].jsonData missing required field: {field}")
                        return False
                
                # Validate question
                if not isinstance(json_data['question'], str) or not json_data['question'].strip():
                    ClassroomTestActivityValidator.logger.error(f"data[{i}].jsonData.question must be a non-empty string")
                    return False
                
                # Validate answers
                if not isinstance(json_data['answers'], list) or len(json_data['answers']) < 2:
                    ClassroomTestActivityValidator.logger.error(f"data[{i}].jsonData.answers must be a list with at least 2 items")
                    return False
                
                for j, answer in enumerate(json_data['answers']):
                    if not isinstance(answer, str) or not answer.strip():
                        ClassroomTestActivityValidator.logger.error(f"data[{i}].jsonData.answers[{j}] must be a non-empty string")
                        return False
                
                # Validate correctAnswer
                if not isinstance(json_data['correctAnswer'], str) or not json_data['correctAnswer'].strip():
                    ClassroomTestActivityValidator.logger.error(f"data[{i}].jsonData.correctAnswer must be a non-empty string")
                    return False
                
                # Validate that correctAnswer exists in answers list
                if json_data['correctAnswer'] not in json_data['answers']:
                    ClassroomTestActivityValidator.logger.error(f"data[{i}].jsonData.correctAnswer must be one of the answers")
                    return False
                
                # Validate that correctIndex matches the position of correctAnswer in answers
                expected_correct_index = json_data['answers'].index(json_data['correctAnswer'])
                if item['correctIndex'] != expected_correct_index:
                    ClassroomTestActivityValidator.logger.error(f"data[{i}].correctIndex ({item['correctIndex']}) doesn't match position of correctAnswer ({expected_correct_index})")
                    return False
            
            return True
            
        except Exception as e:
            ExceptionUtils.log_exception(e)
            ClassroomTestActivityValidator.logger.error(f"Validation error: {str(e)}")
            return False
    
    @staticmethod
    def is_valid_reading_comprehension_activity(cleaned_data: dict) -> bool:
        """
        Validates the AI-generated reading comprehension activity data against the expected structure
        from JsonSampleClassroomTestUtils.reading_comprehension_sample()
        
        Expected structure:
        {
            "instruction": "string",
            "readingPassage": "string",
            "index": int,
            "data": [
                {
                    "index": int,
                    "jsonData": {
                        "question": "string",
                        "answers": ["string", ...],
                        "correctAnswer": "string"
                    },
                    "correctIndex": int
                }
            ]
        }
        """
        try:
            # Check top-level required fields
            if not isinstance(cleaned_data, dict):
                ClassroomTestActivityValidator.logger.error("cleaned_data is not a dictionary")
                return False
            
            required_fields = ['instruction', 'readingPassage', 'index', 'data']
            for field in required_fields:
                if field not in cleaned_data:
                    ClassroomTestActivityValidator.logger.error(f"Missing required field: {field}")
                    return False
            
            # Validate instruction
            if not isinstance(cleaned_data['instruction'], str) or not cleaned_data['instruction'].strip():
                ClassroomTestActivityValidator.logger.error("instruction must be a non-empty string")
                return False
            
            # Validate readingPassage
            if not isinstance(cleaned_data['readingPassage'], str) or not cleaned_data['readingPassage'].strip():
                ClassroomTestActivityValidator.logger.error("readingPassage must be a non-empty string")
                return False
            
            # Validate index
            if not isinstance(cleaned_data['index'], int):
                ClassroomTestActivityValidator.logger.error("index must be an integer")
                return False
            
            # Validate data array
            if not isinstance(cleaned_data['data'], list) or len(cleaned_data['data']) == 0:
                ClassroomTestActivityValidator.logger.error("data must be a non-empty list")
                return False
            
            # Validate each item in data array
            for i, item in enumerate(cleaned_data['data']):
                if not isinstance(item, dict):
                    ClassroomTestActivityValidator.logger.error(f"data[{i}] must be a dictionary")
                    return False
                
                # Check required fields in each data item
                item_required_fields = ['index', 'jsonData', 'correctIndex']
                for field in item_required_fields:
                    if field not in item:
                        ClassroomTestActivityValidator.logger.error(f"data[{i}] missing required field: {field}")
                        return False
                
                # Validate index
                if not isinstance(item['index'], int):
                    ClassroomTestActivityValidator.logger.error(f"data[{i}].index must be an integer")
                    return False
                
                # Validate correctIndex
                if not isinstance(item['correctIndex'], int):
                    ClassroomTestActivityValidator.logger.error(f"data[{i}].correctIndex must be an integer")
                    return False
                
                # Validate jsonData
                json_data = item['jsonData']
                if not isinstance(json_data, dict):
                    ClassroomTestActivityValidator.logger.error(f"data[{i}].jsonData must be a dictionary")
                    return False
                
                json_data_required = ['question', 'answers', 'correctAnswer']
                for field in json_data_required:
                    if field not in json_data:
                        ClassroomTestActivityValidator.logger.error(f"data[{i}].jsonData missing required field: {field}")
                        return False
                
                # Validate question
                if not isinstance(json_data['question'], str) or not json_data['question'].strip():
                    ClassroomTestActivityValidator.logger.error(f"data[{i}].jsonData.question must be a non-empty string")
                    return False
                
                # Validate answers
                if not isinstance(json_data['answers'], list) or len(json_data['answers']) < 2:
                    ClassroomTestActivityValidator.logger.error(f"data[{i}].jsonData.answers must be a list with at least 2 items")
                    return False
                
                for j, answer in enumerate(json_data['answers']):
                    if not isinstance(answer, str) or not answer.strip():
                        ClassroomTestActivityValidator.logger.error(f"data[{i}].jsonData.answers[{j}] must be a non-empty string")
                        return False
                
                # Validate correctAnswer
                if not isinstance(json_data['correctAnswer'], str) or not json_data['correctAnswer'].strip():
                    ClassroomTestActivityValidator.logger.error(f"data[{i}].jsonData.correctAnswer must be a non-empty string")
                    return False
                
                # Validate that correctAnswer exists in answers list
                if json_data['correctAnswer'] not in json_data['answers']:
                    ClassroomTestActivityValidator.logger.error(f"data[{i}].jsonData.correctAnswer must be one of the answers")
                    return False
                
                # Validate that correctIndex matches the position of correctAnswer in answers
                expected_correct_index = json_data['answers'].index(json_data['correctAnswer'])
                if item['correctIndex'] != expected_correct_index:
                    ClassroomTestActivityValidator.logger.error(f"data[{i}].correctIndex ({item['correctIndex']}) doesn't match position of correctAnswer ({expected_correct_index})")
                    return False
            
            return True
            
        except Exception as e:
            ExceptionUtils.log_exception(e)
            ClassroomTestActivityValidator.logger.error(f"Validation error: {str(e)}")
            return False
    
    @staticmethod
    def is_valid_sentence_listening_comprehension_activity(cleaned_data: dict) -> bool:
        """
        Validates the AI-generated sentence listening comprehension activity data against the expected structure
        from JsonSampleClassroomTestUtils.sentence_listening_comprehension_sample()
        
        Expected structure:
        {
            "instruction": "string",
            "index": int,
            "data": [
                {
                    "index": int,
                    "jsonData": {
                        "question": "string",
                        "answers": ["string", ...],
                        "correctAnswer": "string",
                        "mediaData": {}
                    },
                    "correctIndex": int
                }
            ]
        }
        """
        try:
            # Check top-level required fields
            if not isinstance(cleaned_data, dict):
                ClassroomTestActivityValidator.logger.error("cleaned_data is not a dictionary")
                return False
            
            required_fields = ['instruction', 'index', 'data']
            for field in required_fields:
                if field not in cleaned_data:
                    ClassroomTestActivityValidator.logger.error(f"Missing required field: {field}")
                    return False
            
            # Validate instruction
            if not isinstance(cleaned_data['instruction'], str) or not cleaned_data['instruction'].strip():
                ClassroomTestActivityValidator.logger.error("instruction must be a non-empty string")
                return False
            
            # Validate index
            if not isinstance(cleaned_data['index'], int):
                ClassroomTestActivityValidator.logger.error("index must be an integer")
                return False
            
            # Validate data array
            if not isinstance(cleaned_data['data'], list) or len(cleaned_data['data']) == 0:
                ClassroomTestActivityValidator.logger.error("data must be a non-empty list")
                return False
            
            # Validate each item in data array
            for i, item in enumerate(cleaned_data['data']):
                if not isinstance(item, dict):
                    ClassroomTestActivityValidator.logger.error(f"data[{i}] must be a dictionary")
                    return False
                
                # Check required fields in each data item
                item_required_fields = ['index', 'jsonData', 'correctIndex']
                for field in item_required_fields:
                    if field not in item:
                        ClassroomTestActivityValidator.logger.error(f"data[{i}] missing required field: {field}")
                        return False
                
                # Validate index
                if not isinstance(item['index'], int):
                    ClassroomTestActivityValidator.logger.error(f"data[{i}].index must be an integer")
                    return False
                
                # Validate correctIndex
                if not isinstance(item['correctIndex'], int):
                    ClassroomTestActivityValidator.logger.error(f"data[{i}].correctIndex must be an integer")
                    return False
                
                # Validate jsonData
                json_data = item['jsonData']
                if not isinstance(json_data, dict):
                    ClassroomTestActivityValidator.logger.error(f"data[{i}].jsonData must be a dictionary")
                    return False
                
                json_data_required = ['question', 'answers', 'correctAnswer', 'mediaData']
                for field in json_data_required:
                    if field not in json_data:
                        ClassroomTestActivityValidator.logger.error(f"data[{i}].jsonData missing required field: {field}")
                        return False
                
                # Validate question
                if not isinstance(json_data['question'], str) or not json_data['question'].strip():
                    ClassroomTestActivityValidator.logger.error(f"data[{i}].jsonData.question must be a non-empty string")
                    return False
                
                # Validate answers
                if not isinstance(json_data['answers'], list) or len(json_data['answers']) < 2:
                    ClassroomTestActivityValidator.logger.error(f"data[{i}].jsonData.answers must be a list with at least 2 items")
                    return False
                
                for j, answer in enumerate(json_data['answers']):
                    if not isinstance(answer, str) or not answer.strip():
                        ClassroomTestActivityValidator.logger.error(f"data[{i}].jsonData.answers[{j}] must be a non-empty string")
                        return False
                
                # Validate correctAnswer
                if not isinstance(json_data['correctAnswer'], str) or not json_data['correctAnswer'].strip():
                    ClassroomTestActivityValidator.logger.error(f"data[{i}].jsonData.correctAnswer must be a non-empty string")
                    return False
                
                # Validate that correctAnswer exists in answers list
                if json_data['correctAnswer'] not in json_data['answers']:
                    ClassroomTestActivityValidator.logger.error(f"data[{i}].jsonData.correctAnswer must be one of the answers")
                    return False
                
                # Validate that correctIndex matches the position of correctAnswer in answers
                expected_correct_index = json_data['answers'].index(json_data['correctAnswer'])
                if item['correctIndex'] != expected_correct_index:
                    ClassroomTestActivityValidator.logger.error(f"data[{i}].correctIndex ({item['correctIndex']}) doesn't match position of correctAnswer ({expected_correct_index})")
                    return False
                
                # Validate mediaData (must be a dict, can be empty)
                if not isinstance(json_data['mediaData'], dict):
                    ClassroomTestActivityValidator.logger.error(f"data[{i}].jsonData.mediaData must be a dictionary")
                    return False
            
            return True
            
        except Exception as e:
            ExceptionUtils.log_exception(e)
            ClassroomTestActivityValidator.logger.error(f"Validation error: {str(e)}")
            return False
    
    @staticmethod
    def is_valid_written_short_answer_activity(cleaned_data: dict) -> bool:
        """
        Validates the AI-generated written short answer activity data against the expected structure
        from JsonSampleClassroomTestUtils.written_short_answer_sample()
        
        Expected structure:
        {
            "instruction": "string",
            "index": int,
            "data": [
                {
                    "index": int,
                    "jsonData": {
                        "question": "string",
                        "mediaData": {}
                    },
                    "correctIndex": int
                }
            ]
        }
        """
        try:
            # Check top-level required fields
            if not isinstance(cleaned_data, dict):
                ClassroomTestActivityValidator.logger.error("cleaned_data is not a dictionary")
                return False
            
            required_fields = ['instruction', 'index', 'data']
            for field in required_fields:
                if field not in cleaned_data:
                    ClassroomTestActivityValidator.logger.error(f"Missing required field: {field}")
                    return False
            
            # Validate instruction
            if not isinstance(cleaned_data['instruction'], str) or not cleaned_data['instruction'].strip():
                ClassroomTestActivityValidator.logger.error("instruction must be a non-empty string")
                return False
            
            # Validate index
            if not isinstance(cleaned_data['index'], int):
                ClassroomTestActivityValidator.logger.error("index must be an integer")
                return False
            
            # Validate data array
            if not isinstance(cleaned_data['data'], list) or len(cleaned_data['data']) == 0:
                ClassroomTestActivityValidator.logger.error("data must be a non-empty list")
                return False
            
            # Validate each item in data array
            for i, item in enumerate(cleaned_data['data']):
                if not isinstance(item, dict):
                    ClassroomTestActivityValidator.logger.error(f"data[{i}] must be a dictionary")
                    return False
                
                # Check required fields in each data item
                item_required_fields = ['index', 'jsonData', 'correctIndex']
                for field in item_required_fields:
                    if field not in item:
                        ClassroomTestActivityValidator.logger.error(f"data[{i}] missing required field: {field}")
                        return False
                
                # Validate index
                if not isinstance(item['index'], int):
                    ClassroomTestActivityValidator.logger.error(f"data[{i}].index must be an integer")
                    return False
                
                # Validate correctIndex
                if not isinstance(item['correctIndex'], int):
                    ClassroomTestActivityValidator.logger.error(f"data[{i}].correctIndex must be an integer")
                    return False
                
                # Validate jsonData
                json_data = item['jsonData']
                if not isinstance(json_data, dict):
                    ClassroomTestActivityValidator.logger.error(f"data[{i}].jsonData must be a dictionary")
                    return False
                
                json_data_required = ['question', 'mediaData']
                for field in json_data_required:
                    if field not in json_data:
                        ClassroomTestActivityValidator.logger.error(f"data[{i}].jsonData missing required field: {field}")
                        return False
                
                # Validate question
                if not isinstance(json_data['question'], str) or not json_data['question'].strip():
                    ClassroomTestActivityValidator.logger.error(f"data[{i}].jsonData.question must be a non-empty string")
                    return False
                
                # Validate mediaData (must be a dict, can be empty)
                if not isinstance(json_data['mediaData'], dict):
                    ClassroomTestActivityValidator.logger.error(f"data[{i}].jsonData.mediaData must be a dictionary")
                    return False
            
            return True
            
        except Exception as e:
            ExceptionUtils.log_exception(e)
            ClassroomTestActivityValidator.logger.error(f"Validation error: {str(e)}")
            return False


    @staticmethod
    def is_valid_matching_terminology_activity(cleaned_data: dict) -> bool:
        """
        Validates the AI-generated matching terminology activity data against the expected structure
        from JsonSampleClassroomTestUtils.matching_terminology_sample()
        
        Expected structure:
        {
            "instruction": "string",
            "index": int,
            "data": [
                {
                    "index": int,
                    "jsonData": {
                        "prompts": [{"prompt": "string", "code": "string"}, ...],
                        "answers": [{"option": "string", "code": "string"}, ...]
                    },
                }
            ]
        }
        """
        try:
            # Check top-level required fields
            if not isinstance(cleaned_data, dict):
                ClassroomTestActivityValidator.logger.error("cleaned_data is not a dictionary")
                return False
            
            required_fields = ['instruction', 'index', 'data']
            for field in required_fields:
                if field not in cleaned_data:
                    ClassroomTestActivityValidator.logger.error(f"Missing required field: {field}")
                    return False
            
            # Validate instruction
            if not isinstance(cleaned_data['instruction'], str) or not cleaned_data['instruction'].strip():
                ClassroomTestActivityValidator.logger.error("instruction must be a non-empty string")
                return False
            
            # Validate index
            if not isinstance(cleaned_data['index'], int):
                ClassroomTestActivityValidator.logger.error("index must be an integer")
                return False
            
            # Validate data array
            if not isinstance(cleaned_data['data'], list) or len(cleaned_data['data']) == 0:
                ClassroomTestActivityValidator.logger.error("data must be a non-empty list")
                return False
            
            # Validate each item in data array
            for i, item in enumerate(cleaned_data['data']):
                if not isinstance(item, dict):
                    ClassroomTestActivityValidator.logger.error(f"data[{i}] must be a dictionary")
                    return False
                
                # Check required fields in each data item
                item_required_fields = ['index', 'jsonData']
                for field in item_required_fields:
                    if field not in item:
                        ClassroomTestActivityValidator.logger.error(f"data[{i}] missing required field: {field}")
                        return False
                
                # Validate index
                if not isinstance(item['index'], int):
                    ClassroomTestActivityValidator.logger.error(f"data[{i}].index must be an integer")
                    return False
            
                
                # Validate jsonData
                json_data = item['jsonData']
                if not isinstance(json_data, dict):
                    ClassroomTestActivityValidator.logger.error(f"data[{i}].jsonData must be a dictionary")
                    return False
                
                json_data_required = ['prompts', 'answers']
                for field in json_data_required:
                    if field not in json_data:
                        ClassroomTestActivityValidator.logger.error(f"data[{i}].jsonData missing required field: {field}")
                        return False
                
                # Validate prompts array
                prompts = json_data['prompts']
                if not isinstance(prompts, list) or len(prompts) == 0:
                    ClassroomTestActivityValidator.logger.error(f"data[{i}].jsonData.prompts must be a non-empty list")
                    return False
                
                for j, prompt in enumerate(prompts):
                    if not isinstance(prompt, dict):
                        ClassroomTestActivityValidator.logger.error(f"data[{i}].jsonData.prompts[{j}] must be a dictionary")
                        return False
                    
                    prompt_required_fields = ['prompt', 'code']
                    for field in prompt_required_fields:
                        if field not in prompt:
                            ClassroomTestActivityValidator.logger.error(f"data[{i}].jsonData.prompts[{j}] missing required field: {field}")
                            return False
                    
                    # Validate prompt text
                    if not isinstance(prompt['prompt'], str) or not prompt['prompt'].strip():
                        ClassroomTestActivityValidator.logger.error(f"data[{i}].jsonData.prompts[{j}].prompt must be a non-empty string")
                        return False
                    
                    # Validate prompt code
                    if not isinstance(prompt['code'], str) or not prompt['code'].strip():
                        ClassroomTestActivityValidator.logger.error(f"data[{i}].jsonData.prompts[{j}].code must be a non-empty string")
                        return False
                
                # Validate answers array
                answers = json_data['answers']
                if not isinstance(answers, list) or len(answers) == 0:
                    ClassroomTestActivityValidator.logger.error(f"data[{i}].jsonData.answers must be a non-empty list")
                    return False
                
                for j, answer in enumerate(answers):
                    if not isinstance(answer, dict):
                        ClassroomTestActivityValidator.logger.error(f"data[{i}].jsonData.answers[{j}] must be a dictionary")
                        return False
                    
                    answer_required_fields = ['option', 'code']
                    for field in answer_required_fields:
                        if field not in answer:
                            ClassroomTestActivityValidator.logger.error(f"data[{i}].jsonData.answers[{j}] missing required field: {field}")
                            return False
                    
                    # Validate option text
                    if not isinstance(answer['option'], str) or not answer['option'].strip():
                        ClassroomTestActivityValidator.logger.error(f"data[{i}].jsonData.answers[{j}].option must be a non-empty string")
                        return False
                    
                    # Validate answer code
                    if not isinstance(answer['code'], str) or not answer['code'].strip():
                        ClassroomTestActivityValidator.logger.error(f"data[{i}].jsonData.answers[{j}].code must be a non-empty string")
                        return False
                
                # Validate that prompts and answers have matching codes
                prompt_codes = {prompt['code'] for prompt in prompts}
                answer_codes = {answer['code'] for answer in answers}
                
                if prompt_codes != answer_codes:
                    ClassroomTestActivityValidator.logger.error(f"data[{i}].jsonData prompts and answers must have matching codes")
                    return False

            
            return True
            
        except Exception as e:
            ExceptionUtils.log_exception(e)
            ClassroomTestActivityValidator.logger.error(f"Validation error: {str(e)}")
            return False

