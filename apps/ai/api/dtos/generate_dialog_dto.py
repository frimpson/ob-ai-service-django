from apps.ai.api.dtos.base_dto import BaseDto


class GenerateDialogDto(BaseDto):
    def __init__(self,
            assistant_id: str,
            uuid: str,
            thread_id: str,
            lesson_content: str,
            character_num: int,
            context: str,
            dialog_lines: list,
            target_language: str,
            instructional_language: str,
            initial_prompt: str = None,
            metadata = None,
            course_data = None,
            assistant_data = None,
        ):
        self.assistant_id = assistant_id
        self.uuid = uuid
        self.thread_id = thread_id
        self.lesson_content = lesson_content
        self.character_num = character_num
        self.context = context
        self.dialog_lines = dialog_lines
        self.target_language = target_language
        self.instructional_language = instructional_language
        self.initial_prompt = initial_prompt
        self.metadata = metadata
        self.course_data = course_data
        self.assistant_data = assistant_data
 
        