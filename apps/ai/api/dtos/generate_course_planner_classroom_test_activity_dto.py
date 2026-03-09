from apps.ai.api.dtos.base_dto import BaseDto
from apps.ai.constants.enums import ClassroomTestType
from typing import Dict, Any


class ClassroomTestActivityDto(BaseDto):
    coursePlannerLessonId: str | None
    uuid: str
    classroomTestActivityType: ClassroomTestType
    count: int
    
    def __init__(self, coursePlannerLessonId: str | None, uuid: str, classroomTestActivityType: ClassroomTestType, count: int) -> None:
        self.coursePlannerLessonId = coursePlannerLessonId
        self.uuid = uuid
        self.classroomTestActivityType = classroomTestActivityType
        self.count = count
    
    @staticmethod
    def from_dict(data: Dict[str, Any]) -> "ClassroomTestActivityDto":
        """Create DTO instance from dictionary/plain Python object"""
        return ClassroomTestActivityDto(
            coursePlannerLessonId=data.get("coursePlannerLessonId"),
            uuid=data.get("uuid", ""),
            classroomTestActivityType=ClassroomTestType(data.get("classroomTestActivityType", "")),
            count=data.get("count", 0)
        )
