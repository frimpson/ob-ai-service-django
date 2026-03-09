from apps.ai.api.dtos.request_data_dto import RequestDataDto
from apps.ai.utils.debug_utils import DebugUtils


class PromptUtilsImages:

        

    @staticmethod
    def prompt_generate_vocab_image(request_dto: RequestDataDto):
        
        word = request_dto.ai_task_inputs.get('prompt')
        language = request_dto.course_data['courseLanguageName']
        context = request_dto.course_data['courseTitle']
        DebugUtils.log_on_demand('prompt_generate_vocab_image request_dto', request_dto.ai_task_inputs, None, toggle=False)

        part_of_speech:str = request_dto.ai_task_inputs.get('part_of_speech')
        if not word or len(word) == 0:
            word = 'abstract cloud'
        
        _prompt0 = ''
        
        if not part_of_speech:
            _prompt0= f"""write a    prompt     in english for image generation. Max length 2000 .Only use english in the prompt
            Describe an image that clearly demonstrates the meaning of {word} using minimal number of people and props.
            The image will not show any text
            People are speakers of {language}. Use contemporary settings."""
        elif 'concrete' in part_of_speech.lower():
            _prompt0 = f"""write a prompt in english for image generation. Only use english in the prompt. 
            Describe an image that shows the meaning of {word}. The context is {context}. 
            Only include a person if {word} represents a person, role, or job."""
        elif 'verb' in part_of_speech.lower():
            _prompt0 = f"""write a prompt in english for image generation.  Max length 2000. Only use english in the prompt
            Describe an image that clearly demonstrates the meaning of {word} using minimal number of people and props.. 
            Describe human actions that demonstrate the meaning of {word} 
            The image will not show any text
            People are speakers of {request_dto.course_data['courseLanguageName']}. Use contemporary settings."""
        elif 'abstract' in part_of_speech.lower():
            _prompt0 = f"""write a prompt in english for image generation. Max length 2000. Only use english in the prompt
            Describe an image that clearly demonstrates the meaning of {word}. Use symbolic representation to make an image that represents {word} 
            The image will not show any text. Use minimal number of people and props.
            People are speakers of {request_dto.course_data['courseLanguageName']}. Use contemporary settings.
            The context is {request_dto.course_data['courseTitle']}
            """
            
        else: 
            _prompt0 = f"""write a prompt in english for image generation. Max length 2000. Only use english in the prompt
            In two sentences, describe an image that clearly demonstrates the meaning of {word}. 
            The image will not show any text
            People are speakers of {request_dto.course_data['courseLanguageName']}. Use contemporary settings."""
        
        DebugUtils.log_on_demand('prompt_generate_vocab_image', _prompt0, None, toggle=False)
            
        return _prompt0
    
    @staticmethod
    def prompt_generate_dialog_image(request_dto: RequestDataDto):
        
        context = (request_dto.ai_task_inputs.get('prompt') or '') + (request_dto.ai_task_inputs.get('lesson_content') or '')
        if not context or len(context) == 0:
            context = 'abstract cloud'
        _prompt = f"""In three or four sentences, write a prompt in english only for image generation. 
        Ensure the people in the image are typical speakers of {request_dto.course_data['courseLanguageName']}. 
        Describe an image that illustrates the following context {context}. Ensure {request_dto.course_data['courseLanguageName']} people are in modern dress.
        
        Translate non-English words to English. 
        The image will not show any text."""
        DebugUtils.log_on_demand('prompt_generate_dialog_image', _prompt, None, toggle=False)

        return _prompt
    
    def prompt_generate_image(request_dto: RequestDataDto):
        
        context = request_dto.ai_task_inputs.get('prompt')
        if not context or len(context) == 0:
            context = 'abstract cloud'
        _prompt = f"""My image generator only accepts English language prompts. 
            Ensure the following prompt is in English. 
            Translate any non English words or sentences to English. . If the prompt is in English, return the prompt as is.
            Prompt: {context}. 
            Describe an image that clearly demonstrates the meaning of the prompt."""
        
        DebugUtils.log_on_demand('prompt_generate_image', _prompt, None, toggle=False)
        return _prompt
    
    def build_prompt_generate_images(self, prompt: str, style: str = None):
        
            
        _prompt = "Generate images list\t"
        if prompt and len(prompt) < 230:
            _prompt += "The image should be minimalist, simple and clear. "
        _prompt += f"{prompt}  \t"
        
        if  style is not None and style.strip() != "":
            _prompt += f"Images list should be based on the following style: {style} \t"
        else: 
            _prompt += "The image should be watercolor painting style with a clear central focus."
        
        _prompt += "Focus entirely on visuals. The image should convey meaning and context solely through minimal visual elements"
        DebugUtils.log_on_demand('build_prompt_generate_images' , _prompt, toggle=False )
        return _prompt