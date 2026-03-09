import os
import random
import time
from jsonschema import validate
from apps.ai.api.dtos.request_data_dto import RequestDataDto
from apps.ai.constants.enums import AIJobEvent, AIJobEventStatus, WebhookEvent, VoiceProvider, DrillType
from apps.ai.services.ai_job_response_services import AiJobResponseServices
from apps.ai.api.ai_services.ai_management_services import AiManagementServices
from apps.ai.services.webhook_services import WebhookServices
from apps.ai.utils.debug_utils import DebugUtils
from apps.ai.utils.exception_utils import ExceptionUtils
from uuid import uuid4
from apps.ai.prompts.prompt_utils_quiz import PromptUtilsQuiz
from apps.ai.services.voice_provider_services import VoiceProviderServices
from utils.json_utils import JsonUtils


class QuizServices:
    _RETRY_TEMPERATURES = [0.3, 0.4, 0.6]

    def __init__(self):
        return
    
    def generate_and_response_quiz_result_to_webhook(self, request_dto: RequestDataDto):
        """
        Main entry point following DrillServices pattern
        Generates quiz questions and sends webhook response
        """
        response = {}
        webhook_url = f'{os.getenv("URL_BE_NESTJS")}/student2student/quiz/ai/webhook'
        
        try:
            DebugUtils.log_on_demand('generate_and_response_quiz_result_to_webhook', request_dto.type, toggle=False)
            
            generated_questions = self.generate_quiz_questions(request_dto=request_dto)
            
            if generated_questions is None or len(generated_questions) == 0:
                raise Exception("Can not generate quiz questions")
            
            DebugUtils.log_on_demand('generate_and_response_quiz_result_to_webhook got questions', generated_questions, toggle=False)
            
            # Format response with questions array
            response_data = {
                'questions': generated_questions
            }
            
            response = AiJobResponseServices.generate_completed_response(
                request_dto,
                data=response_data,
                type=WebhookEvent.QUIZ_QUESTIONS_GENERATED,
            )
        except Exception as e:
            ExceptionUtils.log_exception(e)
            request_dto.event_history[AIJobEvent.FINISH_DRILL_GENERATION.value] = AIJobEventStatus.FAILED.value
            
            response = AiJobResponseServices.generate_failed_response(
                request_dto,
                type=WebhookEvent.QUIZ_QUESTIONS_GENERATED,
                errorMessage=str(e)
            )
        
        request_dto.event_history[AIJobEvent.FINISH_DRILL_GENERATION.value] = AIJobEventStatus.COMPLETE.value
        
        WebhookServices.send_data_to_webhook(
            request_dto=response,
            webhook_url=webhook_url,
            label='generate_and_response_quiz_result_to_webhook'
        )
    
    def generate_quiz_questions(self, request_dto: RequestDataDto, attempts: int = 0):
        """
        Generate all quiz questions based on request
        Follows DrillServices.generate_drill() pattern with retry logic
        """
        try:
            DebugUtils.log_on_demand('generate_quiz_questions', request_dto, toggle=False)
            
            # Extract input data
            ai_task_inputs = request_dto.ai_task_inputs
            topic = ai_task_inputs.get('topic', '')
            difficulty = ai_task_inputs.get('difficulty', 'medium')
            question_types = ai_task_inputs.get('questionTypes', {})
            target_language = ai_task_inputs.get('targetLanguage', 'en')
            context = ai_task_inputs.get('context', '')
            
            # Extract course/lesson data for enhanced context
            course_data = request_dto.course_data or {}
            lesson_title = ai_task_inputs.get('lessonTitle')
            lesson_content = ai_task_inputs.get('lessonContent')
            
            DebugUtils.logger.info(f'Quiz Generation called for topic: {topic}, difficulty: {difficulty}')
            
            all_questions = []
            total_questions = sum(count for count in question_types.values() if count and count > 0)
            current_count = 0
            
            # Generate questions by type
            for question_type, count in question_types.items():
                if count and count > 0:
                    questions_of_type = self._generate_questions_by_type(
                        question_type=question_type,
                        count=count,
                        topic=topic,
                        difficulty=difficulty,
                        target_language=target_language,
                        context=context,
                        request_dto=request_dto,
                        course_data=course_data,
                        lesson_title=lesson_title,
                        lesson_content=lesson_content,
                        quiz_attempts=attempts
                    )
                    all_questions.extend(questions_of_type)
                    current_count += len(questions_of_type)
                    
                    # Send progress webhook after each type batch
                    if current_count < total_questions:
                        self._send_progress_webhook(request_dto, current_count, total_questions)
            
            DebugUtils.log_on_demand('============== generate_quiz_questions result', all_questions, toggle=False)
            DebugUtils.logger.info(f'Quiz Generated: {len(all_questions)} questions')
            
            if len(all_questions) == 0:
                if attempts < 3:
                    attempts += 1
                    wait_time = (2 ** attempts) + random.uniform(0, 1)
                    time.sleep(wait_time)
                    return self.generate_quiz_questions(request_dto, attempts)
                else:
                    return None
            
            return all_questions
            
        except Exception as err:
            if attempts < 3:
                attempts += 1
                wait_time = (2 ** attempts) + random.uniform(0, 1)
                time.sleep(wait_time)
                return self.generate_quiz_questions(request_dto, attempts)
            else:
                ExceptionUtils.log_error_message("Maximum retry attempts reached in exception handler.")
                ExceptionUtils.log_error_message(err)
                return None
    
    def _generate_questions_by_type(self, question_type: str, count: int, topic: str, difficulty: str,
                                   target_language: str, context: str, request_dto: RequestDataDto,
                                   course_data: dict = None, lesson_title: str = None, lesson_content: str = None,
                                   quiz_attempts: int = 0):
        """
        Generate multiple questions of a specific type
        """
        questions = []
        
        for i in range(count):
            question = self._generate_single_question(
                question_type=question_type,
                topic=topic,
                difficulty=difficulty,
                target_language=target_language,
                context=context,
                request_dto=request_dto,
                question_number=i + 1,
                total_questions=count,
                course_data=course_data,
                lesson_title=lesson_title,
                lesson_content=lesson_content,
                quiz_attempts=quiz_attempts
            )
            
            if question:
                questions.append(question)
        
        return questions
    
    def _generate_single_question(self, question_type: str, topic: str, difficulty: str, target_language: str,
                                 context: str, request_dto: RequestDataDto, question_number: int = 1,
                                 total_questions: int = 1, attempts: int = 0, course_data: dict = None,
                                 lesson_title: str = None, lesson_content: str = None, quiz_attempts: int = 0):
        """
        Generate a single question using AI
        Follows DrillServices pattern with retry logic
        """
        try:
            # Build prompt based on question type
            prompt = self._build_prompt_for_question_type(
                question_type=question_type,
                topic=topic,
                difficulty=difficulty,
                target_language=target_language,
                context=context,
                question_number=question_number,
                total_questions=total_questions,
                course_data=course_data,
                lesson_title=lesson_title,
                lesson_content=lesson_content
            )
            
            # Use AiManagementServices for AI call
            chat_service = AiManagementServices()
            system_prompt = f'You are an expert educator creating quiz questions. You only respond in valid JSON format. All text must be in {target_language}.'
            effective_attempt = min(quiz_attempts + attempts, len(self._RETRY_TEMPERATURES) - 1)
            temperature = self._RETRY_TEMPERATURES[effective_attempt] if effective_attempt < len(self._RETRY_TEMPERATURES) else 0.6
            result = chat_service.single_exchange_auto(prompt, system_prompt, temperature=temperature)
            
            if result is None or len(result) == 0:
                if attempts < 2:
                    attempts += 1
                    wait_time = (2 ** attempts) + random.uniform(0, 1)
                    time.sleep(wait_time)
                    return self._generate_single_question(
                        question_type, topic, difficulty, target_language, context,
                        request_dto, question_number, total_questions, attempts,
                        course_data, lesson_title, lesson_content, quiz_attempts
                    )
                return None
            
            # Clean and parse JSON response
            cleaned_data = JsonUtils.clean_return_ai_data(result)
            
            if cleaned_data is None:
                if attempts < 2:
                    attempts += 1
                    wait_time = (2 ** attempts) + random.uniform(0, 1)
                    time.sleep(wait_time)
                    return self._generate_single_question(
                        question_type, topic, difficulty, target_language, context,
                        request_dto, question_number, total_questions, attempts,
                        course_data, lesson_title, lesson_content, quiz_attempts
                    )
                return None
            
            # Validate question
            is_valid = self._is_question_valid(cleaned_data, question_type)
            
            if is_valid:
                # Add type field to question
                cleaned_data['type'] = question_type
                
                # Handle audio generation for listening questions


                return cleaned_data
            elif attempts < 2:
                attempts += 1
                wait_time = (2 ** attempts) + random.uniform(0, 1)
                time.sleep(wait_time)
                return self._generate_single_question(
                    question_type, topic, difficulty, target_language, context,
                    request_dto, question_number, total_questions, attempts,
                    course_data, lesson_title, lesson_content, quiz_attempts
                )
            else:
                return None
                
        except Exception as err:
            if attempts < 2:
                attempts += 1
                wait_time = (2 ** attempts) + random.uniform(0, 1)
                time.sleep(wait_time)
                return self._generate_single_question(
                    question_type, topic, difficulty, target_language, context,
                    request_dto, question_number, total_questions, attempts,
                    course_data, lesson_title, lesson_content, quiz_attempts
                )
            else:
                ExceptionUtils.log_exception(err)
                return None
    
    def _build_prompt_for_question_type(self, question_type: str, topic: str, difficulty: str,
                                        target_language: str, context: str, question_number: int = 1,
                                        total_questions: int = 1, course_data: dict = None,
                                        lesson_title: str = None, lesson_content: str = None):
        """
        Build prompt for specific question type using PromptUtilsQuiz
        """
        if question_type == DrillType.MULTIPLE_CHOICES.value:
            return PromptUtilsQuiz.build_prompt_for_multiple_choice(
                topic, difficulty, target_language, context,
                course_data, lesson_title, lesson_content
            )
        elif question_type == DrillType.TRUE_FALSE.value:
            return PromptUtilsQuiz.build_prompt_for_true_false(
                topic, difficulty, target_language, context,
                course_data, lesson_title, lesson_content
            )
        elif question_type == DrillType.LISTEN_AND_FILL_BLANKS.value:
            return PromptUtilsQuiz.build_prompt_for_fill_in_blank(
                topic, difficulty, target_language, context,
                course_data, lesson_title, lesson_content
            )
        elif question_type == DrillType.LISTENING_IMAGE_MULTIPLE_CHOICES.value:
            return PromptUtilsQuiz.build_prompt_for_image_multiple_choice(
                topic, difficulty, target_language, context,
                course_data, lesson_title, lesson_content
            )
        elif question_type == DrillType.LISTENING_MULTIPLE_CHOICES.value:
            return PromptUtilsQuiz.build_prompt_for_listening_multiple_choice(
                topic, difficulty, target_language, context,
                course_data, lesson_title, lesson_content
            )
        else:
            # Default to multiple choice
            return PromptUtilsQuiz.build_prompt_for_multiple_choice(
                topic, difficulty, target_language, context,
                course_data, lesson_title, lesson_content
            )
    
    def _is_question_valid(self, question: dict, question_type: str) -> bool:
        """
        Validate question against JSON schema based on type
        """
        try:
            if question_type == DrillType.MULTIPLE_CHOICES.value:
                return self._validate_multiple_choice(question)
            elif question_type == DrillType.TRUE_FALSE.value:
                return self._validate_true_false(question)
            elif question_type == DrillType.LISTEN_AND_FILL_BLANKS.value:
                return self._validate_fill_in_blank(question)
            elif question_type == DrillType.LISTENING_IMAGE_MULTIPLE_CHOICES.value:
                return self._validate_image_multiple_choice(question)
            elif question_type == DrillType.LISTENING_MULTIPLE_CHOICES.value:
                return self._validate_listening_multiple_choice(question)
            else:
                return False
        except Exception as e:
            ExceptionUtils.log_exception(e)
            return False
    
    def _validate_multiple_choice(self, question: dict) -> bool:
        """
        Validate multiple choice question schema
        """
        schema = {
            "type": "object",
            "properties": {
                "question": {"type": "string", "minLength": 1},
                "answers": {
                    "type": "array",
                    "minItems": 4,
                    "maxItems": 4,
                    "items": {
                        "type": "object",
                        "properties": {
                            "text": {"type": "string", "minLength": 1},
                            "is_correct": {"type": "boolean"}
                        },
                        "required": ["text", "is_correct"]
                    }
                },
                "explanation": {"type": "string"},
                "difficulty": {"type": "string"},
                "topic": {"type": "string"}
            },
            "required": ["question", "answers"]
        }
        
        try:
            validate(instance=question, schema=schema)
            # Additional validation: exactly one correct answer
            correct_count = sum(1 for ans in question.get('answers', []) if ans.get('is_correct', False))
            return correct_count == 1
        except Exception as e:
            ExceptionUtils.log_exception(e)
            return False
    
    def _validate_true_false(self, question: dict) -> bool:
        """
        Validate true/false question schema
        """
        schema = {
            "type": "object",
            "properties": {
                "question": {"type": "string", "minLength": 1},
                "answers": {
                    "type": "array",
                    "minItems": 2,
                    "maxItems": 2,
                    "items": {
                        "type": "object",
                        "properties": {
                            "text": {"type": "string", "minLength": 1},
                            "is_correct": {"type": "boolean"}
                        },
                        "required": ["text", "is_correct"]
                    }
                },
                "explanation": {"type": "string"},
                "difficulty": {"type": "string"},
                "topic": {"type": "string"}
            },
            "required": ["question", "answers"]
        }
        
        try:
            validate(instance=question, schema=schema)
            # Additional validation: exactly one correct answer
            correct_count = sum(1 for ans in question.get('answers', []) if ans.get('is_correct', False))
            return correct_count == 1
        except Exception as e:
            ExceptionUtils.log_exception(e)
            return False
    
    def _validate_fill_in_blank(self, question: dict) -> bool:
        """
        Validate fill-in-the-blank question schema
        """
        schema = {
            "type": "object",
            "properties": {
                "question": {"type": "string", "minLength": 1},
                "answers": {
                    "type": "array",
                    "minItems": 1,
                    "items": {
                        "type": "object",
                        "properties": {
                            "text": {"type": "string", "minLength": 1},
                            "is_correct": {"type": "boolean"}
                        },
                        "required": ["text", "is_correct"]
                    }
                },
                "explanation": {"type": "string"},
                "difficulty": {"type": "string"},
                "topic": {"type": "string"}
            },
            "required": ["question", "answers"]
        }
        
        try:
            validate(instance=question, schema=schema)
            # Additional validation: question must contain blank placeholder
            question_text = question.get('question', '')
            if '_____' not in question_text:
                return False
            # At least one correct answer
            correct_count = sum(1 for ans in question.get('answers', []) if ans.get('is_correct', False))
            return correct_count >= 1
        except Exception as e:
            ExceptionUtils.log_exception(e)
            return False
    
    def _send_progress_webhook(self, request_dto: RequestDataDto, current: int, total: int):
        """
        Send progress webhook to backend
        """
        try:
            webhook_url = f'{os.getenv("URL_BE_NESTJS")}/student2student/quiz/ai/webhook'
            
            progress_response = AiJobResponseServices.generate_progress_response(
                request_dto,
                type=WebhookEvent.QUIZ_QUESTIONS_GENERATED,
                current=current,
                total=total
            )
            
            WebhookServices.send_data_to_webhook(
                request_dto=progress_response,
                webhook_url=webhook_url,
                label='quiz_generation_progress'
            )
        except Exception as e:
            ExceptionUtils.log_exception(e)
            # Don't fail generation if progress webhook fails
            DebugUtils.logger.warning(f"Failed to send progress webhook: {str(e)}")
    
    def _validate_image_multiple_choice(self, question: dict) -> bool:
        """
        Validate image multiple choice question schema
        """
        schema = {
            "type": "object",
            "properties": {
                "question": {"type": "string", "minLength": 1},
                "answers": {
                    "type": "array",
                    "minItems": 4,
                    "maxItems": 4,
                    "items": {
                        "type": "object",
                        "properties": {
                            "text": {"type": "string", "minLength": 1},
                            "is_correct": {"type": "boolean"},
                            "image_description": {"type": "string"}
                        },
                        "required": ["text", "is_correct"]
                    }
                },
                "media_request": {"type": "object"},
                "explanation": {"type": "string"},
                "difficulty": {"type": "string"},
                "topic": {"type": "string"}
            },
            "required": ["question", "answers"]
        }
        
        try:
            validate(instance=question, schema=schema)
            # Additional validation: exactly one correct answer
            correct_count = sum(1 for ans in question.get('answers', []) if ans.get('is_correct', False))
            return correct_count == 1
        except Exception as e:
            ExceptionUtils.log_exception(e)
            return False


    def _validate_listening_multiple_choice(self, question: dict) -> bool:
        """
        Validate listening multiple choice question schema
        """
        schema = {
            "type": "object",
            "properties": {
                "question": {"type": "string", "minLength": 1},
                "listening_script": {"type": "string", "minLength": 1},
                "answers": {
                    "type": "array",
                    "minItems": 4,
                    "maxItems": 4,
                    "items": {
                        "type": "object",
                        "properties": {
                            "text": {"type": "string", "minLength": 1},
                            "is_correct": {"type": "boolean"}
                        },
                        "required": ["text", "is_correct"]
                    }
                },
                "explanation": {"type": "string"},
                "difficulty": {"type": "string"},
                "topic": {"type": "string"}
            },
            "required": ["question", "answers", "listening_script"]
        }
        
        try:
            validate(instance=question, schema=schema)
            # Additional validation: exactly one correct answer
            correct_count = sum(1 for ans in question.get('answers', []) if ans.get('is_correct', False))
            return correct_count == 1
        except Exception as e:
            ExceptionUtils.log_exception(e)
            return False


