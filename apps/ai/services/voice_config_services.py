from apps.ai.constants.enums import VoiceProvider
from apps.ai.utils.file_reader_utils import FileReaderUtils
from apps.ai.utils.debug_utils import DebugUtils
from apps.ai.utils.exception_utils import ExceptionUtils

class VoiceConfigServices:
    @staticmethod
    def get_support_voices_from_config(provider: VoiceProvider, language_code: str):
        """
        Reads and returns supported voices from the configuration file.
        """
        try:
            voice_config = FileReaderUtils.read_voice_config(provider)
            return voice_config.get(language_code, None)
        except Exception as e:
            ExceptionUtils.log_exception(e)
            return None

    @staticmethod
    def get_voice_by_provider(provider: VoiceProvider, language_code: str, gender: str, voice_id: str = None):
        """
        Gets a voice configuration for a specific provider.
        """
        voices = VoiceConfigServices.get_support_voices_from_config(provider, language_code)
        if not voices:
            return None
            
        if voice_id:
            # Try to find voice by voice_id in both gender lists
            for voice_list in [voices.get('male', []), voices.get('female', [])]:
                for voice in voice_list:
                    if voice.get('voice_id') == voice_id:
                        return voice
            return None
        else:
            # Find first voice matching the gender
            gender_key = gender.lower() if gender else 'male'
            gender_voices = voices.get(gender_key, [])
            return gender_voices[0] if gender_voices else None 