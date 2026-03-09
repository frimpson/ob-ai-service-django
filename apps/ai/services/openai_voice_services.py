from apps.ai.api.dtos.openai_generate_voice_dto import OpenAIGenerateVoiceDto
from apps.ai.instance import OpenAIInstance
    
class OpenAIVoiceServices:
    def __init__(self):
        self.openai = OpenAIInstance.instance().get_openai()
        
    def generate_voice(self, dto: OpenAIGenerateVoiceDto):

        response = self.openai.audio.speech.create(
            input = dto.input,
            voice = dto.option.value,
            model = dto.model.value,
            response_format = dto.response_format.value,
            speed = dto.speed
        )
        
        return response.content