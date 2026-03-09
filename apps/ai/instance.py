# from django.apps import apps
import os
from openai import OpenAI

class OpenAIInstance:
    _openai = None
    
    def __new__(cls):
        if cls._openai is None:
            api_key = os.getenv('OPENAI_API_KEY')
            
            if not api_key:
                raise Exception("Open AI api key is not set")
            
            cls._openai = OpenAI(api_key = api_key)
        return cls
    
    @staticmethod
    def instance():
        return OpenAIInstance.__new__(OpenAIInstance)
    
    @staticmethod
    def get_openai():
        return OpenAIInstance.instance()._openai
