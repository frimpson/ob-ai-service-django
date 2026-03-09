from apps.ai.api.dtos.base_dto import BaseDto


class VocabularyDataItemDto(BaseDto):
    index: int
    jsonData: dict

    def __init__(self, index: int, jsonData: dict) -> None:
        self.index = index
        self.jsonData = jsonData

    def __to_dict__(self):
        return {
            "index": self.index,
            "jsonData": self.jsonData,
        }

