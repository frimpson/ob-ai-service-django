from apps.ai.api.dtos.base_dto import BaseDto
from typing import Dict, Any, Optional


class CoursePlannerPdfDto(BaseDto):
    def __init__(self,
                 course_planner_data: Dict[str, Any],
                 metadata: Optional[Dict[str, Any]] = None,
                 course_data: Optional[Dict[str, Any]] = None,
                 assistant_data: Optional[Dict[str, Any]] = None):
        """
        DTO for course planner PDF generation request from NestJS
        
        Args:
            course_planner_data: The complete course planner structure from NestJS
            metadata: Additional metadata for the request
            course_data: Course-related data (language, level, etc.)
            assistant_data: Assistant configuration data
        """
        self.course_planner_data = course_planner_data or {}
        self.metadata = metadata or {}
        self.course_data = course_data or {}
        self.assistant_data = assistant_data or {}
        
    def to_dict(self) -> Dict[str, Any]:
        """Convert DTO to dictionary representation"""
        return {
            "course_planner_data": self.course_planner_data,
            "metadata": self.metadata,
            "course_data": self.course_data,
            "assistant_data": self.assistant_data
        }
