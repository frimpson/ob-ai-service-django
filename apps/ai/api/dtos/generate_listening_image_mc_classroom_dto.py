from apps.ai.api.dtos.base_dto import BaseDto


class GenerateListeningImageMcClassroomDto(BaseDto):
    def __init__(
        self,
        prompt: str,
        number_of_questions: int,
        number_of_answers: int,
        level: int,
        course_language_name: str,
        course_language_id: int,
        instructional_language_name: str,
    ):
        self.prompt = prompt
        self.number_of_questions = number_of_questions
        self.number_of_answers = number_of_answers
        self.level = level
        self.course_language_name = course_language_name
        self.course_language_id = course_language_id
        self.instructional_language_name = instructional_language_name

