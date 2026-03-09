from apps.ai.api.dtos.base_dto import BaseDto


class GenerateFlashcardsClassroomDto(BaseDto):
    def __init__(
        self,
        prompt: str,
        number_of_cards: int,
        include_images: str,
        level: str,
        course_language_name: str,
        instructional_language_name: str,
    ):
        self.prompt = prompt
        self.number_of_cards = number_of_cards
        self.include_images = include_images
        self.level = level
        self.course_language_name = course_language_name
        self.instructional_language_name = instructional_language_name

