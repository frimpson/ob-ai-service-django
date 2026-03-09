from apps.ai.api.dtos.base_dto import BaseDto


class DrillItemDto(BaseDto):
    index: int
    data = [str]
    correctIndex: int

    def __init__(self, index: int, data: list[str], correctIndex: int) -> None:
        self.index = index
        self.data = data
        self.correctIndex = correctIndex