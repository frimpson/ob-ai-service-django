import base64
import json
import os
from queue import Queue
import random
from time import sleep

import requests

from apps.ai.api.dtos.request_data_dto import RequestDataDto
from apps.ai.constants.enums import AIJobEvent, AIJobEventStatus, VoiceProvider, WebhookEvent
from apps.ai.services.ai_job_response_services import AiJobResponseServices
from apps.ai.services.voice_config_services import VoiceConfigServices
from apps.ai.services.webhook_services import WebhookServices
from apps.ai.utils.debug_utils import DebugUtils
from apps.ai.utils.exception_utils import ExceptionUtils


class ElevenLabsVoiceServices:
    generated_voice = None
    uuid_queue: Queue

    def __init__(self):
        self.api_key = os.getenv("ELEVENLABS_API_KEY")
        self.base_url = "https://api.elevenlabs.io/v1/text-to-speech"
        self.headers = {
            "Accept": "audio/mpeg",
            "Content-Type": "application/json",
            "xi-api-key": self.api_key,
        }
        self.uuid_queue = Queue()

    def response_running_status_to_webhook(
        self,
        request_dto: RequestDataDto,
        event: WebhookEvent = WebhookEvent.VOICE_GENERATED,
        webhook_url=None,
    ):
        """
        Notify the webhook about the current task status.
        """
        if not webhook_url:
            BE_host = os.getenv("URL_BE_NESTJS")
            webhook_url = f"{BE_host}/ai-job/webhook"

        WebhookServices.send_running_status_response_to_course_webhook(
            request_dto, type=event, webhook_url=webhook_url
        )
        self.uuid_queue.put(request_dto.assistant_data["currentUuid"])

    def initiate_voice_generation(self, request_dto: RequestDataDto):
        """
        Generates the voice and sends the result to the webhook.
        """
        BE_host = os.getenv("URL_BE_NESTJS")
        webhook_url = f"{BE_host}/ai-job/webhook"
        DebugUtils.log_on_demand("initiate_voice_generation", request_dto.type, toggle=False)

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
                    "ai_job": (
                        None,
                        json.dumps(completed_response.__to_dict__()),
                        "application/json",
                    ),
                    "audio": (None, _generated_voice, "audio/mpeg"),
                }
                WebhookServices.send_data_to_webhook(
                    files=response,
                    webhook_url=webhook_url,
                    label="response_generated_audio_result_to_webhook",
                )
            else:
                raise Exception("Generated voice is None")
        except Exception as e:
            ExceptionUtils.log_exception(e)
            # For now, we just fail. In the future we could fallback to another provider.
            # google_voice_queue.add_task(request_dto)
            failed_response = AiJobResponseServices.generate_failed_response(
                request_dto,
                type=request_dto.type,
                errorMessage=str(e),
            )
            WebhookServices.send_data_to_webhook(
                request_dto=failed_response,
                webhook_url=webhook_url,
                label="response_generated_audio_result_to_webhook error",
            )

    def _generate_voice_for_webhook_response(self, request_dto: RequestDataDto):
        """
        Generates the voice using ElevenLabs API and returns base64 encoded audio.
        """
        try:
            request_dto.event_history[AIJobEvent.AI_SEND_TO_CLOUD_SERVICE.value] = (
                AIJobEventStatus.COMPLETE.value
            )

            _generated_audio = self.generate_voice(request_dto=request_dto)

            DebugUtils.log_on_demand(
                "_generate_voice_for_webhook_response",
                "Generated audio from ElevenLabs",
                toggle=False,
            )
            return _generated_audio
        except Exception as err:
            ExceptionUtils.log_error_message(err)
            raise err

    def generate_voice(self, request_dto: RequestDataDto, attempts=0):
        """
        Calls ElevenLabs API to generate audio content.
        """

        try:
            voice = request_dto.ai_task_inputs["voice"]

            # Use elevenlabs_voice_id for API calls (the actual ElevenLabs voice ID)
            # voice_id is now our internal sequential ID (MALE_1, FEMALE_1, etc.)
            elevenlabs_voice_id = voice.get("elevenlabs_voice_id")
            if not elevenlabs_voice_id:
                # Fallback to voice_id for backward compatibility with existing voices
                elevenlabs_voice_id = voice.get("voice_id")
                if not elevenlabs_voice_id:
                    raise Exception(
                        "elevenlabs_voice_id or voice_id is required for ElevenLabs API"
                    )

            url = f"{self.base_url}/{elevenlabs_voice_id}"

            elevenlabs_config = request_dto.ai_task_inputs.get("elevenlabs_config", {})

            payload = {
                "text": request_dto.ai_task_inputs["text"],
                "model_id": elevenlabs_config.get("model_id", "eleven_multilingual_v2"),
                "voice_settings": {
                    "stability": elevenlabs_config.get("stability", 0.5),
                    "similarity_boost": elevenlabs_config.get("similarity_boost", 0.5),
                    "style": elevenlabs_config.get("style", 0.5),
                    "use_speaker_boost": elevenlabs_config.get("use_speaker_boost", True),
                },
            }

            DebugUtils.logger.debug(f"payload: {payload}")

            response = requests.post(url, json=payload, headers=self.headers)

            if response.status_code != 200:
                request_dto.event_history[AIJobEvent.AI_RECEIVE_FROM_CLOUD_SERVICE.value] = (
                    AIJobEventStatus.FAILED.value
                )
                try:
                    # Try to get error message from response
                    error_message = response.json().get("detail", {}).get("message", response.text)
                except:
                    error_message = response.text
                raise Exception(f"ElevenLabs API Error: {error_message}")

            request_dto.event_history[AIJobEvent.AI_RECEIVE_FROM_CLOUD_SERVICE.value] = (
                AIJobEventStatus.COMPLETE.value
            )
            DebugUtils.log_on_demand(
                "elevenlabs generate_voice", response.status_code, toggle=False
            )

            return base64.b64encode(response.content).decode("utf-8")

        except Exception as err:
            # Basic retry for rate limiting, can be improved.
            if "rate limit" in str(err).lower() and attempts < 5:
                DebugUtils.logger.warning(f"ElevenLabs API Error: {str(err)}")
                backoff_time = random.randint(10, 90)
                DebugUtils.logger.info(
                    f"Backing off for {backoff_time} seconds. Attempt {attempts + 1}."
                )
                sleep(backoff_time)
                return self.generate_voice(request_dto, attempts=attempts + 1)

            ExceptionUtils.log_error_message(f"Unexpected error in generate_voice: {str(err)}")
            raise err

    def get_support_voices_from_config(self, language_code: str):
        """
        Reads and returns supported voices from the configuration file.
        """
        return VoiceConfigServices.get_support_voices_from_config(
            VoiceProvider.ELEVENLABS, language_code
        )

    def merge_and_enrich_voices(self, voices_dict: dict):
        """
        Merges and enriches the voices with gender information.
        """
        if not isinstance(voices_dict, dict):
            return []

        merged_voices = []
        for gender, voice_list in voices_dict.items():
            for voice in voice_list:
                voice["gender"] = gender
                merged_voices.append(voice)

        return merged_voices
