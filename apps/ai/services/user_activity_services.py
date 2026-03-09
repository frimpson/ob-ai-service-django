from apps.ai.constants.enums import Usage, AiProvider
from apps.ai.api.ai_services.ai_management_services import AiManagementServices
from apps.ai.api.dtos.request_data_dto import RequestDataDto
from apps.ai.prompts.prompt_utils_user_activities import PromptUtilsUserActivities
from apps.ai.utils.debug_utils import DebugUtils
from apps.ai.utils.exception_utils import ExceptionUtils
from utils.json_utils import JsonUtils
from jsonschema import validate
import json
import ast


class UserActivityServices:
    _RETRY_TEMPERATURES = [0.3, 0.4, 0.6]

    def get_writing_topic(self, request_dto: RequestDataDto):
        system_prompt = "You are an expert in second language teaching"
        prompt = PromptUtilsUserActivities.build_prompt_writing_topic(request_dto)
        return self._create_writing_topic(request_dto, system_prompt, prompt)


    def evaluate_writing(self, request_dto: RequestDataDto):
        system_prompt = PromptUtilsUserActivities.build_system_prompt_evaluate_writing(request_dto)
        prompt = PromptUtilsUserActivities.build_prompt_evaluate_writing(request_dto)
        return self._evaluate_writing_attempt(request_dto, system_prompt, prompt)
    
    
    def evaluate_spoken_answer(self, request_dto: RequestDataDto):
        try:
            
            system_prompt_transciption = "You are an expert in transliteration and punctuation"
            prompt_transcription_correction = PromptUtilsUserActivities.build_prompt_clean_transcription(request_dto)
            cleaned_transcription = self._clean_transcription_attempt(request_dto, system_prompt_transciption, prompt_transcription_correction)
            DebugUtils.log_on_demand('cleaned_transcription', cleaned_transcription, toggle=False)
            
            system_prompt_spoken_answer = "You are an expert in second language teaching"
            prompt_spoken_answer = PromptUtilsUserActivities.build_prompt_spoken_answer(request_dto, cleaned_transcription.get('correctTranscription', ''))
            data = self._evaluate_spoken_answer_attempt(request_dto, system_prompt_spoken_answer, prompt_spoken_answer)
            request_dto.data = {'outputs': data, 'status': 'succeeded'}
            return request_dto.__to_dict__()
    
        
        except Exception as e:
            ExceptionUtils.log_exception(e)
            request_dto.data = {'outputs': {}, 'statuse': 'failed', 'error': str(e)}
            return request_dto.__to_dict__()
        
    def evaluate_spoken_expected_answer(self, request_dto: RequestDataDto):
        try:
            
            system_prompt_transciption = "You are an expert in transliteration and punctuation"
            prompt_transcription_correction = PromptUtilsUserActivities.build_prompt_clean_transcription(request_dto)
            cleaned_transcription = self._clean_transcription_attempt(request_dto, system_prompt_transciption, prompt_transcription_correction)
            DebugUtils.log_on_demand('cleaned_transcription', cleaned_transcription, toggle=False)
            
            system_prompt_spoken_answer = "You are an expert in second language teaching"
            prompt_spoken_expected_answer = PromptUtilsUserActivities.build_prompt_spoken_expected_answer(request_dto, cleaned_transcription.get('correctTranscription', ''))
            data = self._evaluate_spoken_answer_attempt(request_dto, system_prompt_spoken_answer, prompt_spoken_expected_answer)
            request_dto.data = {'outputs': data, 'status': 'succeeded'}
            return request_dto.__to_dict__()
    
        
        except Exception as e:
            ExceptionUtils.log_exception(e)
            request_dto.data = {'outputs': {}, 'statuse': 'failed', 'error': str(e)}
            return request_dto.__to_dict__()
    

    def evaluate_speaking(self, request_dto: RequestDataDto):
        if request_dto.course_data.get('usage') == Usage.SKILLS_COURSE.value:
            system_prompt = PromptUtilsUserActivities.build_system_prompt_evaluate_speaking_skills(request_dto)
            prompt = PromptUtilsUserActivities.build_prompt_evaluate_speaking_skills(request_dto)
        else:
            system_prompt = PromptUtilsUserActivities.build_system_prompt_evaluate_speaking(request_dto)
            prompt = PromptUtilsUserActivities.build_prompt_evaluate_speaking(request_dto)
        return self._evaluate_speaking_attempt(request_dto, system_prompt, prompt)
    
    def speaking_analyzer(self, request_dto: RequestDataDto):
        
        system_prompt = "You are an expert in second language teaching"
        prompt = PromptUtilsUserActivities.build_prompt_speaking_analyzer(request_dto)

        return self._speaking_analyzer_attempt(request_dto, system_prompt, prompt)
    
    def _speaking_analyzer_attempt(self, request_dto: RequestDataDto, system_prompt: str, prompt: str, attempts: int = 0):
        try:
            chat_service = AiManagementServices()
            temperature = self._RETRY_TEMPERATURES[attempts] if attempts < len(self._RETRY_TEMPERATURES) else 0.6
            run_result = chat_service.single_exchange(prompt, system_prompt, aiProvider=AiProvider.GROQ, temperature=temperature)

            if run_result is None:
                DebugUtils.logger.error(f"_speaking_analyzer_attempt received empty response on attempt {attempts}")
                return None

            DebugUtils.log_on_demand('_speaking_analyzer_attempt raw', run_result, toggle=False)
            cleaned_data = JsonUtils.clean_return_ai_data(run_result)
            DebugUtils.log_on_demand('_speaking_analyzer_attempt cleaned', cleaned_data, toggle=False)

            if self.is_speaking_analyzer_valid(cleaned_data):
                DebugUtils.log_on_demand('_speaking_analyzer_attempt', 'confirmed valid', toggle=False)
                return cleaned_data

            DebugUtils.logger.error(f"_speaking_analyzer_attempt invalid data on attempt {attempts}: {cleaned_data}")
            if attempts < 2:
                return self._speaking_analyzer_attempt(request_dto, system_prompt, prompt, attempts + 1)
            return None

        except Exception as e:
            ExceptionUtils.log_exception(e)
            if attempts < 2:
                return self._speaking_analyzer_attempt(request_dto, system_prompt, prompt, attempts + 1)
            return None
        
    def _evaluate_spoken_answer_attempt(self, request_dto: RequestDataDto, system_prompt: str, prompt: str, attempts: int = 0):
        try:
            chat_service = AiManagementServices()
            temperature = self._RETRY_TEMPERATURES[attempts] if attempts < len(self._RETRY_TEMPERATURES) else 0.6
            run_result = chat_service.single_exchange(prompt, system_prompt, aiProvider=AiProvider.GROQ, temperature=temperature)

            if run_result is None:
                DebugUtils.logger.error(f"_evaluate_spoken_answer_attempt received empty response on attempt {attempts}")
                return None

            DebugUtils.log_on_demand('_evaluate_spoken_answer_attempt raw', run_result, toggle=False)
            cleaned_data = JsonUtils.clean_return_ai_data(run_result)
            DebugUtils.log_on_demand('_evaluate_spoken_answer_attempt cleaned', cleaned_data, toggle=False)

            if self.is_spoken_answer_valid(cleaned_data):
                DebugUtils.log_on_demand('_evaluate_spoken_answer_attempt', 'confirmed valid', toggle=False)
                return cleaned_data

            DebugUtils.logger.error(f"_evaluate_spoken_answer_attempt invalid data on attempt {attempts}: {cleaned_data}")
            if attempts < 2:
                return self._evaluate_spoken_answer_attempt(request_dto, system_prompt, prompt, attempts + 1)
            return None

        except Exception as e:
            ExceptionUtils.log_exception(e)
            if attempts < 2:
                return self._evaluate_spoken_answer_attempt(request_dto, system_prompt, prompt, attempts + 1)
            return None
        
    def _clean_transcription_attempt(self, request_dto: RequestDataDto, system_prompt: str, prompt: str, attempts: int = 0):
        try:
            chat_service = AiManagementServices()
            temperature = self._RETRY_TEMPERATURES[attempts] if attempts < len(self._RETRY_TEMPERATURES) else 0.6
            run_result = chat_service.single_exchange(prompt, system_prompt, aiProvider=AiProvider.GROQ, temperature=temperature)

            if run_result is None:
                DebugUtils.logger.error(f"_clean_transcription_attempt received empty response on attempt {attempts}")
                return None

            DebugUtils.log_on_demand('_clean_transcription_attempt raw', run_result, toggle=False)
            cleaned_data = JsonUtils.clean_return_ai_data(run_result)
            DebugUtils.log_on_demand('_clean_transcription_attempt cleaned', cleaned_data, toggle=False)

            if self.is_cleaned_transcription_valid(cleaned_data):
                DebugUtils.log_on_demand('_clean_transcription_attempt', 'confirmed valid', toggle=False)
                return cleaned_data

            DebugUtils.logger.error(f"_clean_transcription_attempt invalid data on attempt {attempts}: {cleaned_data}")
            if attempts < 2:
                return self._clean_transcription_attempt(request_dto, system_prompt, prompt, attempts + 1)
            return None

        except Exception as e:
            ExceptionUtils.log_exception(e)
            if attempts < 2:
                return self._clean_transcription_attempt(request_dto, system_prompt, prompt, attempts + 1)
            return None

    def _evaluate_speaking_attempt(self, request_dto: RequestDataDto, system_prompt: str, prompt: str, attempts: int = 0):
        try:
            chat_service = AiManagementServices()
            run_result = chat_service.single_exchange(prompt, system_prompt)

            if run_result is None:
                DebugUtils.logger.error(f"_evaluate_speaking_attempt received empty response on attempt {attempts}")
                return None

            DebugUtils.log_on_demand('_evaluate_speaking_attempt raw', run_result, toggle=False)
            cleaned_data = JsonUtils.clean_return_ai_data(run_result)
            DebugUtils.log_on_demand('_evaluate_speaking_attempt cleaned', cleaned_data, toggle=False)

            if self.is_speaking_evaluation_valid(cleaned_data):
                DebugUtils.log_on_demand('_evaluate_speaking_attempt', 'confirmed valid', toggle=False)
                return cleaned_data

            DebugUtils.logger.error(f"_evaluate_speaking_attempt invalid data on attempt {attempts}: {cleaned_data}")
            if attempts < 2:
                return self._evaluate_speaking_attempt(request_dto, system_prompt, prompt, attempts + 1)
            return None

        except Exception as e:
            ExceptionUtils.log_exception(e)
            if attempts < 2:
                return self._evaluate_speaking_attempt(request_dto, system_prompt, prompt, attempts + 1)
            return None
        
    def _create_writing_topic(self, request_dto: RequestDataDto, system_prompt: str, prompt: str, attempts: int = 0):
        try:
            chat_service = AiManagementServices()
            run_result = chat_service.single_exchange(prompt, system_prompt)

            if run_result is None:
                DebugUtils.logger.error(f"_create_writing_topic received empty response on attempt {attempts}")
                return None

            DebugUtils.log_on_demand('_create_writing_topic raw', run_result, toggle=False)
            cleaned_data = JsonUtils.clean_return_ai_data(run_result)
            DebugUtils.log_on_demand('_create_writing_topic cleaned', cleaned_data, toggle=False)

            if self.is_writing_topic_valid(cleaned_data):
                DebugUtils.log_on_demand('_create_writing_topic', 'confirmed valid', toggle=False)
                return cleaned_data

            DebugUtils.logger.error(f"_create_writing_topic invalid data on attempt {attempts}: {cleaned_data}")
            if attempts < 2:
                return self._create_writing_topic(request_dto, system_prompt, prompt, attempts + 1)
            return None

        except Exception as e:
            ExceptionUtils.log_exception(e)
            if attempts < 2:
                return self._create_writing_topic(request_dto, system_prompt, prompt, attempts + 1)
            return None
        
        
    def _evaluate_writing_attempt(self, request_dto: RequestDataDto, system_prompt: str, prompt: str, attempts: int = 0):
        try:
            chat_service = AiManagementServices()
            run_result = chat_service.single_exchange(prompt, system_prompt)

            if run_result is None:
                DebugUtils.logger.error(f"evaluate_writing received empty response on attempt {attempts}")
                return None

            DebugUtils.log_on_demand('evaluate_writing raw', run_result, toggle=False)
            cleaned_data = JsonUtils.clean_return_ai_data(run_result)
            DebugUtils.log_on_demand('evaluate_writing cleaned', cleaned_data, toggle=False)

            if self.is_writing_advisor_valid(cleaned_data):
                DebugUtils.log_on_demand('evaluate_writing', 'confirmed valid', toggle=False)
                return cleaned_data

            DebugUtils.logger.error(f"evaluate_writing invalid data on attempt {attempts}: {cleaned_data}")
            if attempts < 2:
                return self._evaluate_writing_attempt(request_dto, system_prompt, prompt, attempts + 1)
            return None

        except Exception as e:
            ExceptionUtils.log_exception(e)
            if attempts < 2:
                return self._evaluate_writing_attempt(request_dto, system_prompt, prompt, attempts + 1)
            return None

    def _clean_response(self, data):
        try:
            if isinstance(data, dict):
                data_str = str(data)
            else:
                data_str = data
            cleaned_dict = ast.literal_eval(data_str)
            cleaned_json = json.loads(json.dumps(cleaned_dict))
            return cleaned_json
        except Exception:
            return data

    def is_writing_advisor_valid(self, response: dict) -> bool:
        schema = {
            "type": "object",
            "properties": {
                "topic": {"type": "string"},
                "errors": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "type": {"type": "string"},
                            "description": {"type": "string"},
                            "explanation": {"type": "string"},
                            "solution": {"type": "string"},
                            "highlight": {"type": "string"}
                        },
                        "required": ["type", "description", "explanation", "solution", "highlight"]
                    }
                },
                "improvements": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "type": {"type": "string"},
                            "description": {"type": "string"},
                            "explanation": {"type": "string"},
                            "solution": {"type": "string"},
                            "highlight": {"type": "string"}
                        },
                        "required": ["type", "description", "explanation", "solution", "highlight"]
                    }
                },
                "feedbacks": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "type": {"type": "string"},
                            "description": {"type": "string"},
                            "explanation": {"type": "string"},
                            "solution": {"type": "string"},
                            "grade": {"type": "string"}
                        },
                        "required": ["type", "description", "explanation", "solution", "grade"]
                    }
                },
                "overall": {
                    "type": "object",
                    "properties": {
                        "feedback": {"type": "string"},
                        "grade": {"type": "string"}
                    },
                    "required": ["feedback", "grade"]
                }
            },
            "required": ["topic", "errors", "improvements", "feedbacks", "overall"]
        }

        try:
            cleaned = self._clean_response(response)
            validate(instance=cleaned, schema=schema)
            return True
        except Exception as e:
            ExceptionUtils.log_error_message(f"Writing advisor validation failed: {response}")
            ExceptionUtils.log_exception(e)
            return False

    def is_writing_topic_valid(self, response: dict) -> bool:
        schema = {
            "type": "object",
            "properties": {
                "topic": {"type": "string"},
                "vocabularies": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "value": {"type": "string"},
                            "explanation": {"type": "string"}
                        },
                        "required": ["value", "explanation"]
                    }
                },
                "phrases": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "value": {"type": "string"},
                            "explanation": {"type": "string"}
                        },
                        "required": ["value", "explanation"]
                    }
                }
            },
            "required": ["topic", "vocabularies", "phrases"]
        }

        try:
            cleaned = self._clean_response(response)
            validate(instance=cleaned, schema=schema)
            return True
        except Exception as e:
            ExceptionUtils.log_error_message(f"Writing topic validation failed: {response}")
            ExceptionUtils.log_exception(e)
            return False

    def is_speaking_evaluation_valid(self, response: dict) -> bool:
        schema = {
            "type": "object",
            "properties": {
                "topic": {"type": "string"},
                "fluencyAndCoherence": {
                    "type": "object",
                    "properties": {
                        "score": {"type": "number"},
                        "feedback": {"type": "string"}
                    },
                    "required": ["score", "feedback"]
                },
                "lexicalResource": {
                    "type": "object",
                    "properties": {
                        "score": {"type": "number"},
                        "feedback": {"type": "string"}
                    },
                    "required": ["score", "feedback"]
                },
                "accuracy": {
                    "type": "object",
                    "properties": {
                        "score": {"type": "number"},
                        "feedback": {"type": "string"}
                    },
                    "required": ["score", "feedback"]
                },
                "pronunciation": {
                    "type": "object",
                    "properties": {
                        "score": {"type": "number"},
                        "feedback": {"type": "string"}
                    },
                    "required": ["score", "feedback"]
                },
                "lengthRequirement": {
                    "type": "object",
                    "properties": {
                        "score": {"type": "number"},
                        "feedback": {"type": "string"}
                    },
                    "required": ["score", "feedback"]
                },
                "overall": {
                    "type": "object",
                    "properties": {
                        "score": {"type": "number"},
                        "feedback": {"type": "string"},
                        "areasForImprovement": {"type": "string"}
                    },
                    "required": ["score", "feedback", "areasForImprovement"]
                }
            },
            "required": ["topic", "fluencyAndCoherence", "lexicalResource", "accuracy", "pronunciation", "lengthRequirement", "overall"]
        }

        try:
            cleaned = self._clean_response(response)
            validate(instance=cleaned, schema=schema)
            return True
        except Exception as e:
            ExceptionUtils.log_error_message(f"Speaking evaluation validation failed: {response}")
            ExceptionUtils.log_exception(e)
            return False

    def is_spoken_answer_valid(self, response: dict) -> bool:
        """
        Validates that the provided data matches the spoken answer response format.
        
        Expected format:
        {
            "rating": integer,
            "translation": "string (can be empty)",
            "exemplar": "string (non-empty)",
            "exemplarTranslation": "string (can be empty)",
            "ratingRationale": "string (non-empty)",
            "userText": "string (non-empty)"
        }
        
        Args:
            response: The data to validate (dict or JSON string)
            
        Returns:
            bool: True if valid, False otherwise
        """
        try:
            # If response is a string, parse it as JSON
            if isinstance(response, str):
                response = json.loads(response)
            
            # Check that response is a dictionary
            if not isinstance(response, dict):
                return False
            
            # Required string fields that must be non-empty
            required_non_empty_fields = [
                "exemplar",
                "ratingRationale",
                "userText"
            ]
            
            # Required string fields that can be empty
            required_string_fields = [
                "translation",
                "exemplarTranslation"
            ]
            
            # Validate non-empty fields
            for field in required_non_empty_fields:
                if field not in response:
                    return False
                if not isinstance(response[field], str) or len(response[field]) == 0:
                    return False
            
            # Validate string fields (can be empty)
            for field in required_string_fields:
                if field not in response:
                    return False
                if not isinstance(response[field], str):
                    return False
            
            # Check rating is an integer
            if "rating" not in response:
                return False
            if not isinstance(response["rating"], int):
                return False
            
            return True
            
        except (json.JSONDecodeError, ValueError, TypeError):
            ExceptionUtils.log_error_message(f"Spoken answer validation failed: {response}")
            return False

    def is_cleaned_transcription_valid(self, response: dict) -> bool:
        """
        Validates that the provided data matches the cleaned transcription format.
        
        Expected format:
        {
            "originalUtterance": "string (non-empty)",
            "correctTranscription": "string (non-empty)"
        }
        
        Args:
            response: The data to validate (dict or JSON string)
            
        Returns:
            bool: True if valid, False otherwise
        """
        try:
            # If response is a string, parse it as JSON
            if isinstance(response, str):
                response = json.loads(response)
            
            # Check that response is a dictionary
            if not isinstance(response, dict):
                return False
            
            # Required string fields (non-empty)
            required_fields = [
                "originalUtterance",
                "correctTranscription"
            ]
            
            for field in required_fields:
                if field not in response:
                    return False
                if not isinstance(response[field], str) or len(response[field]) == 0:
                    return False
            
            return True
            
        except (json.JSONDecodeError, ValueError, TypeError):
            ExceptionUtils.log_error_message(f"Cleaned transcription validation failed: {response}")
            return False

    def is_speaking_analyzer_valid(self, response: dict) -> bool:
        """
        Validates that the provided data matches the speaking analyzer format.
        
        Expected format:
        {
            "studentUtterance": "string (non-empty)",
            "exemplarSentence": "string (non-empty)",
            "errors": [{"highlight": "string", "description": "string"}],
            "rating": integer
        }
        
        Args:
            response: The data to validate (dict or JSON string)
            
        Returns:
            bool: True if valid, False otherwise
        """
        try:
            # If response is a string, parse it as JSON
            if isinstance(response, str):
                response = json.loads(response)
            
            # Check that response is a dictionary
            if not isinstance(response, dict):
                return False
            
            # Required string fields (non-empty)
            required_string_fields = [
                "studentUtterance",
                "exemplarSentence"
            ]
            
            for field in required_string_fields:
                if field not in response:
                    return False
                if not isinstance(response[field], str) or len(response[field]) == 0:
                    return False
            
            # Check errors is a list of objects with required fields
            if "errors" not in response:
                return False
            if not isinstance(response["errors"], list):
                return False
            for error in response["errors"]:
                if not isinstance(error, dict):
                    return False
                if "highlight" not in error or "description" not in error:
                    return False
                if not isinstance(error["highlight"], str) or not isinstance(error["description"], str):
                    return False
            
            # Check rating is an integer
            if "rating" not in response:
                return False
            if not isinstance(response["rating"], int):
                return False
            
            return True
            
        except (json.JSONDecodeError, ValueError, TypeError):
            ExceptionUtils.log_error_message(f"Speaking analyzer validation failed: {response}")
            return False


