from apps.ai.api.dtos.base_dto import BaseDto
from google.cloud import texttospeech

class GoogleGenerateVoiceDto(BaseDto):
    def __init__(self, 
            voice_name: str, 
            ssml_voice_gender: texttospeech.SsmlVoiceGender = None,
            audio_encoding: texttospeech.AudioEncoding = texttospeech.AudioEncoding.MP3,
            speaking_rate: float = 1.0,
            sample_rate_hertz: int = 16000
        ):
        self.language_code = voice_name[:5] if voice_name else ''
        self.ssml_voice_gender = ssml_voice_gender
        self.audio_encoding = audio_encoding
        self.speaking_rate = speaking_rate
        self.sample_rate_hertz = sample_rate_hertz

    def __to_dict__(self):
        return {
            "language_code": self.language_code,
            "ssml_voice_gender": self.ssml_voice_gender.name if self.ssml_voice_gender else None,
            "audio_encoding": self.audio_encoding.name,
            "speaking_rate": self.speaking_rate,
            "sample_rate_hertz": self.sample_rate_hertz,
        }

    def __repr__(self):
        return str(self.__to_dict__())
