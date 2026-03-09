from enum import Enum

from apps.ai.api.dtos.base_dto import BaseDto

class ImageSize(Enum):
    LARGE = '1024x1024'
    MEDIUM = '512x512'
    SMALL = '256x256'
    GETIMG_SQUARE = '1:1'

class AiImageModel(Enum):
    V2 = 'dall-e-2'
    V3 = 'dall-e-3'
    FLUX='essential-v2'
    
class OutputFormat(Enum):
    PNG = 'png'
    JPEG = 'jpg'
    
class ResponseType(Enum):
    URL = 'url'
    B64 = 'b64'

class GenerateImageDto(BaseDto):
    def __init__(self, 
        prompt: str, 
        uuid: str,
        mediaTask: str,
        index = 0,
        model: AiImageModel = AiImageModel.V3,
        imageCount: int = 4,
        size: ImageSize = ImageSize.LARGE,
        output_format: OutputFormat = OutputFormat.PNG,
        response_format: ResponseType = ResponseType.URL,
        style: str = None,
        **kwargs):
        
            self.prompt = prompt
            self.index = index
            self.uuid = uuid
            self.model = model
            self.imageCount = imageCount
            self.size = size
            self.style = style
            self.mediaTask = mediaTask
            self.output_format =  output_format
            self.response_format =  response_format
            