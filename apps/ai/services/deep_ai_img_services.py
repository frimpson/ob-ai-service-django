import os
import requests
import json # Explicitly import json for parsing responses

from apps.ai.api.dtos.generate_image_dto import GenerateImageDto, ImageSize, OutputFormat, ResponseType # Assuming these are relevant
from apps.ai.utils.debug_utils import DebugUtils
from apps.ai.utils.exception_utils import ExceptionUtils # Assuming this utility exists

class DeepAiImgServices:
    """
    Service class for interacting with the DeepAI image generation API.
    Mimics the structure and output of GetimgServices.
    """

    # It's good practice to make the API key configurable via environment variables
    # For local testing, ensure DEEPAI_API_KEY is set in your environment.
    # e.g., export DEEPAI_API_KEY="YOUR_DEEPAI_API_KEY_HERE"
    access_key = os.getenv('DEEPAI_API_KEY')
    
    # Define the base API URL for DeepAI's text2img service
    # DeepAI has various models, 'text2img' is a general one.
    # You might explore others like 'stable-diffusion', 'fantasy-art-generator', etc.
    # by checking their API docs (e.g., https://deepai.org/docs/text2img)
    DEEPAI_TEXT2IMG_URL = os.getenv('DEEP_AI_URL')

    def __init__(self):
        if not self.access_key:
            DebugUtils.logger.error("DEEPAI_API_KEY environment variable not set. DeepAiImgServices may not function correctly.")
            # Optionally raise an error or handle this more gracefully based on your application's needs
            # raise ValueError("DEEPAI_API_KEY environment variable is required.")
        
    def get_text2img_image(self, dto: GenerateImageDto):
        """
        Generates an image using DeepAI's text2img model.
        
        Args:
            dto (GenerateImageDto): A DTO containing the prompt and other image generation parameters.
                                    The 'prompt' attribute is primarily used here.
                                    DeepAI's basic text2img endpoint doesn't widely support
                                    custom width/height directly via common parameters.
                                    For specific sizes or models, you'd need to check DeepAI's
                                    documentation for alternative endpoints or parameters.

        Returns:
            list: A list containing the URL of the generated image if successful.
                  Returns an empty list or raises an exception on failure.
        """
        
        url = self.DEEPAI_TEXT2IMG_URL

        # DeepAI's text2img API often uses form-data, but requests library handles dicts fine.
        # Check DeepAI's documentation for other available parameters like 'width', 'height', 'grid_size'.
        # Note: The basic text2img model might produce a fixed size (e.g., 512x512 or 1024x1024).
        payload = {
            "text": dto.prompt,
            # Example of optional parameters, confirm with DeepAI docs if they apply to text2img:
            # "width": dto.width if hasattr(dto, 'width') else None,
            # "height": dto.height if hasattr(dto, 'height') else None,
            # "image_generator_version": "hd", # Or other versions if available and desired
        }
        
        # Remove None values from payload if any optional parameters are added
        payload = {k: v for k, v in payload.items() if v is not None}

        headers = {
            "accept": "application/json",
            # DeepAI often expects 'multipart/form-data' for some endpoints, but 'application/json' 
            # works for others. When using `data` dict with `requests`, it defaults to form-urlencoded
            # or form-data, which often works without explicitly setting Content-Type for simple cases.
            # If `json=payload` is used, then `content-type: application/json` is implied.
            # For simplicity, using `data=payload` as it often works directly for DeepAI.
            "api-key": self.access_key # DeepAI uses a custom 'api-key' header
        }


        try:
            # For DeepAI, the 'data' parameter (form-encoded) is often used for text2img.
            response = requests.post(url, data=payload, headers=headers)
            response.raise_for_status()  # Raise an HTTPError for bad responses (4xx or 5xx)

            json_result = response.json()

            if 'output_url' in json_result and json_result['output_url']:
                image_url = json_result['output_url']
                DebugUtils.logger.debug(f'DeepAiImgServices: Successfully generated image URL: {image_url}')
                return [image_url]
            else:
                error_message = f"DeepAI text2img: 'output_url' not found in response. Full response: {json.dumps(json_result)}"
                DebugUtils.logger.error(error_message)
                raise Exception(error_message)

        except requests.exceptions.HTTPError as e:
            error_message = f"DeepAI text2img HTTP Error: {e.response.status_code} - {e.response.text}"
            ExceptionUtils.log_error_message(error_message)
            ExceptionUtils.log_exception(e)
            raise Exception(f"Failed to generate DeepAI image: {error_message}")
        except requests.exceptions.RequestException as e:
            error_message = f"DeepAI text2img Request Error: {e}"
            ExceptionUtils.log_error_message(error_message)
            ExceptionUtils.log_exception(e)
            raise Exception(f"Failed to connect to DeepAI API: {error_message}")
        except json.JSONDecodeError as e:
            error_message = f"DeepAI text2img JSON Decode Error: {e}. Response was: {response.text}"
            ExceptionUtils.log_error_message(error_message)
            ExceptionUtils.log_exception(e)
            raise Exception(f"Invalid JSON response from DeepAI API: {error_message}")
        except Exception as e:
            error_message = f"An unexpected error occurred during DeepAI image generation: {e}"
            ExceptionUtils.log_error_message(error_message)
            ExceptionUtils.log_exception(e)
            raise Exception(error_message)