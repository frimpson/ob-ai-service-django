from apps.ai.api.dtos.base_dto import BaseDto
from apps.ai.api.dtos.dialog_line_dto import DialogLineDto
from apps.ai.api.dtos.vocabulary_wrapper_dto import VocabularyWrapperDto


class DialogDto(BaseDto):
    context: str
    introduction: str
    index: int
    lines: list[DialogLineDto]
    vocabularies: VocabularyWrapperDto

    def __init__(self, context: str, introduction: str, index: int, lines: list[DialogLineDto], vocabularies: VocabularyWrapperDto) -> None:
        self.context = context
        self.introduction = "Visual Story" if not introduction else introduction
        self.index = index
        self.lines = lines
        self.vocabularies = vocabularies

    def _lines_to_dict(self) -> list[dict]:
        return [l.__to_dict__() for l in self.lines]

    def to_dict(self) -> dict:
        return {
            "context": self.context,
            "introduction": self.introduction,
            "index": self.index,
            "lines": self._lines_to_dict(),
            "vocabularies": self.vocabularies.__to_dict__(),
        }
