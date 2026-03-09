from enum import Enum

from apps.ai.api.dtos.base_dto import BaseDto

class OpenAIVoiceOption(Enum):
    ALLOY = 'alloy'
    ECHO = 'echo'
    FABLE = 'fable'
    ONYX = 'onyx'
    NOVA = 'nova'
    SHIMMER = 'shimmer'
    
class OpenAIVoiceModel(Enum):
    TTS1 = 'tts-1'
    TTS1HD = 'tts-1-hd'
    
class OpenAIVoiceResponseFormat(Enum):
    MP3 = 'mp3'
    OPUS = 'opus'
    AAC = 'aac'
    FLAC = 'flac'
    WAV = 'wav'
    PCM = 'pcm'

class OpenAIGenerateVoiceDto(BaseDto):
    def __init__(self, 
            input: str,
            option: OpenAIVoiceOption = OpenAIVoiceOption.ALLOY,
            model: OpenAIVoiceModel = OpenAIVoiceModel.TTS1,
            response_format: OpenAIVoiceResponseFormat = OpenAIVoiceResponseFormat.MP3,
            speed: int = 1):
        
        self.input = input
        self.option = option
        self.model = model
        self.response_format = response_format
        self.speed = speed