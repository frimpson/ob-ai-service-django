from apps.ai.api.dtos.base_dto import BaseDto


class GenerateMultipleChoiceClassroomDto(BaseDto):
    def __init__(
        self,
        prompt: str,
        number_of_questions: int,
        level: str,
        course_language_name: str,
        instructional_language_name: str,
    ):
        self.prompt = prompt
        self.number_of_questions = number_of_questions
        self.level = level
        self.course_language_name = course_language_name
        self.instructional_language_name = instructional_language_name

