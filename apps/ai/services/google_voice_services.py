import base64
import binascii
import json
import os
from queue import Queue

from google.cloud import texttospeech
from google.oauth2 import service_account
from apps.ai.api.dtos.request_data_dto import RequestDataDto
from apps.ai.constants.enums import AIJobEvent, AIJobEventStatus, VoiceProvider, WebhookEvent
from apps.ai.services.ai_job_response_services import AiJobResponseServices
from apps.ai.services.webhook_services import WebhookServices
from apps.ai.utils.debug_utils import DebugUtils
from apps.ai.utils.exception_utils import ExceptionUtils
from apps.ai.utils.file_reader_utils import FileReaderUtils

    
class GoogleVoiceServices:
    generated_voice = None
    uuid_queue: Queue
    
    def __init__(self):
        credentials = self._load_credentials_from_env()
        if credentials is not None:
            self.client = texttospeech.TextToSpeechClient(credentials=credentials)
        else:
            self.client = texttospeech.TextToSpeechClient()

        self.uuid_queue = Queue()

    def _load_credentials_from_env(self):
        credentials_json = os.getenv('GCP_SERVICE_ACCOUNT_JSON')
        if not credentials_json:
            return None

        potential_payloads = [credentials_json]

        try:
            decoded_payload = base64.b64decode(credentials_json).decode('utf-8')
            potential_payloads.insert(0, decoded_payload)
        except (binascii.Error, UnicodeDecodeError):
            pass

        for payload in potential_payloads:
            try:
                service_account_info = json.loads(payload)
            except json.JSONDecodeError:
                continue

            try:
                return service_account.Credentials.from_service_account_info(service_account_info)
            except Exception as exc:
                ExceptionUtils.log_exception(exc)
                return None

        ExceptionUtils.logger.error('Invalid JSON provided in GCP_SERVICE_ACCOUNT_JSON environment variable.')
        return None

    def initiate_voice_generation(self, request_dto: RequestDataDto):

        BE_host = os.getenv('URL_BE_NESTJS')
        webhook_url = f'{BE_host}/ai-job/webhook'
        DebugUtils.log_on_demand('initiate_voice_generation', request_dto.type, toggle=False)
        

        try:
            # Generate the voice and store the result
            _generated_voice = self._generate_voice_for_webhook_response(request_dto=request_dto)
            
            if _generated_voice is not None:
                completed_response = AiJobResponseServices.generate_completed_response(
                    request_dto=request_dto,
                    type=request_dto.type,
                    data={},
                )

                response = {
                    'ai_job': (None, json.dumps(completed_response.__to_dict__()), 'application/json'),
                    'audio': (None, _generated_voice, 'audio/mpeg'),
                }
                WebhookServices.send_data_to_webhook(
                    files=response, webhook_url=webhook_url, label='response_generated_audio_result_to_webhook'
                )
            else:
                raise Exception("Generated voice is None")
        except Exception as e:
            ExceptionUtils.log_exception(e)
            failed_response = AiJobResponseServices.generate_failed_response(
                request_dto,
                type=request_dto.type,
                errorMessage=str(e),
            )
            WebhookServices.send_data_to_webhook(
                request_dto=failed_response, webhook_url=webhook_url, label='response_generated_audio_result_to_webhook error'
            )
        
    def response_running_status_to_webhook(self, request_data:RequestDataDto, event: WebhookEvent = WebhookEvent.VOICE_GENERATED, webhook_url = None):
        WebhookServices.send_running_status_response_to_course_webhook(request_data, type = event, webhook_url = webhook_url)
        self.uuid_queue.put(request_data.assistant_data["currentUuid"])
            
    def response_generated_audio_result_to_webhook(self, request_dto): 
        BE_host = os.getenv('URL_BE_NESTJS')
        webhook_url = f'{BE_host}/ai-job/webhook'

        try:
            _generated_voice = self._generate_voice_for_webhook_response(request_dto = request_dto)
            self.generated_voice = _generated_voice
        except Exception as e:
            ExceptionUtils.log_exception(e)
            response = AiJobResponseServices.generate_failed_response(
                request_dto, 
                type = request_dto.type,
                errorMessage = str(e)
            )
            WebhookServices.send_data_to_webhook(request_dto = response, webhook_url = webhook_url, label = 'response_generated_audio_result_to_webhook error')
        
    
    def _generate_voice_for_webhook_response(self, request_dto: RequestDataDto):
        try:
            request_dto.event_history[AIJobEvent.AI_SEND_TO_CLOUD_SERVICE.value] = AIJobEventStatus.COMPLETE.value

            _generated_audio = self.generate_audio_content(request_dto = request_dto)
            
            
            DebugUtils.log_on_demand('_generate_voice_for_webhook_response', _generated_audio, toggle=False)
            return _generated_audio
        except Exception as err:
            ExceptionUtils.log_error_message(err)
            raise err
    

        
    def generate_voice(self, request_dto: RequestDataDto):
        try:
            input_text = texttospeech.SynthesisInput(text=request_dto.ai_task_inputs['text'])

            voice = texttospeech.VoiceSelectionParams(
                language_code=request_dto.ai_task_inputs['google_config']['language_code'],
                name=request_dto.ai_task_inputs['voice']['voice_id'],
                ssml_gender=request_dto.ai_task_inputs['voice']['gender'].upper(),
            )
            
            DebugUtils.log_on_demand('generate_voice', voice, toggle=False)
            audio_config = texttospeech.AudioConfig(
                audio_encoding=request_dto.ai_task_inputs['google_config']['audio_encoding'],
                speaking_rate=request_dto.ai_task_inputs['google_config']['speaking_rate'],
                sample_rate_hertz=request_dto.ai_task_inputs['google_config']['sample_rate_hertz']
            )

            response = self.client.synthesize_speech(
                request={"input": input_text, "voice": voice, "audio_config": audio_config}
            )
            audio_bytes = response.audio_content
            request_dto.event_history[AIJobEvent.AI_RECEIVE_FROM_CLOUD_SERVICE.value] = AIJobEventStatus.COMPLETE.value

            
            return base64.b64encode(audio_bytes).decode('utf-8')

        except Exception as err:
            request_dto.event_history[AIJobEvent.AI_RECEIVE_FROM_CLOUD_SERVICE.value] = AIJobEventStatus.FAILED.value

            ExceptionUtils.log_exception(err)
            raise err
    
    def generate_audio_content(self, request_dto: RequestDataDto):
        
        return self.generate_voice(request_dto = request_dto)
    
    def get_support_voices_from_config(self, language_code: str):
        

        support_voices = None
        
        voice_config = FileReaderUtils.read_voice_config(VoiceProvider.GOOGLE)
        if (language_code in voice_config):
            support_voices = voice_config[language_code]
        else:
            support_voices = None
            
        return support_voices
    

    
    def merge_and_enrich_voices(self, voices_dict: dict):
        if not isinstance(voices_dict, dict):
            return []
        
        merged_voices = []
        
        for gender, voice_list in voices_dict.items():
            for voice in voice_list:
                voice['gender'] = gender
                merged_voices.append(voice)
        
        return merged_voices