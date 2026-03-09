from apps.ai.api.dtos.dialog_line_dto import DialogLineDto
from apps.ai.api.dtos.polly_generate_voice_dto import PollyVoiceId
from apps.ai.constants.enums import AiMediaTarget, VoiceProvider
import random
from enum import Enum
import json
from apps.ai.services.google_voice_services import GoogleVoiceServices
from apps.ai.services.polly_voice_services import PollyVoiceServices
from apps.ai.services.voice_config_services import VoiceConfigServices
from apps.ai.utils.debug_utils import DebugUtils
from apps.ai.utils.exception_utils import ExceptionUtils


class VoiceId(Enum):
    MALE_1 = 'MALE_1'
    MALE_2 = 'MALE_2'
    MALE_3 = 'MALE_3'
    FEMALE_1 = 'FEMALE_1'
    FEMALE_2 = 'FEMALE_2'
    FEMALE_3 = 'FEMALE_3'



class VoiceProviderServices:
    

    def _get_available_providers(self, provider_map: dict):
        
        available_providers = {k: v for k, v in provider_map.items() if v is not None}
                
        if not available_providers:
            DebugUtils.logger.warning('No voice available for any language')
            return None
        
        return available_providers
    
    def get_available_voices(self, language_code):
        available_providers = self._get_available_providers( {
            'polly': VoiceConfigServices.get_support_voices_from_config(VoiceProvider.POLLY, language_code),
            'google': VoiceConfigServices.get_support_voices_from_config(VoiceProvider.GOOGLE, language_code),
            'zalo': VoiceConfigServices.get_support_voices_from_config(VoiceProvider.ZALO, language_code),
            'vbee': VoiceConfigServices.get_support_voices_from_config(VoiceProvider.VBEE, language_code),
            'elevenlabs': VoiceConfigServices.get_support_voices_from_config(VoiceProvider.ELEVENLABS, language_code)
        })
        
        if not available_providers:
            DebugUtils.logger.warning(f'No voice available for language {language_code}')
            return None
        
        return self._get_support_voices(available_providers)
    
    def get_available_dialog_voices(self, language_code):
        try:
            available_providers = self._get_available_providers( {
                'elevenlabs': VoiceConfigServices.get_support_voices_from_config(VoiceProvider.ELEVENLABS, language_code)
            })
            if not available_providers:
                DebugUtils.logger.warning(f'No elevenlabsvoice available for language {language_code}')
                available_providers = self._get_available_providers( {
                    'polly': VoiceConfigServices.get_support_voices_from_config(VoiceProvider.POLLY, language_code),
                    'google': VoiceConfigServices.get_support_voices_from_config(VoiceProvider.GOOGLE, language_code),
                    'zalo': VoiceConfigServices.get_support_voices_from_config(VoiceProvider.ZALO, language_code),
                    'vbee': VoiceConfigServices.get_support_voices_from_config(VoiceProvider.VBEE, language_code),
                })
            if not available_providers:
                
                return None
            
            
            return self._get_support_voices(available_providers)
        except Exception as e:
            DebugUtils.logger.error(f'Error getting available dialog voices for {language_code}: {e}')
            ExceptionUtils.log_exception(e)
            return None
        

    def _get_support_voices(self, available_providers: dict):         
        # Initialize with the first available provider
        support_voices = available_providers[next(iter(available_providers))].copy()
        for provider in list(available_providers.values())[1:]:
            support_voices['male'].extend(provider['male'])
            support_voices['female'].extend(provider['female'])
        return support_voices
    
    def get_voice_by_provider(self, provider: VoiceProvider, language_code: str, gender: str, voice_id: str = None):
        return VoiceConfigServices.get_voice_by_provider(provider, language_code, gender, voice_id)
    
    
    def get_voice_from_provider(self,  language_code: str, voice_id: VoiceId):
        
        # Initialize with the first available provider
        support_voices = self.get_available_voices(language_code)
        if not support_voices:
            DebugUtils.logger.warning(f'No voices available for {language_code}')
            return None
        

        male_voices_for_language = support_voices['male']
        female_voices_for_language = support_voices['female']
        
        if male_voices_for_language is None or len(male_voices_for_language) == 0:  
            male_voices_for_language = female_voices_for_language[::-1]   
            voice_id = 'FEMALE_1'
        if female_voices_for_language is None or len(female_voices_for_language) == 0:  
            female_voices_for_language =   male_voices_for_language[::-1]   
            voice_id = 'MALE_1'  
                   

        for voice in female_voices_for_language:
            if 'FEMALE_' in voice_id:
                return female_voices_for_language[0]
            if voice['voice_id'] == voice_id:
                return voice
            elif voice['name'].upper() == voice_id.upper():
                return voice
            
        for voice in male_voices_for_language:
            if 'MALE_' in voice_id:
                return male_voices_for_language[0]
            if voice['voice_id'] == voice_id:
                return voice
            elif voice['name'].upper() == voice_id.upper():
                return voice

        return None

    def _generate_voice_id(self, lines, language_code: str, character_num: int = 2):
        
        support_voices = self.get_available_voices(language_code)
        if not support_voices:
            return lines
        
        male_voices_for_language = support_voices['male']
        female_voices_for_language = support_voices['female']

        if not male_voices_for_language or len(male_voices_for_language) == 0:  
            male_voices_for_language = female_voices_for_language[::-1]   
        if not female_voices_for_language or len(female_voices_for_language) == 0:  
            female_voices_for_language = male_voices_for_language[::-1]   
        
        selected_male_voice = random.choice(male_voices_for_language)
        selected_female_voice = random.choice(female_voices_for_language)

        if character_num <= 1:
            single_voice = random.choice(male_voices_for_language + female_voices_for_language)
            selected_female_voice = single_voice
            selected_male_voice = single_voice
        else:
            selected_male_voice = random.choice(male_voices_for_language)
            selected_female_voice = random.choice(female_voices_for_language)

        sorted_lines = sorted(lines, key=lambda x: x.index)

        for idx, line in enumerate(sorted_lines):
            line.voice_id = selected_female_voice['voice_id'] if idx % 2 == 0 else selected_male_voice['voice_id']
            
        for line in sorted_lines:
            DebugUtils.log_on_demand('dialog_dto', line, toggle=False)
            
        return sorted_lines

        
    def map_to_support_voices(self, lines: list[DialogLineDto], provider: VoiceProvider, support_voices) -> list[DialogLineDto]:
        if support_voices is None or not isinstance(support_voices, dict) or len(support_voices) == 0:
            return lines
        
        female_count, male_count = self._count_gender(lines)
                                    
        added_dict = {}
        support_female_voices = support_voices["female"]
        support_male_voices = support_voices["male"]

        try:
            for index, line in enumerate(lines):
                choice_voice = None
                if not line.speaker_id in added_dict:
                    gender = line.gender
                    if gender == "female" and len(support_female_voices) == 0 or gender == "male" and len(support_male_voices) == 0:
                        continue
                    
                    if gender == "female":
                        choice_voice = random.choice(support_female_voices)
                        if (female_count < len(support_female_voices)):
                            support_female_voices.remove(choice_voice)
                    elif gender == "male":
                        choice_voice = random.choice(support_male_voices)
                        if (male_count < len(support_male_voices)):
                            support_male_voices.remove(choice_voice)
                    added_dict[line.speaker_id] = choice_voice

                else:
                    choice_voice = added_dict[(line.speaker_id)]
                    
                if choice_voice is None:
                    continue   
                    
                line.standard_voice = choice_voice["standard_voice"]
                line.neural_voice = choice_voice["neural_voice"]
                line.long_form_voice = choice_voice["long_form_voice"]
                line.voice_id = PollyVoiceId[choice_voice["name"].upper()]
            
            return lines
        except Exception as e:
            ExceptionUtils.log_exception(e)

    def _count_gender(self, lines: list[DialogLineDto]):
        female_count = 0
        male_count = 0
        appeared_speakers = []
        
        for line in lines:
            if line.gender == "female" and line.speaker_id not in appeared_speakers:
                female_count += 1
            elif line.gender == "male" and line.speaker_id not in appeared_speakers:
                male_count += 1
                
            if line.speaker_id not in appeared_speakers:
                appeared_speakers.append(line.speaker_id)
                
        return (female_count, male_count)
    
    def merge_and_enrich_voices(self, voices_dict: dict):
        if not isinstance(voices_dict, dict):
            return []
        
        merged_voices = []
        
        for gender, voice_list in voices_dict.items():
            for voice in voice_list:
                voice['gender'] = gender
                merged_voices.append(voice)
        
        return merged_voices
