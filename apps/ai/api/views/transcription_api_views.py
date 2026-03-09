from rest_framework.decorators import api_view, parser_classes, authentication_classes
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.response import Response
from apps.ai.api.dtos.transcribe_audio_dto import TranscribeAudioDto, TranscriptionModel, TranscriptionResponseFormat
from apps.ai.services.groq_transcription_services import GroqTranscriptionServices
from apps.ai.services.iflytek_pronunciation_services import IFlytekPronunciationServices
from apps.ai.utils.exception_utils import ExceptionUtils
from apps.ai.authentications.custom_basic_auth import CustomBasicAuth

CHINESE_CODES = {'zh', 'zh_cn', 'zh-tw','yue', 'cm', 'cmn', 'cmn-tw', 'cmn-cn'}


def _is_chinese(language: str) -> bool:
    return False
    # return bool(language and language.lower() in CHINESE_CODES)


@api_view(['POST'])
@authentication_classes([CustomBasicAuth])
@parser_classes([MultiPartParser, FormParser])
def transcribe_audio(request):
    try:
        audio_file = request.FILES.get('file')
        if not audio_file:
            return Response({"error": "No file provided"}, status=400)

        dto = TranscribeAudioDto(
            file_content=audio_file.read(),
            model=request.data.get('model', TranscriptionModel.WHISPER_LARGE_V3),
            prompt=request.data.get('prompt'),
            response_format=request.data.get('response_format', TranscriptionResponseFormat.VERBOSE_JSON),
            language=request.data.get('language'),
            temperature=request.data.get('temperature')
        )

        if _is_chinese(dto.language):
            try:
                service = IFlytekPronunciationServices()
                result = service.transcribe_audio(dto)
                return Response(result)
            except Exception as e:
                ExceptionUtils.log_exception(e)

        try:
            service = GroqTranscriptionServices()
            result = service.transcribe_audio(dto)
            return Response({"text": result})
        except Exception as e:
            ExceptionUtils.log_exception(e)

        return Response({"text": None})

    except Exception as e:
        ExceptionUtils.log_exception(e)
        return Response({"error": str(e)}, status=500)
