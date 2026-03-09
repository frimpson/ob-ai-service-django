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
from apps.ai.utils.debug_utils import DebugUtils
from apps.ai.utils.exception_utils import ExceptionUtils
from apps.ai.utils.file_reader_utils import FileReaderUtils
from apps.ai.utils.vbee_connect import VbeeConnect
from apps.ai.queues import zalo_voice_queue

class VbeeVoiceServices:
    generated_voice = None
    uuid_queue: Queue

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
        DebugUtils.log_on_demand('Vbee service initiate_voice_generation', request_dto.type, toggle=False)

        try:
            # Generate the voice and store the result
            _generated_voice = self._generate_voice_for_webhook_response(request_dto=request_dto)
            DebugUtils.log_on_demand('Vbee service got voice', request_dto.type, toggle=False)

            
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
            raise e

    def _generate_voice_for_webhook_response(self, request_dto: RequestDataDto):
        """
        Generates the voice using Vbee API and returns base64 encoded audio.
        """
        try:
            request_dto.event_history[AIJobEvent.AI_SEND_TO_CLOUD_SERVICE.value] = AIJobEventStatus.COMPLETE.value

            _generated_audio = self.generate_voice(request_dto=request_dto)
            
            DebugUtils.log_on_demand('_generate_voice_for_webhook_response', _generated_audio, toggle=False)
            return _generated_audio
        except Exception as err:
            ExceptionUtils.log_error_message(err)
            raise err
        
    def _voice_id_transform(self, voice_id: str):
        if voice_id == "MALE_1":
            return "sg_male_trungkien_vdts_48k-fhg"
        elif voice_id == "FEMALE_1":
            return "hn_female_ngochuyen_full_48k-fhg"
        else:
            return voice_id

    def generate_voice(self, request_dto: RequestDataDto, attempts = 0):
        """
        Calls Vbee API to generate audio content.
        """
        
        response_json = None

        try:
            # Prepare payload from request_dto
            voice = request_dto.ai_task_inputs['voice']
            voice_id = self._voice_id_transform(voice['voice_id'])
            DebugUtils.log_on_demand('vbee generate_voice', voice_id, toggle=False)
            vbee_config = request_dto.ai_task_inputs.get('vbee_config', None)
            speed = 1
            if vbee_config:
                speed=vbee_config.get('speed', 1)

            audio = VbeeConnect.text_to_speech(request_dto.ai_task_inputs['text'], voice_id=voice_id, speed=speed)

            request_dto.event_history[AIJobEvent.AI_RECEIVE_FROM_CLOUD_SERVICE.value] = AIJobEventStatus.COMPLETE.value
            DebugUtils.log_on_demand('vbee generate_voice', 'audio data received', toggle=False)
            
            # Return base64 encoded audio
            if audio is None:
                raise Exception("Audio is None")
            return base64.b64encode(audio).decode('utf-8')

        except Exception as err:
            if response_json:
                if response_json.get("error_message") and 'rate limit' in response_json["error_message"] and attempts < 5:
                    DebugUtils.logger.warning(f"Vbee API Error: {response_json['error_message']}")
                    backoff_time = random.randint(10, 90)
                    DebugUtils.logger.info(
                        f"Backing off for {backoff_time} seconds. Attempt {attempts+1}."
                    )
                    sleep(backoff_time)
                    return self.generate_voice(request_dto, attempts=attempts + 1)
            # Handle other types of exceptions
            ExceptionUtils.log_error_message(f"Unexpected error in vbee generate_voice: {str(err)}")
            raise err

    def get_support_voices_from_config(self, language_code: str):
        """
        Reads and returns supported voices from the configuration file.
        """
        try:
            voice_config = FileReaderUtils.read_voice_config(VoiceProvider.VBEE)
            return voice_config.get(language_code, None)
        except Exception as e:
            ExceptionUtils.log_exception(e)
            return None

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