
import os
import django
import sys

# Setup Django environment
sys.path.append(os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'root.settings')
django.setup()

from apps.ai.constants.enums import AiProvider
from apps.ai.api.ai_services.ai_management_services import AiManagementServices
from apps.ai.api.ai_services.groq_chat_services import GroqChatService

def test_groq_direct():
    print("Testing GroqChatService direct call...")
    service = GroqChatService()
    try:
        response = service.single_exchange("Explain quantum computing in one sentence.", "You are a physics expert.")
        print(f"Direct Response: {response}")
    except Exception as e:
        print(f"Direct Call Failed: {e}")

def test_ai_management_integration():
    print("\nTesting AiManagementServices integration...")
    service = AiManagementServices()
    try:
        response = service.single_exchange(
            built_prompt="Explain black holes in one sentence.", 
            system_prompt="You are a physics expert.",
            aiProvider=AiProvider.GROQ
        )
        print(f"Management Response: {response}")
    except Exception as e:
        print(f"Management Integration Failed: {e}")

if __name__ == "__main__":
    if not os.getenv('GROQ_API_KEY'):
        print("WARNING: GROQ_API_KEY not found in environment variables.")
    
    test_groq_direct()
    test_ai_management_integration()
