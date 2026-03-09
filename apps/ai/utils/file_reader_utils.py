import os
import json

from apps.ai.constants.enums import VoiceProvider

class FileReaderUtils:

    @staticmethod
    def read_dialog_content_config():
        suffix = FileReaderUtils._get_dialog_config_suffix()
        absolute_path = os.path.abspath(f"./apps/ai/constants/lesson_content_config{suffix}.json")
        with open(absolute_path, 'r') as file:
            data = json.load(file)
        return data
    
    @staticmethod
    def _get_dialog_config_suffix():
        dev = 'development'
        test = 'test'
        environment = os.getenv('ENVIRONMENT')

        if environment :
            if environment.lower() == dev or environment.lower() == test:
                return f".{environment}"
        return ''
    
    @staticmethod
    def read_voice_config(provider:VoiceProvider):
        if provider == VoiceProvider.POLLY:
            absolute_path = os.path.abspath('./apps/ai/constants/voice_language_config.json')
            data = open(absolute_path)
            return json.loads(data.read())
        elif provider == VoiceProvider.GOOGLE:
            absolute_path = os.path.abspath('./apps/ai/constants/voice_language_config_gtts.json')
            data = open(absolute_path)
            return json.loads(data.read())
        elif provider == VoiceProvider.ZALO:
            absolute_path = os.path.abspath('./apps/ai/constants/voice_language_config_zalo.json')
            data = open(absolute_path)
            return json.loads(data.read())
        elif provider == VoiceProvider.VBEE:
            absolute_path = os.path.abspath('./apps/ai/constants/voice_language_config_vbee.json')
            data = open(absolute_path)
            return json.loads(data.read())
        elif provider == VoiceProvider.ELEVENLABS:
            absolute_path = os.path.abspath('./apps/ai/constants/voice_language_config_elevenlabs.json')
            data = open(absolute_path)
            return json.loads(data.read())
        