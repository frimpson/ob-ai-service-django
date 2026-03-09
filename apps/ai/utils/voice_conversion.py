from apps.ai.api.dtos.request_data_dto import RequestDataDto
from apps.ai.api.dtos.vbee_generate_voice_dto import VbeeGenerateVoiceDto
from apps.ai.api.dtos.zalo_generate_voice_dto import ZaloGenerateVoiceDto
from apps.ai.constants.enums import VoiceProvider
from apps.ai.services.voice_config_services import VoiceConfigServices
from apps.ai.utils.debug_utils import DebugUtils

def prepare_vbee_request(request_dto: RequestDataDto) -> RequestDataDto:
    """
    Prepares a request DTO for Vbee voice generation by converting from Zalo configuration.
    """ 
    try:
        current_voice = request_dto.ai_task_inputs.get("voice")
        current_gender = current_voice.get("gender")
        vbee_voice = VoiceConfigServices.get_voice_by_provider(
            VoiceProvider.VBEE, 
            request_dto.course_data.get("courseLanguageCode"),
            current_gender
        )
        
        if vbee_voice:
            vbee_config = VbeeGenerateVoiceDto()
            request_dto.ai_task_inputs["provider"] = vbee_voice.get("provider")
            request_dto.ai_task_inputs["voice"] = vbee_voice
            request_dto.ai_task_inputs["vbee_config"] = vbee_config.__toDict__()
            return request_dto
            
        return None
        
    except Exception as e:
        DebugUtils.logger.error(f"Error preparing Vbee request: {str(e)}")
        return None

def prepare_zalo_request(request_dto: RequestDataDto) -> RequestDataDto:
    """
    Prepares a request DTO for Zalo voice generation by converting from VBee configuration.
    """ 
    try:
        current_voice = request_dto.ai_task_inputs.get("voice")
        current_gender = current_voice.get("gender")
        zalo_voice = VoiceConfigServices.get_voice_by_provider(
            VoiceProvider.ZALO, 
            request_dto.course_data.get("courseLanguageCode"),
            current_gender
        )
        
        if zalo_voice:
            zalo_config = ZaloGenerateVoiceDto()
            request_dto.ai_task_inputs["provider"] = zalo_voice.get("provider")
            request_dto.ai_task_inputs["voice"] = zalo_voice
            request_dto.ai_task_inputs["zalo_config"] = zalo_config.__toDict__()
            return request_dto
            
        return None
        
    except Exception as e:
        DebugUtils.logger.error(f"Error preparing Zalo request: {str(e)}")
        return None 