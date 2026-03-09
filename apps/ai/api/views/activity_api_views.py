import os
from typing import List, Optional
from django.http import JsonResponse
import requests
import random
from rest_framework.response import Response
from rest_framework.decorators import api_view, authentication_classes
from rest_framework import status

from apps.ai.api.dtos.dialog_dto import DialogDto
from apps.ai.api.dtos.dialog_line_dto import DialogLineDto
from apps.ai.constants.enums import PromptType
from apps.ai.api.dtos.request_data_dto import RequestDataDto
from apps.ai.api.dtos.vocabulary_dto import VocabularyDto
from apps.ai.api.serializers.requests_serializer import RequestSerializer
from apps.ai.authentications.custom_basic_auth import CustomBasicAuth
from apps.ai.constants.enums import DrillType, WebhookEvent, AIJobEvent, AIJobEventStatus, Usage
from apps.ai.services.ai_job_response_services import AiJobResponseServices
from apps.ai.services.vocabulary_services import VocabularyServices
from apps.ai.services.webhook_services import WebhookServices
from apps.ai.utils.debug_utils import DebugUtils
from apps.ai.utils.dto_utils import create_vocabulary_dtos, _create_dialog_line_dtos
from apps.ai.utils.exception_utils import ExceptionUtils
from apps.ai.utils.course_usage_utils import is_skills_course, is_reading_course
from apps.ai.services.user_activity_services import UserActivityServices

def handle_common_drill_request(
    request_dto: RequestDataDto,
    drill_type: DrillType,
    prompt_type: PromptType,
    debug_label: str,
    handle_dialog: bool = False
) -> JsonResponse:
    """
    Common handler for all drill-related requests
    """
    try:
        DebugUtils.log_on_demand(debug_label, request_dto, toggle=False)
        
        request_dto.event_history[AIJobEvent.RECEIVE_FROM_BE.value] = AIJobEventStatus.COMPLETE.value
        DebugUtils.event_history(f'{debug_label} view', request_dto, toggle=False)
        
        vocabulary_services = VocabularyServices()
        vocab_dtos = create_vocabulary_dtos(request_dto.ai_task_inputs['vocabularies_for_generation'])
        
        if handle_dialog:
            lines_dtos = _create_dialog_line_dtos(request_dto.ai_task_inputs['dialog_lines'])
            vocabulary_services.handle_drills_for_dialog(
                lines=lines_dtos,
                request_dto=request_dto,
                drill_type=drill_type,
                prompt_type=prompt_type
            )
        else:
            vocabulary_services.handle_drills_for_vocabulary(
                vocabularies=vocab_dtos,
                request_dto=request_dto,
                drill_type=drill_type,
                prompt_type=prompt_type
            )
            
        return JsonResponse({}, status=status.HTTP_200_OK)
        
    except Exception as e:
        ExceptionUtils.log_exception(e)
        return JsonResponse({}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
def serialize_request(request:requests.Request, debug_label:str, webhook_event: WebhookEvent) -> RequestDataDto:
    try:
        serializer = RequestSerializer(data=request.data)
        
        if not serializer.is_valid():
            BE_host = os.getenv('URL_BE_NESTJS')
            webhook_url = f'{BE_host}/ai-job/webhook'
            
            response = AiJobResponseServices.generate_failed_response(
                request_dto=request.data,
                type=webhook_event,
                errorMessage=str(serializer.errors)
            )
            WebhookServices.send_data_to_webhook(
                request_dto=response,
                webhook_url=webhook_url,
                label=f'{debug_label} invalid serializer'
            )
            ExceptionUtils.log_error_message(f"Error serializing request: {serializer.errors}")
            raise Exception(f"Error serializing request: {serializer.errors}")
        
        request_dto = serializer.create()
        return request_dto
    except Exception as err:
        raise err
    


# Route handlers
@api_view(['POST'])
@authentication_classes([CustomBasicAuth])
def generate_vocab_multiple_choice(request: requests.Request):
    request_dto = serialize_request(request, 'generate_vocab_multiple_choice', WebhookEvent.MULTIPLE_CHOICES_AUGMENTED)
    usage = request_dto.course_data['usage']
    if is_skills_course(usage):
        prompt_type = PromptType.SKILLS_MULTIPLE_CHOICES_READING
    else:
        prompt_type = PromptType.MULTIPLE_CHOICES_READING
    
    return handle_common_drill_request(
        request_dto=request_dto,
        drill_type=DrillType.MULTIPLE_CHOICES,
        prompt_type=prompt_type,
        debug_label='generate_vocab_multiple_choice'
    )

# Route handlers
@api_view(['POST'])
@authentication_classes([CustomBasicAuth])
def generate_dialog_multiple_choice(request: requests.Request):
    request_dto = serialize_request(request, 'generate_vocab_multiple_choice', WebhookEvent.MULTIPLE_CHOICES_AUGMENTED)
    usage = request_dto.course_data['usage']
    
    if is_skills_course(usage):
        prompt_type = PromptType.SKILLS_MULTIPLE_CHOICES_READING_DIALOG
    else:
        prompt_type = PromptType.MULTIPLE_CHOICES_READING_DIALOG
    
    return handle_common_drill_request(
        request_dto=request_dto,
        drill_type=DrillType.MULTIPLE_CHOICES,
        prompt_type=prompt_type,
        debug_label='generate_vocab_multiple_choice',
        handle_dialog=True
    )

@api_view(['POST'])
@authentication_classes([CustomBasicAuth])
def generate_listening_multiple_choice(request: requests.Request):
    request_dto = serialize_request(request, 'generate_listening_multiple_choice', WebhookEvent.LISTENING_MULTIPLE_CHOICES_AUGMENTED)

    return handle_common_drill_request(
        request_dto=request_dto,
        drill_type=DrillType.LISTENING_MULTIPLE_CHOICES,
        prompt_type=PromptType.MULTIPLE_CHOICES_LISTENING,
        debug_label='generate_listening_multiple_choice',
        handle_dialog=True
    )
    
@api_view(['POST'])
@authentication_classes([CustomBasicAuth])
def generate_listening_comprehension_multiple_choice(request: requests.Request):
    request_dto = serialize_request(request, 'generate_listening_multiple_choice', WebhookEvent.LISTENING_MULTIPLE_CHOICES_AUGMENTED)

    return handle_common_drill_request(
        request_dto=request_dto,
        drill_type=DrillType.LISTENING_MULTIPLE_CHOICES,
        prompt_type=PromptType.MULTIPLE_CHOICES_LISTENING_COMPREHENSION,
        debug_label='generate_listening_multiple_choice',
        handle_dialog=True
    )

@api_view(['POST'])
@authentication_classes([CustomBasicAuth])
def generate_syntax_flashcards(request: requests.Request):
    request_dto = serialize_request(request, 'generate_syntax_flashcards', WebhookEvent.MULTIPLE_CHOICES_AUGMENTED)
    usage = request_dto.course_data['usage']
    if is_skills_course(usage):
        prompt_type = PromptType.SKILLS_FLASH_CARD_FACTS
    else:
        prompt_type = PromptType.FLASH_CARD_SYNTAX
    
    lines = request_dto.ai_task_inputs['dialog_lines']
    if lines:
        random.shuffle(lines)
    
    return handle_common_drill_request(
        request_dto=request_dto,
        drill_type=DrillType.FLASH_CARD,
        prompt_type=prompt_type,
        debug_label='generate_syntax_flashcards',
        handle_dialog=True
    )

@api_view(['POST'])
@authentication_classes([CustomBasicAuth])
def generate_spoken_answer(request: requests.Request):
    request_dto = serialize_request(request, 'generate_spoken_answer', WebhookEvent.SPOKEN_ANSWER_GENERATED)
    usage = request_dto.course_data['usage']
    if is_skills_course(usage):
        prompt_type = PromptType.SKILLS_SPOKEN_EXPECTED_ANSWER
    elif is_reading_course(usage):
        prompt_type = PromptType.READING_SPOKEN_EXPECTED_ANSWER
    else:
        prompt_type = PromptType.SPOKEN_ANSWER

    return handle_common_drill_request(
        request_dto=request_dto,
        drill_type=DrillType.SPOKEN_ANSWER,
        prompt_type=prompt_type,
        debug_label='generate_spoken_answer',
        handle_dialog=True
    )

@api_view(['POST'])
@authentication_classes([CustomBasicAuth])
def generate_spoken_expected_answer(request: requests.Request):
    request_dto = serialize_request(request, 'generate_spoken_expected_answer', WebhookEvent.SPOKEN_ANSWER_GENERATED)
    usage = request_dto.course_data['usage']
    if is_skills_course(usage):
        prompt_type = PromptType.SKILLS_SPOKEN_EXPECTED_ANSWER
    else:
        prompt_type = PromptType.SPOKEN_EXPECTED_ANSWER

    return handle_common_drill_request(
        request_dto=request_dto,
        drill_type=DrillType.SPOKEN_ANSWER,
        prompt_type=prompt_type,
        debug_label='generate_spoken_expected_answer',
        handle_dialog=True
    )

@api_view(['POST'])
@authentication_classes([CustomBasicAuth])
def generate_speaking_analyzer(request: requests.Request):
    request_dto = serialize_request(request, 'generate-speaking_analyzer', WebhookEvent.SPEAKING_ANALYZER_GENERATED)
    usage = request_dto.course_data['usage']
    if is_skills_course(usage):
        prompt_type = PromptType.SKILLS_SPEAKING_ANALYZER_SENTENCE
    else:
        prompt_type = PromptType.SPEAKING_ANALYZER_SENTENCE 

    return handle_common_drill_request(
        request_dto=request_dto,
        drill_type=DrillType.SPEAKING_ANALYZER,
        prompt_type=prompt_type,
        debug_label='generate_speaking_analyzer',
        handle_dialog=True
    )


@api_view(['POST'])
@authentication_classes([CustomBasicAuth])
def generate_true_false(request: requests.Request):
    request_dto = serialize_request(request, 'generate_true_false', WebhookEvent.TRUE_FALSE_GENERATED,)
    usage = request_dto.course_data['usage']
    if is_skills_course(usage):
        prompt_type = PromptType.SKILLS_TRUE_FALSE_READING
    else:
        prompt_type = PromptType.TRUE_FALSE_READING

    return handle_common_drill_request(
        request_dto=request_dto,
        drill_type=DrillType.TRUE_FALSE,
        prompt_type=prompt_type,
        debug_label='generate_true_false',
        handle_dialog=False
    )
 
@api_view(['POST'])
@authentication_classes([CustomBasicAuth])   
def writing_advisor_evaluated(request: requests.Request):
    request_dto = serialize_request(request, 'writing_advisor_evaluated', WebhookEvent.WRITING_ADVISOR_EVALUATED)
    ai_services = UserActivityServices()
    response = ai_services.evaluate_writing(request_dto)
    return JsonResponse(response, status=status.HTTP_200_OK)

@api_view(['POST'])
@authentication_classes([CustomBasicAuth])   
def writing_advisor_topic(request: requests.Request):
    request_dto = serialize_request(request, 'writing_advisor_topic', WebhookEvent.WRITING_ADVISOR_EVALUATED)
    ai_services = UserActivityServices()
    response = ai_services.get_writing_topic(request_dto)
    return JsonResponse(response, status=status.HTTP_200_OK)
    
@api_view(['POST'])
@authentication_classes([CustomBasicAuth])   
def speaking_evaluated(request: requests.Request):
    request_dto = serialize_request(request, 'speaking_evaluated', WebhookEvent.SPEAKING_EVALUATED)
    ai_services = UserActivityServices()
    response = ai_services.evaluate_speaking(request_dto)
    return JsonResponse(response, status=status.HTTP_200_OK)

@api_view(['POST'])
@authentication_classes([CustomBasicAuth])   
def speaking_analyzer(request: requests.Request):
    request_dto = serialize_request(request, 'speaking_evaluated', WebhookEvent.SPEAKING_EVALUATED)
    ai_services = UserActivityServices()
    response = ai_services.speaking_analyzer(request_dto)
    return JsonResponse(response, status=status.HTTP_200_OK, safe=False)

@api_view(['POST'])
@authentication_classes([CustomBasicAuth])   
def spoken_answer(request: requests.Request):
    request_dto = serialize_request(request, 'speaking_evaluated', WebhookEvent.SPOKEN_ANSWER_EVALUATED)
    ai_services = UserActivityServices()
    response = ai_services.evaluate_spoken_answer(request_dto)
    return JsonResponse(response, status=status.HTTP_200_OK, safe=False)

@api_view(['POST'])
@authentication_classes([CustomBasicAuth])   
def spoken_expected_answer(request: requests.Request):
    request_dto = serialize_request(request, 'speaking_evaluated', WebhookEvent.SPOKEN_EXPECTED_ANSWER_EVALUATED)
    ai_services = UserActivityServices()
    response = ai_services.evaluate_spoken_expected_answer(request_dto)
    return JsonResponse(response, status=status.HTTP_200_OK, safe=False)

@api_view(['POST'])
@authentication_classes([CustomBasicAuth])
def generate_true_false_dialog(request: requests.Request):
    request_dto = serialize_request(request, 'generate_dialog_true_false', WebhookEvent.TRUE_FALSE_GENERATED,)
    usage = request_dto.course_data['usage']
    if is_skills_course(usage):
        prompt_type = PromptType.SKILLS_TRUE_FALSE_DIALOG
    else:
        prompt_type = PromptType.TRUE_FALSE_DIALOG

    return handle_common_drill_request(
        request_dto=request_dto,
        drill_type=DrillType.TRUE_FALSE,
        prompt_type=prompt_type,
        debug_label='generate_dialog_true_false',
        handle_dialog=True
    )

       
@api_view(['POST'])
@authentication_classes([CustomBasicAuth])
def generate_matching(request: requests.Request):
    request_dto = serialize_request(request, 'generate_matching', WebhookEvent.MATCHING_GENERATED,)
    prompt_type = PromptType.MATCHING

    return handle_common_drill_request(
        request_dto=request_dto,
        drill_type=DrillType.MATCHING,
        prompt_type=prompt_type,
        debug_label='generate_matching',
        handle_dialog=False
    )

