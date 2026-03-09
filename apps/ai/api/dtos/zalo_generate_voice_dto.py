from enum import Enum

from apps.ai.api.dtos.base_dto import BaseDto


        
class ZaloGenerateVoiceDto(BaseDto):
    def __init__(self, 


        ):
        

        self.encode_type = 'mp3'
        self.speed = 0.9
        self.quality = 1
    
    def __toDict__(self):
        return {
            "encode_type": self.encode_type,
            "speed": self.speed,
            # "quality": self.quality
        }


