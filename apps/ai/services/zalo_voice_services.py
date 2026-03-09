import base64
import json
import os
from time import sleep
import requests
from typing import Optional
from queue import Queue
import random

from apps.ai.api.dtos.request_data_dto import RequestDataDto
from apps.ai.constants.enums import AIJobEvent, AIJobEventStatus, VoiceProvider, WebhookEvent
from apps.ai.services.ai_job_response_services import AiJobResponseServices
from apps.ai.services.webhook_services import WebhookServices
from apps.ai.services.voice_config_services import VoiceConfigServices
from apps.ai.queues import vbee_voice_queue
from apps.ai.utils.debug_utils import DebugUtils
from apps.ai.utils.exception_utils import ExceptionUtils
from apps.ai.utils.file_reader_utils import FileReaderUtils

class ZaloVoiceServices:
    generated_voice = None
    uuid_queue: Queue

    def __init__(self):
        self.api_key = os.getenv('ZALO_API_KEY')
        self.base_url = "https://api.zalo.ai/v1/tts/synthesize"
        self.headers = {
            "apikey": self.api_key
        }
        self.uuid_queue = Queue()

    def response_running_status_to_webhook(self, request_dto: RequestDataDto, event: WebhookEvent = WebhookEvent.VOICE_GENERATED, webhook_url=None):
        """
        Notify the webhook about the current task status.
        """
        if not webhook_url:
            BE_host = os.getenv('URL_BE_NESTJS')
            webhook_url = f'{BE_host}/ai-job/webhook'

        WebhookServices.send_running_status_response_to_course_webhook(
            request_dto, type=event, webhook_url=webhook_url
        )
        self.uuid_queue.put(request_dto.assistant_data["currentUuid"])

    def initiate_voice_generation(self, request_dto: RequestDataDto):
        """
        Generates the voice and sends the result to the webhook.
        """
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
            vbee_voice_queue.add_task(request_dto)
            failed_response = AiJobResponseServices.generate_failed_response(
                request_dto,
                type=request_dto.type,
                errorMessage=str(e),
            )
            WebhookServices.send_data_to_webhook(
                request_dto=failed_response, webhook_url=webhook_url, label='response_generated_audio_result_to_webhook error'
            )

    def _generate_voice_for_webhook_response(self, request_dto: RequestDataDto):
        """
        Generates the voice using Zalo API and returns base64 encoded audio.
        """
        try:
            request_dto.event_history[AIJobEvent.AI_SEND_TO_CLOUD_SERVICE.value] = AIJobEventStatus.COMPLETE.value

            _generated_audio = self.generate_voice(request_dto=request_dto)
            
            DebugUtils.log_on_demand('_generate_voice_for_webhook_response', _generated_audio, toggle=False)
            return _generated_audio
        except Exception as err:
            ExceptionUtils.log_error_message(err)
            raise err

    def generate_voice(self, request_dto: RequestDataDto, attempts = 0):
        """
        Calls Zalo API to generate audio content.
        """
        
        response_json = None

        try:
            # Prepare payload from request_dto
            voice = request_dto.ai_task_inputs['voice']
            voice_name = voice.get('name')
            speaker_id = 1
            if voice_name:
                speaker_code = voice_name.split(':')
                if len(speaker_code) > 1:
                    speaker_id = speaker_code[0]
            else: 
                speaker_id = '1'
                
            api_key = os.getenv('ZALO_API_KEY')

                
            headers = {
                "apikey": api_key.strip()  # Remove any whitespace
            }
            
            payload = {
                "input": request_dto.ai_task_inputs['text'],
                "speaker_id": speaker_id,
                "quality": request_dto.ai_task_inputs['zalo_config'].get('quality', 1),  # Default to 1
                "encode_type": request_dto.ai_task_inputs['zalo_config'].get('encode_type', 1),  # Default to MP3
                "speed": request_dto.ai_task_inputs['zalo_config'].get('speed', 1.0)
            }
            

            # Make API request
            response = requests.post(self.base_url, data=payload, headers=headers)
            response_json = response.json()

            if response_json["error_code"] != 0:
                request_dto.event_history[AIJobEvent.AI_RECEIVE_FROM_CLOUD_SERVICE.value] = AIJobEventStatus.FAILED.value
                raise Exception(f"Zalo API Error: {response_json['error_message']}")

            # Get audio URL and download content
            audio_url = response_json["data"]["url"]
            audio_response = requests.get(audio_url)
            DebugUtils.logger.debug(f"Audio URL: {audio_url}")

            if audio_response.status_code != 200:
                raise Exception(f"Failed to download audio: {audio_response.status_code}")

            request_dto.event_history[AIJobEvent.AI_RECEIVE_FROM_CLOUD_SERVICE.value] = AIJobEventStatus.COMPLETE.value
            DebugUtils.log_on_demand('zalo generate_voice', audio_response.status_code, toggle=False)
            
            # Return base64 encoded audio
            return base64.b64encode(audio_response.content).decode('utf-8')

        except Exception as err:
            if response_json:
                if response_json.get("error_message") and 'rate limit' in response_json["error_message"] and attempts < 5:
                    DebugUtils.logger.warning(f"Zalo API Error: {response_json['error_message']}")
                    backoff_time = random.randint(10, 90)
                    DebugUtils.logger.info(
                        f"Backing off for {backoff_time} seconds. Attempt {attempts+1}."
                    )
                    sleep(backoff_time)
                    return self.generate_voice(request_dto, attempts=attempts + 1)
            # Handle other types of exceptions
            ExceptionUtils.log_error_message(f"Unexpected error in generate_voice: {str(err)}")
            raise err

    def get_support_voices_from_config(self, language_code: str):
        """
        Reads and returns supported voices from the configuration file.
        """
        return VoiceConfigServices.get_support_voices_from_config(VoiceProvider.ZALO, language_code)

    def merge_and_enrich_voices(self, voices_dict: dict):
        """
        Merges and enriches the voices with gender information.
        """
        if not isinstance(voices_dict, dict):
            return []

        merged_voices = []
        for gender, voice_list in voices_dict.items():
            for voice in voice_list:
                voice['gender'] = gender
                merged_voices.append(voice)

        return merged_voices