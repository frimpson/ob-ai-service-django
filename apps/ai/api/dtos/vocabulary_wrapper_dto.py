from apps.ai.api.dtos.base_dto import BaseDto
from apps.ai.api.dtos.vocabulary_data_item_dto import VocabularyDataItemDto


class VocabularyWrapperDto(BaseDto):
    instruction: str
    index: int
    type: str
    data: list[VocabularyDataItemDto]

    def __init__(self, instruction: str, index: int, type: str, data: list[VocabularyDataItemDto]) -> None:
        self.instruction = instruction
        self.index = index
        self.type = type
        self.data = data
        self.type = type

    def _data_to_dict(self) -> list[dict]:
        return [item.__to_dict__() for item in self.data]

    def __to_dict__(self):
        return {
            "instruction": self.instruction,
            "index": self.index,
            "type": self.type,
            "data": self._data_to_dict(),
        }

