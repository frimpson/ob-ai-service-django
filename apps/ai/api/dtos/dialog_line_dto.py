from apps.ai.api.dtos.base_dto import BaseDto
from apps.ai.api.dtos.polly_content_voice_dto import PollyContentVoiceDto
from apps.ai.api.dtos.polly_generate_voice_dto import PollyVoiceId
from typing import Optional

class DialogLineDto(BaseDto):
    index: int
    content: str
    speaker_id: str
    gender: str
    voice_id: Optional[str] = None

    def __init__(self, 
                index: int, 
                content: str, 
                speaker_id: str, 
                gender: str,
                voice_id: Optional[str] = None,
                start: Optional[str] = None,
                end: Optional[str] = None
        ) -> None:
            self.index = index
            self.content = content
            self.speaker_id = speaker_id
            self.gender = gender
            self.voice_id = voice_id
            self.start = start
            self.end = end
    def __to_dict__(self):
        return {
            "index": self.index,
            "content": self.content,
            "speaker_id": self.speaker_id,
            "gender": self.gender,
            "voice_id": self.voice_id,
            "start": self.start,
            "end": self.end
        }