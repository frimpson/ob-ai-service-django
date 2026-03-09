import traceback
import logging



class ExceptionUtils:
    logger = logging.getLogger('ai')

    @staticmethod
    def log_exception(exc):
        message =f"""Exception: {exc}"""
        

        message += traceback.format_exc()
        ExceptionUtils.logger.error(message)

    @staticmethod
    def log_error_message(message):
        messageOut =f"""Exception: {message}"""
        
        messageOut += traceback.format_exc()
        ExceptionUtils.logger.error(messageOut)


    @staticmethod
    def traceback(message):
            traceback.format_exc()