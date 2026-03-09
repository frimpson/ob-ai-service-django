import os
import requests
import random

from apps.ai.api.dtos.generate_image_dto import GenerateImageDto, ImageSize, OutputFormat, ResponseType
from apps.ai.utils.debug_utils import DebugUtils

class ModellabImageServices:

    

    access_key  = os.getenv('MODELLABS_API_KEY')
    
    def get_model_labs(self, dto: GenerateImageDto):
        url = os.getenv('MODELLABS_URL')


        payload = {
            "key": self.access_key,
            "style": 'photorealism',
            "prompt": dto.prompt,
            "width": 1024,
            "height": 1024,
            "seed": random.randint(1, 100),
            "enhance_style": "photographic"
        }
        headers = {
            "accept": "application/json",
            "content-type": "application/json",
        }

        response = requests.post(url, json=payload, headers=headers)

        
        return response
    
    


    