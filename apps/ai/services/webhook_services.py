import base64
import json
import os
import requests
import copy

from apps.ai.api.dtos.request_data_dto import RequestDataDto
from apps.ai.constants.enums import WebhookEvent
from apps.ai.services.ai_job_response_services import AiJobResponseServices

from apps.ai.utils.debug_utils import DebugUtils
from apps.ai.utils.exception_utils import ExceptionUtils

class WebhookServices:
    def __init__(self):
        return


    @staticmethod
    def send_data_to_webhook(request_dto: RequestDataDto = None, files=None, webhook_url=None, label='unspecified data'):

        def convert_keys_to_strings(obj):
            """Recursively convert all dictionary keys to strings and DTO objects to dicts."""
            # If object has __to_dict__ method, call it (handles DTO objects)
            if hasattr(obj, '__to_dict__') and callable(getattr(obj, '__to_dict__')):
                obj = obj.__to_dict__()
            
            if isinstance(obj, dict):
                return {str(key): convert_keys_to_strings(value) for key, value in obj.items()}
            elif isinstance(obj, list):
                return [convert_keys_to_strings(item) for item in obj]
            else:
                return obj
        response_data = None

        if request_dto and isinstance(request_dto, dict):

            response_data = convert_keys_to_strings(request_dto)
        elif request_dto is not None:
            response_data = convert_keys_to_strings(request_dto.__to_dict__())

    
        DebugUtils.log_on_demand(f"send_data_to_webhook {label}", webhook_url, toggle=False, trace=False)

        DebugUtils.event_history(request_dto, 'send_data_to_webhook',toggle=False)

        hashed_credentials = WebhookServices._get_BE_basic_auth_credentials()

        try:
            BE_host = os.getenv('URL_BE_NESTJS')
            if webhook_url is None:
                webhook_url = f'{BE_host}/courses/ai/webhook'

            requests.post(
                webhook_url,
                json=response_data,
                files=files,
                headers={'Authorization': f'Basic {hashed_credentials}'}
            )


        except Exception as e:
            ExceptionUtils.log_exception(e)
            DebugUtils.logger.error(f'send_data_to_webhook {e}' )  

            
    @staticmethod
    def _get_BE_basic_auth_credentials():
        be_basic_auth_credential = os.getenv('BE_NESTJS_API_BASIC_AUTH_CREDENTIAL')

        credentials = f'{be_basic_auth_credential}'
        hashed_credentials = base64.b64encode(credentials.encode('utf-8')).decode('utf-8')
        return hashed_credentials
    

            
    @staticmethod
    def send_running_status_response_to_course_webhook(request_data: RequestDataDto, type: WebhookEvent, data = {}, webhook_url = None):
        response = {}
       
        DebugUtils.log_on_demand('send_running_status_response_to_course_webhook', request_data, message2 = type, toggle=False, trace = False)
        
        try:
            BE_host = os.getenv('URL_BE_NESTJS')
            if webhook_url is None:
                webhook_url = f'{BE_host}/courses/ai/webhook' 
                
            response = AiJobResponseServices.generate_running_status_response(
                request_data,
                data = data,
                type = type
            )
            
        except Exception as e:
            ExceptionUtils.log_exception(e)
            response = AiJobResponseServices.generate_failed_response(
                request_data, 
                type = type,
                errorMessage = str(e)
            )
         
        WebhookServices.send_data_to_webhook(request_dto = response, webhook_url = webhook_url, label = 'send_running_status_response_to_course_webhook')


    @staticmethod
    def send_assistant_data_to_course_webhook(type: WebhookEvent, assistant_id, uuid, thread_id = None, core_thread_id = None, webhook_url = None):
        response = {}
        
        try:
            BE_host = os.getenv('URL_BE_NESTJS')
            if webhook_url is None:
                webhook_url = f'{BE_host}/courses/ai/webhook' 
                
            response = AiJobResponseServices.generate_running_status_response(
                {
                },
                data = {
                    'assistant_id': assistant_id,
                    'thread_id': thread_id,
                    'uuid': uuid,
                    'core_thread_id': core_thread_id
                },
                type = type
            )
            
        except Exception as e:
            ExceptionUtils.log_exception(e)
            response = AiJobResponseServices.generate_failed_response(
                {}, 
                type = type,
                errorMessage = str(e)
            )
         
        WebhookServices.send_data_to_webhook(request_dto = response, webhook_url = webhook_url, label = 'send_assistant_data_to_course_webhook')