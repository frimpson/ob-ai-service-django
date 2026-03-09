import pprint
import json
import traceback
import logging
from pathlib import Path

from apps.ai.api.dtos.request_data_dto import RequestDataDto

import os


class DebugUtils:
    logger = logging.getLogger('ai')
    
    @staticmethod
    def setup_file_logging():
        """Configure file logging to ./logs/debug.log when ENVIRONMENT == 'test'"""
        environment = os.getenv('ENVIRONMENT', '')
        
        if environment != 'test':
            return
        
        # Create logs directory
        logs_dir = Path('logs')
        logs_dir.mkdir(exist_ok=True)
        
        log_file = logs_dir / 'debug.log'
        
        # Delete existing log file if it exists
        if log_file.exists():
            log_file.unlink()
        
        # Create file handler
        file_handler = logging.FileHandler(str(log_file))
        file_handler.setLevel(logging.DEBUG)
        
        # Create formatter
        formatter = logging.Formatter('%(levelname)s %(asctime)s %(message)s')
        file_handler.setFormatter(formatter)
        
        # Add handler to logger
        DebugUtils.logger.addHandler(file_handler)
    

    
    @staticmethod
    def log_on_demand(heading: str, message1, message2=None, toggle: bool = False, trace: bool = False):
        if toggle:
            
            heading = f"|| {heading}   ||"
            message1_json=''
            message2=''
            footer= ''
            try:
                message1_json = json.dumps(message1, indent=3)

            except TypeError:
                message1_json = str(f" {message1} ")
            

            DebugUtils.logger.debug(f"{heading} \n{message1_json} \n{message2} \n{footer}")
            if trace:
                DebugUtils.logger.debug('===== Printing Stack ======')
                traceback.print_stack()
                DebugUtils.logger.debug('===========================')

    @staticmethod
    def event_history( request_dto: RequestDataDto, source:str, toggle: bool = False, details: bool = False,trace: bool = False):
        try: 
            if request_dto is None:
                return
            if toggle:
                header = 'Event History:'
                assistant_data = getattr(request_dto, 'assistant_data', None)
                event_history = getattr(request_dto, 'event_history', None)
                course_data = getattr(request_dto, 'course_data', None)
                metadata = getattr(request_dto, 'metadata', None)
                ai_task_inputs = getattr(request_dto, 'ai_task_inputs', None)
                task_id = metadata.get('taskId') if isinstance(metadata, dict) else None

                try:
                    history = json.dumps(event_history, indent=3)
                    assistant = json.dumps(assistant_data, indent=3)
                    course_data = json.dumps(course_data, indent=3)
                    metadata = json.dumps(metadata, indent=3)
                    ai_task_inputs = json.dumps(ai_task_inputs, indent=3)
                    

                    if request_dto.status != 'completed' and request_dto.status != 'running':
                        DebugUtils.logger.warning('Task Failed')
                        
                    DebugUtils.logger.debug(f"status: {request_dto.status} \ntype: {request_dto.type} \ntaskId: {task_id}" )
                    
                    if request_dto.status != 'completed' and request_dto.status != 'running' and details == True:
                        DebugUtils.logger.debug(f"source: {source}\nhistory: {history}\nassistant: {assistant}\ncourse: {course_data}\nmetadata: {metadata}\nai_task_inputs: {ai_task_inputs}")

                except TypeError:
                    print(str(request_dto.event_history))
                print('')
                if trace:
                    print('===== Printing Stack ======')
                    traceback.print_stack()
                    print('===========================')

                print('-----------------------------------')
                print('')
        except Exception as e: 
            print(str(e))
