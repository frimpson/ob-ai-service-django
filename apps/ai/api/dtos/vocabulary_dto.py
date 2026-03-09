from apps.ai.api.dtos.polly_content_voice_dto import PollyContentVoiceDto
from apps.ai.api.dtos.polly_generate_voice_dto import PollyVoiceId

class VocabularyDto(PollyContentVoiceDto):
    value: str
    explanation: str
    index: int

    def __init__(self, 
                value: str,
                explanation: str,
                index: int,
                voice_id: str,
                jsonData: dict = {},
                neural_voice: bool = False,
                standard_voice: bool = False,
                long_form_voice: bool = False,
                part_of_speech: str = ""
        ) -> None:
        
        self.value = value
        self.explanation = explanation
        self.part_of_speech = part_of_speech
        self.index = index
        self.jsonData = jsonData
        super().__init__(value, voice_id, neural_voice, standard_voice, long_form_voice)
        
    def __to_dict__(self):
        return {
            "index": self.index,
            "value": self.value,
            "explanation": self.explanation,
            "voice_id": self.voice_id,
            "part_of_speech": self.part_of_speech,
            "jsonData": self.jsonData
        }
        