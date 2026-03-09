import base64
import html
import json
import os
import boto3
from botocore.exceptions import ClientError

from apps.ai.api.dtos.request_data_dto import RequestDataDto
from apps.ai.constants.enums import AIJobEvent, AIJobEventStatus, VoiceProvider, WebhookEvent
from apps.ai.services.voice_config_services import VoiceConfigServices
from apps.ai.services.ai_job_response_services import AiJobResponseServices
from apps.ai.services.webhook_services import WebhookServices
from apps.ai.utils.debug_utils import DebugUtils
from apps.ai.utils.exception_utils import ExceptionUtils
from apps.ai.utils.file_reader_utils import FileReaderUtils


class PollyVoiceServices:

    def __init__(self):
        aws_access_key = os.getenv('AWS_ACCESS_KEY')
        aws_secret_key = os.getenv('AWS_SECRET_KEY')
        aws_region_name = os.getenv('AWS_REGION_NAME')

        self.polly = boto3.client(
            "polly",
            aws_access_key_id=aws_access_key,
            aws_secret_access_key=aws_secret_key,
            region_name=aws_region_name,
        )
        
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
                DebugUtils.log_on_demand('initiate_voice_generation', request_dto.ai_task_inputs, toggle=True)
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

    def _generate_voice_for_webhook_response(self, request_dto: RequestDataDto):
        """
        Generates the voice and returns it as encoded audio.
        """
        try:
            _generated_audio = self.generate_voice(request_dto=request_dto)

            encoded_audio = None
            if _generated_audio is not None:
                audio_bytes = _generated_audio.read()
                encoded_audio = base64.b64encode(audio_bytes)

            return encoded_audio
        except Exception as err:
            ExceptionUtils.log_exception(err)
            raise err

    def generate_voice(self, request_dto: RequestDataDto):
        """
        Calls Amazon Polly to generate audio content.
        """
        try:
            formatted_text = request_dto.ai_task_inputs['text']

            if request_dto.ai_task_inputs['polly_config']['text_type'] == "ssml":
                speed_rate = request_dto.ai_task_inputs['polly_config']['speed_rate']
                volume = request_dto.ai_task_inputs['polly_config']['volume']
                text = request_dto.ai_task_inputs['text']
                
                # Escape XML special characters in text content
                escaped_text = html.escape(text)
                
                # Build prosody tag - only include volume if not default
                if volume == "default":
                    formatted_text = f'<speak><prosody rate="{speed_rate}%">{escaped_text}</prosody></speak>'
                else:
                    formatted_text = f'<speak><prosody rate="{speed_rate}%" volume="{volume}">{escaped_text}</prosody></speak>'

            # Re-hydrate canonical voice config (engine/capabilities) from config file.
            # This avoids relying on whatever partial/mutated `ai_task_inputs["voice"]` may contain.
            language_code = (
                (request_dto.course_data or {}).get('courseLanguageCode')
                or (request_dto.metadata or {}).get('courseLanguageCode')
            )
            requested_voice_id = (
                (request_dto.ai_task_inputs or {}).get('voiceId')
                or (request_dto.ai_task_inputs.get('voice') or {}).get('voice_id')
                or (request_dto.ai_task_inputs.get('voice') or {}).get('name')
            )

            canonical_voice = None
            if language_code and requested_voice_id:
                canonical_voice = VoiceConfigServices.get_voice_by_provider(
                    VoiceProvider.POLLY,
                    language_code,
                    gender=None,
                    voice_id=requested_voice_id,
                )

            voice = canonical_voice or request_dto.ai_task_inputs.get('voice') or {}
            polly_cfg = request_dto.ai_task_inputs.get('polly_config') or {}

            # Keep request payload consistent with canonical voice (if found).
            request_dto.ai_task_inputs['voice'] = voice

            # Prefer engine in polly_config (if provided), else fall back to voice.engine.
            requested_engine = (
                polly_cfg.get('engine')
                or voice.get('engine')
                or 'standard'
            )
            requested_engine = str(requested_engine).strip().lower()

            # Candidate engines to try (first is requested, then fallbacks).
            candidates: list[str] = [requested_engine]
            if requested_engine != 'neural' and voice.get('neural_voice'):
                candidates.append('neural')
            if requested_engine != 'standard' and voice.get('standard_voice'):
                candidates.append('standard')

            # Always allow final fallback to standard to avoid hard failure.
            if 'standard' not in candidates:
                candidates.append('standard')

            last_err: Exception | None = None
            for engine in candidates:
                try:
                    # Keep payload consistent with engine actually used.
                    voice['engine'] = engine
                    polly_cfg['engine'] = engine
                    request_dto.ai_task_inputs['voice'] = voice
                    request_dto.ai_task_inputs['polly_config'] = polly_cfg

                    response = self.polly.synthesize_speech(
                        Text=formatted_text,
                        Engine=engine,
                        OutputFormat=polly_cfg['output_format'],
                        SampleRate=polly_cfg['sample_rate'],
                        TextType=polly_cfg['text_type'],
                        VoiceId=voice['name'],
                    )
                    return response.get("AudioStream")
                except ClientError as e:
                    last_err = e
                    err_code = (e.response or {}).get('Error', {}).get('Code', '')
                    err_msg = (e.response or {}).get('Error', {}).get('Message', '')
                    if err_code == 'ValidationException' and 'not supported in this region' in str(err_msg).lower():
                        aws_region_name = os.getenv('AWS_REGION_NAME')
                        DebugUtils.logger.warning(
                            f"Polly engine '{engine}' not supported in region '{aws_region_name}'. "
                            f"Voice='{voice.get('name')}', requested_engine='{requested_engine}'. Trying fallback."
                        )
                        continue
                    raise

            if last_err:
                raise last_err
            raise Exception("Polly synthesize_speech failed without an exception")

        except Exception as err:
            ExceptionUtils.log_exception(err)
            DebugUtils.log_on_demand('polly generate_voice error', request_dto.ai_task_inputs, toggle=True)
            raise err

    def get_support_voices_from_config(self, language_code: str):
        """
        Reads and returns supported voices from the configuration file.
        """
        try:
            voice_config = FileReaderUtils.read_voice_config(VoiceProvider.POLLY)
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
