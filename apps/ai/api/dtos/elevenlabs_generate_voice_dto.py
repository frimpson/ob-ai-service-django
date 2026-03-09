from apps.ai.api.dtos.base_dto import BaseDto


class ElevenLabsGenerateVoiceDto(BaseDto):
    def __init__(
        self,
    ):
        self.stability = 0.5
        self.similarity_boost = 0.5
        self.style = 0.5
        self.use_speaker_boost = True

    def __toDict__(self):
        return {
            "stability": self.stability,
            "similarity_boost": self.similarity_boost,
            "style": self.style,
            "use_speaker_boost": self.use_speaker_boost,
        } 