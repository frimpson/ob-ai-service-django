from apps.ai.api.dtos.base_dto import BaseDto
from apps.ai.api.dtos.request_data_dto import RequestDataDto
from apps.ai.constants.enums import DrillType


class DrillRequestDto(BaseDto):
    request_dto:RequestDataDto
    drill_type: DrillType


    def __init__(self, 
        request_dto:RequestDataDto,
        drill_type: DrillType,


        ) -> None:
            self.request_dto = request_dto
            self.drill_type = drill_type


        