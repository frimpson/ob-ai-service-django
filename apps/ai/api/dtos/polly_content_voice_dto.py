from apps.ai.api.dtos.base_dto import BaseDto
from apps.ai.api.dtos.polly_generate_voice_dto import PollyVoiceId

class PollyContentVoiceDto(BaseDto):
    text: str
    voice_id: PollyVoiceId = None
    neural_voice: bool = False
    standard_voice: bool = False
    long_form_voice: bool = False
    
    def __init__(self,
            text: str,
            voice_id: PollyVoiceId,
            neural_voice: bool = False,
            standard_voice: bool = False,
            long_form_voice: bool = False,
            
        ):
            self.text = text
            self.voice_id = voice_id
            self.neural_voice = neural_voice
            self.standard_voice = standard_voice
            self.long_form_voice = long_form_voice