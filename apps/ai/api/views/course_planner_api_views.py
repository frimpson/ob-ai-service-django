import re
import threading

from django.http import JsonResponse
import requests
from rest_framework import status
from rest_framework.decorators import api_view, authentication_classes
from rest_framework.response import Response
from apps.ai.services.course_planner_classroom_test_services import CoursePlannerClassroomTestServices
from rest_framework.response import Response
from apps.ai.api.serializers.requests_serializer import RequestSerializer
from apps.ai.authentications.custom_basic_auth import CustomBasicAuth
from apps.ai.constants.enums import WebhookEvent
from apps.ai.services.ai_job_response_services import AiJobResponseServices
from apps.ai.services.course_planner_pdf_services import CoursePlannerPdfServices
from apps.ai.services.course_planner_service import CoursePlannerServices
from apps.ai.services.webhook_services import WebhookServices
from apps.ai.utils.debug_utils import DebugUtils
from apps.ai.utils.exception_utils import ExceptionUtils


@api_view(["POST"])
@authentication_classes([CustomBasicAuth])
def generate_course_planner(request: requests.Request):
    DebugUtils.log_on_demand("generate_course_planner", request.data, toggle=False)
    serializer = RequestSerializer(data=request.data)

    if not serializer.is_valid():
        response = AiJobResponseServices.generate_failed_response(
            request_dto=request.data,
            type=WebhookEvent.COURSE_PLANNER_GENERATED,
            errorMessage=str(serializer.errors),
        )
        ExceptionUtils.log_error_message(f"generate_course_planner  {str(serializer.errors)}")

        WebhookServices.send_data_to_webhook(
            request_dto=response, label="generate_course_planner invalid serializer"
        )
        return JsonResponse({}, status=status.HTTP_200_OK)

    request_dto = serializer.create()

    course_planner_services = CoursePlannerServices(
        assistant_data=request_dto.assistant_data,
        instructional_language=request_dto.course_data["instructionalLanguageName"],
        lesson_count=request_dto.ai_task_inputs["lessonCount"],
        target_language=request_dto.course_data["courseLanguageName"],
        level=request_dto.course_data["level"],
        prompt=request_dto.ai_task_inputs["prompt"],
        usage=request_dto.course_data["usage"],
    )

    threading.Thread(
        target=course_planner_services.response_running_status_to_webhook,
        kwargs={"request_dto": request_dto, "type": WebhookEvent.COURSE_PLANNER_GENERATED},
    ).start()
    threading.Thread(
        target=course_planner_services.response_course_planner_result_to_webhook,
        kwargs={"request_dto": request_dto},
    ).start()

    return JsonResponse({}, status=status.HTTP_200_OK)


@api_view(["POST"])
@authentication_classes([CustomBasicAuth])
def generate_course_planner_lesson_content(request: requests.Request):
    DebugUtils.log_on_demand("generate_course_planner_lesson_content", request.data, toggle=False)
    serializer = RequestSerializer(data=request.data)

    if not serializer.is_valid():
        response = AiJobResponseServices.generate_failed_response(
            request_dto=request.data,
            type=WebhookEvent.COURSE_PLANNER_LESSON_CONTENT_GENERATED,
            errorMessage=str(serializer.errors),
        )
        ExceptionUtils.log_error_message(
            f"generate_course_planner_lesson_content  {str(serializer.errors)}"
        )

        WebhookServices.send_data_to_webhook(
            request_dto=response, label="generate_course_planner_lesson_content invalid serializer"
        )
        return JsonResponse({}, status=status.HTTP_200_OK)

    request_dto = serializer.create()

    course_planner_services = CoursePlannerServices(
        assistant_data=request_dto.assistant_data,
        instructional_language=request_dto.course_data["instructionalLanguageName"],
        target_language=request_dto.course_data["courseLanguageName"],
        lesson_count=0,
        level=request_dto.course_data["level"],
        prompt="",
        usage=request_dto.course_data["usage"],
    )

    threading.Thread(
        target=course_planner_services.response_running_status_to_webhook,
        kwargs={
            "request_dto": request_dto,
            "type": WebhookEvent.COURSE_PLANNER_LESSON_CONTENT_GENERATED,
        },
    ).start()
    threading.Thread(
        target=course_planner_services.response_course_planner_lesson_content_result_to_webhook,
        kwargs={"request_dto": request_dto},
    ).start()
    return JsonResponse({}, status=status.HTTP_200_OK)


@api_view(['POST'])
@authentication_classes([CustomBasicAuth])
def generate_course_planner_classroom_test(request: requests.Request):
    DebugUtils.log_on_demand('generate_course_planner_lesson_test', request.data, toggle=False)
    serializer = RequestSerializer(data = request.data)

    if not serializer.is_valid():
        response = AiJobResponseServices.generate_failed_response(
            request_dto = request.data, 
            type = request_dto.type,
            errorMessage = str(serializer.errors)
        )
        ExceptionUtils.log_error_message(f"generate_course_planner_lesson_test  {str(serializer.errors)}")
            
        WebhookServices.send_data_to_webhook(request_dto = response, label = 'generate_course_planner_lesson_test invalid serializer')
        return JsonResponse({}, status = status.HTTP_200_OK)
    
    request_dto = serializer.create()

    course_planner_classroom_test_services = CoursePlannerClassroomTestServices()
    
    threading.Thread(target = course_planner_classroom_test_services.response_running_status_to_webhook, kwargs = {'request_dto': request_dto, 'type': request_dto.type}).start()
    threading.Thread(target = course_planner_classroom_test_services.response_course_planner_lesson_test_result_to_webhook, kwargs = {'request_dto': request_dto }).start()

    return JsonResponse({}, status = status.HTTP_200_OK)

@api_view(["POST"])

@authentication_classes([CustomBasicAuth])
def generate_embedding(request: requests.Request):
    DebugUtils.log_on_demand("generate_embedding", request.data, toggle=False)
    serializer = RequestSerializer(data=request.data)

    if not serializer.is_valid():
        return Response(data={"data": None}, status=status.HTTP_400_BAD_REQUEST)

    request_dto = serializer.create()

    course_planner_services = CoursePlannerServices(
        assistant_data=request_dto.assistant_data,
        instructional_language="instructional_language",
        target_language="target_language",
        lesson_count=0,
        level=0,
        prompt="",
        usage="COURSE",
    )

    data = course_planner_services.response_embedding_result_with_retry(request_dto)
    return Response(data={"data": data}, status=status.HTTP_200_OK)


@api_view(["POST"])
@authentication_classes([CustomBasicAuth])
def generate_course_planner_dialogs(request: requests.Request):
    DebugUtils.log_on_demand("generate_course_planner_dialogs", request.data, toggle=False)
    serializer = RequestSerializer(data=request.data)
    if not serializer.is_valid():
        ExceptionUtils.log_error_message(
            f"generate_course_planner_dialogs  {str(serializer.errors)}"
        )
        return Response(data={"error": str(serializer.errors)}, status=status.HTTP_400_BAD_REQUEST)

    request_dto = serializer.create()

    course_planner_services = CoursePlannerServices(
        assistant_data=request_dto.assistant_data,
        instructional_language=request_dto.course_data["instructionalLanguageName"],
        target_language=request_dto.course_data["courseLanguageName"],
        lesson_count=0,
        level=request_dto.course_data["level"],
        prompt="",
        usage=request_dto.course_data["usage"],
    )

    try:
        result = course_planner_services.generate_course_planner_dialogs_result(request_dto)
        return Response(data={"data": result}, status=status.HTTP_200_OK)
    except Exception as e:
        ExceptionUtils.log_exception(e)
        return Response(data={"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(["GET"])
@authentication_classes([CustomBasicAuth])
def download_course_planner_pdf(request: requests.Request):
    DebugUtils.log_on_demand("download_course_planner_pdf", request.data, toggle=False)
    serializer = RequestSerializer(data=request.data)

    if not serializer.is_valid():
        ExceptionUtils.log_error_message(
            f"download_course_planner_pdf validation errors: {str(serializer.errors)}"
        )
        return Response(
            data={"error": "Invalid request data", "details": serializer.errors},
            status=status.HTTP_400_BAD_REQUEST,
        )

    try:
        # Create DTO from validated data
        request_dto = serializer.create()
        # Extract course planner structure from ai_task_inputs
        course_planner_data = request_dto.course_planner_data
        if not course_planner_data:
            return Response(
                data={"error": "Missing course_planner_data"}, status=status.HTTP_400_BAD_REQUEST
            )

        # Create PDF DTO with extracted data
        from apps.ai.api.dtos.course_planner_pdf_dto import CoursePlannerPdfDto

        pdf_dto = CoursePlannerPdfDto(
            course_planner_data=course_planner_data,
            metadata=request_dto.metadata,
            course_data=request_dto.course_data,
            assistant_data=request_dto.assistant_data,
        )
        # Initialize PDF service
        pdf_service = CoursePlannerPdfServices()

        # Generate PDF response
        pdf_response = pdf_service.generate_pdf_from_course_planner(pdf_dto)
        return pdf_response

    except Exception as e:
        ExceptionUtils.log_exception(e)
        return Response(
            data={"error": f"Failed to generate PDF: {str(e)}"},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )
        
@api_view(["GET"])
@authentication_classes([CustomBasicAuth])
def download_classroom_test_pdf(request: requests.Request):
    DebugUtils.log_on_demand("download_classroom_test_pdf", request.data, toggle=False)
    serializer = RequestSerializer(data=request.data)

    if not serializer.is_valid():
        ExceptionUtils.log_error_message(
            f"download_course_planner_pdf validation errors: {str(serializer.errors)}"
        )
        return Response(
            data={"error": "Invalid request data", "details": serializer.errors},
            status=status.HTTP_400_BAD_REQUEST,
        )

    try:
        # Create DTO from validated data
        request_dto = serializer.create()
        # Extract course planner structure from ai_task_inputs
        course_planner_data = request_dto.course_planner_data
        if not course_planner_data:
            return Response(
                data={"error": "Missing course_planner_data"}, status=status.HTTP_400_BAD_REQUEST
            )
        # Initialize PDF service
        pdf_service = CoursePlannerPdfServices()

        # Generate PDF response
        pdf_response = pdf_service.generate_pdf_from_classroom_test(request_dto)
        return pdf_response

    except Exception as e:
        ExceptionUtils.log_exception(e)
        return Response(
            data={"error": f"Failed to generate PDF: {str(e)}"},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

@api_view(['POST'])
@authentication_classes([CustomBasicAuth])
def process_document(request: requests.Request):
    serializer = RequestSerializer(data = request.data)

    if not serializer.is_valid():
        ExceptionUtils.log_error_message(f"process_document validation errors: {str(serializer.errors)}")
        return Response(data={"data": None}, status=status.HTTP_400_BAD_REQUEST)
    
    request_dto = serializer.create()

    course_planner_services = CoursePlannerServices(
        assistant_data = request_dto.assistant_data,
        instructional_language = 'instructional_language',
        target_language = 'target_language',
        lesson_count = 0,
        level = 0,
        prompt = '',
        usage = 'COURSE',
    )
    
    data = course_planner_services.process_document(request_dto)
    if data is None:
        return Response(data={"error": "Failed to process document"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    else:   
        return Response(data={"data": data}, status=status.HTTP_200_OK)