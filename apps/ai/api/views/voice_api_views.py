import os

from django.http import HttpResponse
from rest_framework import status
from rest_framework.decorators import api_view, authentication_classes
from rest_framework.response import Response

from apps.ai.api.dtos.elevenlabs_generate_voice_dto import ElevenLabsGenerateVoiceDto
from apps.ai.api.dtos.google_generate_voice_dto import GoogleGenerateVoiceDto
from apps.ai.api.dtos.polly_generate_voice_dto import PollyGenerateVoiceDto, PollyVoiceEngine
from apps.ai.api.dtos.request_data_dto import RequestDataDto
from apps.ai.api.dtos.vbee_generate_voice_dto import VbeeGenerateVoiceDto
from apps.ai.api.dtos.zalo_generate_voice_dto import ZaloGenerateVoiceDto
from apps.ai.api.serializers.requests_serializer import RequestSerializer
from apps.ai.authentications.custom_basic_auth import CustomBasicAuth
from apps.ai.constants.enums import (
    AIJobEvent,
    AIJobEventStatus,
    VoiceProvider,
    WebhookEvent,
)
from apps.ai.queues import (
    elevenlabs_voice_queue,
    google_voice_queue,
    polly_voice_queue,
    vbee_voice_queue,
    zalo_voice_queue,
)
from apps.ai.services.ai_job_response_services import AiJobResponseServices
from apps.ai.services.voice_provider_services import VoiceProviderServices
from apps.ai.services.webhook_services import WebhookServices
from apps.ai.utils.debug_utils import DebugUtils
from apps.ai.utils.exception_utils import ExceptionUtils


def _failed_response(event_type, request_data, cause):
    BE_host = os.getenv("URL_BE_NESTJS")
    webhook_url = f"{BE_host}/ai-job/webhook"
    response = AiJobResponseServices.generate_failed_response(
        request_data, type=event_type, errorMessage=cause
    )

    WebhookServices.send_data_to_webhook(request_dto=response, webhook_url=webhook_url, label=cause)


def _validate_request(request_data):
    ai_task_inputs = request_data["ai_task_inputs"]
    assistant_data = request_data["assistant_data"]
    course_data = request_data["course_data"]
    if not ai_task_inputs:
        _failed_response(
            WebhookEvent.VOICE_GENERATED,
            request_data,
            "generate_voice missing ai_task_inputs",
        )
        return False
    if not assistant_data:
        _failed_response(
            WebhookEvent.VOICE_GENERATED,
            request_data,
            "generate_voice missing assistant_data",
        )
        return False
    if not course_data:
        _failed_response(
            WebhookEvent.VOICE_GENERATED,
            request_data,
            "generate_voice missing course_data",
        )
        return False

    language_code = course_data["courseLanguageCode"]
    if not language_code:
        _failed_response(
            WebhookEvent.VOICE_GENERATED,
            request_data,
            "generate_voice missing course_data.language code",
        )
        return False
    DebugUtils.log_on_demand("polly views _validate_request", ai_task_inputs, None, toggle=False)


    return True


def _process_polly(course_level: int, request_dto: RequestDataDto, voice):
    try:
        request_dto.event_history[AIJobEvent.RECEIVE_FROM_BE.value] = (
            AIJobEventStatus.COMPLETE.value
        )

        request_dto.ai_task_inputs["voice"] = voice

        # Align polly_config.engine with the selected voice's configured engine
        raw_engine = (voice or {}).get("engine", PollyVoiceEngine.STANDARD.value)
        normalized_engine = (
            str(raw_engine).strip().lower().replace("_", "-").replace(" ", "-")
        )
        if normalized_engine == "longform":
            normalized_engine = PollyVoiceEngine.LONG_FORM.value

        try:
            engine_enum = PollyVoiceEngine(normalized_engine)
        except ValueError:
            engine_enum = PollyVoiceEngine.STANDARD

        polly_config = PollyGenerateVoiceDto(engine=engine_enum)
        if course_level < 3:
            polly_config.speed_rate = 85

        request_dto.ai_task_inputs["polly_config"] = polly_config.__toDict__()

        polly_voice_queue.add_task(request_dto)

    except Exception as err:
        ExceptionUtils.log_exception(err)
        raise err


def _process_zalo(course_level: int, request_dto: RequestDataDto, voice):
    try:
        request_dto.event_history[AIJobEvent.RECEIVE_FROM_BE.value] = (
            AIJobEventStatus.COMPLETE.value
        )

        request_dto.ai_task_inputs["voice"] = voice

        zalo_config = ZaloGenerateVoiceDto()
        if course_level < 3:
            zalo_config.speed = 0.9

        request_dto.ai_task_inputs["zalo_config"] = zalo_config.__toDict__()

        zalo_voice_queue.add_task(request_dto)

    except Exception as err:
        ExceptionUtils.log_exception(err)
        raise err


def _process_vbee(course_level: int, request_dto: RequestDataDto, voice):
    try:
        request_dto.event_history[AIJobEvent.RECEIVE_FROM_BE.value] = (
            AIJobEventStatus.COMPLETE.value
        )

        request_dto.ai_task_inputs["voice"] = voice

        vbee_config = VbeeGenerateVoiceDto()
        if course_level < 3:
            vbee_config.speed = 0.9
        request_dto.ai_task_inputs["vbee_config"] = vbee_config.__toDict__()

        vbee_voice_queue.add_task(request_dto)

    except Exception as err:
        ExceptionUtils.log_exception(err)
        raise err


def _process_elevenlabs(course_level: int, request_dto: RequestDataDto, voice):
    try:
        request_dto.event_history[AIJobEvent.RECEIVE_FROM_BE.value] = (
            AIJobEventStatus.COMPLETE.value
        )

        request_dto.ai_task_inputs["voice"] = voice

        elevenlabs_config = ElevenLabsGenerateVoiceDto()
        request_dto.ai_task_inputs["elevenlabs_config"] = elevenlabs_config.__toDict__()

        elevenlabs_voice_queue.add_task(request_dto)

    except Exception as err:
        ExceptionUtils.log_exception(err)
        raise err


def _process_google(course_level, request_dto: RequestDataDto, voice):

    request_dto.event_history[AIJobEvent.RECEIVE_FROM_BE.value] = AIJobEventStatus.COMPLETE.value

    google_config = GoogleGenerateVoiceDto(voice["voice_id"])

    request_dto.ai_task_inputs["voice"] = voice
    request_dto.ai_task_inputs["google_config"] = google_config.__to_dict__()
    if course_level < 3:
        request_dto.speaking_rate = 0.9
    else:
        request_dto.speaking_rate = 1

    google_voice_queue.add_task(request_dto)


@api_view(["POST"])
# @profile
@authentication_classes([CustomBasicAuth])
def generate_voice(request):

    request_data = request.data
    if not _validate_request(request_data):
        return HttpResponse({}, status=status.HTTP_200_OK)
    serializer = RequestSerializer(data=request_data)

    if not serializer.is_valid():
        ExceptionUtils.log_error_message(serializer.errors)
        _failed_response(
            WebhookEvent.VOICE_GENERATED,
            request_data,
            f"generate_voice invalid serializer {serializer.errors}",
        )
        return HttpResponse({}, status=status.HTTP_200_OK)

    request_dto = serializer.create()

    course_data = request_dto.course_data
    ai_task_inputs = request_dto.ai_task_inputs
    language_code = course_data["courseLanguageCode"]
    voice_id = ai_task_inputs.get("voiceId")
    voice_provider_services = VoiceProviderServices()
    # Fallback logic if voiceId is missing
    if not voice_id:
        # Try to find a default voice
        available_voices = voice_provider_services.get_available_voices(language_code)
        
        all_voices = []
        if available_voices:
            if available_voices.get('female'):
                all_voices.extend(available_voices['female'])
            if available_voices.get('male'):
                all_voices.extend(available_voices['male'])
        
        if all_voices:
            # Pick a random voice
            import random
            selected_voice = random.choice(all_voices)
            voice_id = selected_voice['voice_id']
            # DebugUtils.logger.info(f"VoiceId missing. Auto-selected random voice: {voice_id} for {language_code}")
        
        if not voice_id:
            # If still no voice_id, default to generic fallback
            voice_id = 'FEMALE_1'
    DebugUtils.log_on_demand(
        "||| generate_voice request ai_task_inputs",
        request_dto.ai_task_inputs,
        toggle=False,
    )
    DebugUtils.log_on_demand(
        "||| generate_voice request metadata", request_dto.metadata, toggle=False
    )

    course_level = course_data.get("level")
    if not course_level:
        course_level = 3
    else:
        course_level = int(course_level)

    mediaTask = ai_task_inputs.get("mediaTask")

    voice_provider_services = VoiceProviderServices()
    voice = voice_provider_services.get_voice_from_provider(language_code, voice_id)
    if not voice:
        DebugUtils.logger.warning(f"_validate_requestNo voice available for {language_code}")
        _failed_response(
            WebhookEvent.VOICE_GENERATED,
            request.data,
            f"generate_voice invalid voice {voice_id}",
        )
        return HttpResponse({}, status=status.HTTP_200_OK)

    DebugUtils.log_on_demand("generate_voice voice_from_provider", voice, toggle=False)
    provider = voice.get("provider")
    DebugUtils.log_on_demand("generate_voice voice_from_provider", provider, toggle=False)


    if not voice or not provider:
        ExceptionUtils.log_error_message(f"_validate_request failed to get provider for {voice}")
        _failed_response(
            WebhookEvent.VOICE_GENERATED,
            request.data,
            f"generate_voice invalid voice {voice_id}",
        )
        return HttpResponse({}, status=status.HTTP_200_OK)

    DebugUtils.log_on_demand("generate_voice mediaTask", mediaTask, toggle=False)
    if provider.upper() == VoiceProvider.GOOGLE.value:
        _process_google(course_level, request_dto, voice)
    elif provider.upper() == VoiceProvider.POLLY.value:
        _process_polly(course_level, request_dto, voice)
    elif provider.upper() == VoiceProvider.ZALO.value:
        _process_zalo(course_level, request_dto, voice)
    elif provider.upper() == VoiceProvider.VBEE.value:
        _process_vbee(course_level, request_dto, voice)
    elif provider.upper() == VoiceProvider.ELEVENLABS.value:
        _process_elevenlabs(course_level, request_dto, voice)
    else:
        ExceptionUtils.log_error_message("_validate_request failed to get provider")
        _failed_response(
            WebhookEvent.VOICE_GENERATED,
            request.data,
            f"generate_voice invalid provider {provider}",
        )

    return HttpResponse({}, status=status.HTTP_200_OK, content_type="audio/mpeg")


@api_view(["GET"])
@authentication_classes([CustomBasicAuth])
def get_supported_voices(request):
    language_code = request.GET.get("language-code")
    try:
        supported_voices = {}
        voice_provider_services = VoiceProviderServices()
        supported_voices = voice_provider_services.get_available_voices(language_code)
        if not supported_voices:
            return Response(data={"data": []}, status=status.HTTP_200_OK)

        voices = voice_provider_services.merge_and_enrich_voices(supported_voices)
        return Response(data={"data": voices}, status=status.HTTP_200_OK)
    except Exception as e:
        ExceptionUtils.log_exception(e)
        DebugUtils.logger.warning("error when getting supported voices", e)
        return Response(data={"data": [], "error": str(e)}, status=status.HTTP_400_BAD_REQUEST)


@api_view(["GET"])
@authentication_classes([CustomBasicAuth])
def checkin(request):
    try:
        return Response(data={"data": "ok"}, status=status.HTTP_200_OK)
    except Exception as e:
        ExceptionUtils.log_exception(e)
        DebugUtils.logger.warning("error", e)
        return Response(data={"data": [], "error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
