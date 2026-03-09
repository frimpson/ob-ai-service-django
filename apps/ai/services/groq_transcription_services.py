import os
from groq import Groq
from apps.ai.api.dtos.transcribe_audio_dto import TranscribeAudioDto
from apps.ai.utils.debug_utils import DebugUtils
from apps.ai.utils.exception_utils import ExceptionUtils

SUPPORTED_LANGUAGES = [
    'ka', 'be', 'it', 'bs', 'pa', 'ht', 'tk', 'nn', 'as', 'ru', 'pl', 'bg', 'mr', 'gu', 'yi', 'mg', 'ba', 'fr', 'nl',
    'ro', 'la', 'lv', 'is', 'sq', 'gl', 'hr', 'sl', 'sn', 'yo', 'af', 'lb', 'ln', 'jv', 'pt', 'tr', 'id', 'da', 'hu',
    'hy', 'ne', 'fo', 'zh', 'ca', 'sv', 'el', 'cs', 'mi', 'cy', 'sk', 'he', 'ta', 'te', 'sr', 'az', 'mk', 'si', 'oc',
    'de', 'hi', 'fi', 'uk', 'ml', 'et', 'eu', 'mn', 'ar', 'sd', 'lo', 'uz', 'ps', 'sa', 'es', 'sw', 'tt', 'yue', 'th',
    'ur', 'kk', 'my', 'en', 'ko', 'no', 'kn', 'br', 'so', 'am', 'su', 'vi', 'ms', 'bn', 'fa', 'tg', 'tl', 'haw', 'ha',
    'ja', 'lt', 'mt', 'bo', 'km'
]

class GroqTranscriptionServices:
    def __init__(self):
        self.api_key = os.getenv('GROQ_API_KEY')
        if not self.api_key:
            DebugUtils.logger.error("GROQ_API_KEY is not set.")
            raise ValueError("GROQ_API_KEY is not set.")
        self.client = Groq(api_key=self.api_key)
        
    def _code_switch(self, code: str):
        if code.startswith('cm'):
            return 'zh'
        return code

    def transcribe_audio(self, dto: TranscribeAudioDto):
        try:

            file_to_send = None
            should_close = False
            
            DebugUtils.log_on_demand("transcribe_audio", dto, toggle=False)

            if dto.file_path:
                file_to_send = open(dto.file_path, "rb")
                should_close = True
            elif dto.file_content:
                # Groq client expects a tuple (filename, file-like object) or just file-like object
                # providing a filename helps groq determine format if needed
                file_to_send = ("audio.m4a", dto.file_content)
            else:
                 raise ValueError("Either file_path or file_content must be provided.")
             
            if dto.language:
                dto.language = self._code_switch(dto.language) 
                language_param = dto.language if dto.language in SUPPORTED_LANGUAGES else None
            else:
                language_param = None

            try:
                # Call Groq API
                transcription = self.client.audio.transcriptions.create(
                    file=file_to_send,
                    model=dto.model.value,
                    prompt=dto.prompt,
                    response_format=dto.response_format.value,
                    language=language_param,
                    temperature=dto.temperature
                )
                
                return transcription.text if dto.response_format.value != 'verbose_json' else transcription.to_dict()['text']

            finally:
                if should_close and file_to_send:
                   file_to_send.close()

        except Exception as e:
            DebugUtils.logger.warning(f"Error occurred in Groq transcription: {e}")
            ExceptionUtils.log_exception(e)
            raise e
