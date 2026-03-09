import os
import requests

from apps.ai.api.dtos.generate_image_dto import GenerateImageDto, ImageSize, OutputFormat, ResponseType
from apps.ai.utils.debug_utils import DebugUtils

class GetimgServices:

    

    access_key  = os.getenv('GETIMG_API_KEY')
    
    def get_flux_essentials_img(self, dto: GenerateImageDto):
        url = os.getenv('GETIMG_FLUX_ESSENTIALS_URL')


        payload = {
            "style": 'photorealism',
            "prompt": dto.prompt,
            "aspect_ratio": ImageSize.GETIMG_SQUARE.value,
            "output_format": OutputFormat.PNG.value,
            "response_format": ResponseType.URL.value
        }
        headers = {
            "accept": "application/json",
            "content-type": "application/json",
            "Authorization": f"Bearer {self.access_key}"
        }

        response = requests.post(url, json=payload, headers=headers)

        
        return response
    
    def get_stable_diffusion_v2_image(self, dto: GenerateImageDto):

        url = os.getenv('GETIMG_STABLE_DIFFUSION_URL')

        payload = {
            "model": "stable-diffusion-xl-v1-0",
            "prompt": f'image style: realistic {dto.prompt} ',
            "width": 1024,
            "height": 1024,
            "output_format": "png",
            "response_format": "url"
        }
        headers = {
            "accept": "application/json",
            "content-type": "application/json",
            "Authorization": f"Bearer {self.access_key}"

        }

        response = requests.post(url, json=payload, headers=headers)

        return response
    
    def get_flux1_image(self,dto: GenerateImageDto ):
        url = os.getenv('GETIMG_FLUX_SCHNELL_URL')


        payload = {
            "prompt": f'image style: watercolor {dto.prompt}. ',
            "width": 1024,
            "height": 1024,
            "steps": 4,
            "output_format": "png",
            "response_format": "url"
        }
        headers = {
            "accept": "application/json",
            "content-type": "application/json",
            "Authorization": f"Bearer {self.access_key}"
        }

        response = requests.post(url, json=payload, headers=headers)        
        return response


    