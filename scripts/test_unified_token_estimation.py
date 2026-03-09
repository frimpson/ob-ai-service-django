"""
Integration smoke test for unified token estimation across all providers.

This script verifies that:
1. All providers use the unified TokenEstimationService
2. All providers return consistent token fields in ChatResponseDto
3. Token counts are reasonable and consistent
"""

import os
import django
import sys

# Setup Django environment
sys.path.append(os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'root.settings')
django.setup()

from apps.ai.api.ai_services.openai_chat_services import OpenAIChatService
from apps.ai.api.ai_services.anthropic_chat_services import AnthropicChatService
from apps.ai.api.ai_services.gemini_chat_services import GeminiChatService
from apps.ai.api.ai_services.groq_chat_services import GroqChatService
from apps.ai.api.ai_services.token_estimation_service import TokenEstimationService


def test_provider_token_estimation(service_class, provider_name):
    """Test token estimation for a provider."""
    print(f"\n{'='*60}")
    print(f"Testing {provider_name}")
    print('='*60)
    
    service = service_class()
    
    # Test prompt
    prompt = "Explain machine learning in one sentence."
    sys_prompt = "You are a helpful AI assistant."
    
    # Test single exchange estimation
    print(f"\n1. Testing estimate_tokens():")
    prompt_tokens = service.estimate_tokens(prompt, sys_prompt)
    print(f"   Prompt tokens: {prompt_tokens}")
    
    # Verify it's using unified service
    unified_tokens = TokenEstimationService.estimate_prompt_tokens(prompt, sys_prompt)
    print(f"   Unified service tokens: {unified_tokens}")
    print(f"   Match: {'✓' if prompt_tokens == unified_tokens else '✗'}")
    
    # Test conversation estimation
    print(f"\n2. Testing estimate_conversation_tokens():")
    conversation = [
        {"role": "user", "content": "Hello"},
        {"role": "assistant", "content": "Hi there!"},
        {"role": "user", "content": "How are you?"}
    ]
    conv_tokens = service.estimate_conversation_tokens(conversation, sys_prompt)
    print(f"   Conversation tokens: {conv_tokens}")
    
    # Verify unified service
    unified_conv_tokens = TokenEstimationService.estimate_conversation_prompt_tokens(
        conversation, sys_prompt
    )
    print(f"   Unified service tokens: {unified_conv_tokens}")
    print(f"   Match: {'✓' if conv_tokens == unified_conv_tokens else '✗'}")
    
    # Test max tokens calculation
    print(f"\n3. Testing get_max_tokens():")
    model = service.best_model
    max_output = service.get_max_tokens(model, prompt_tokens)
    print(f"   Model: {model}")
    print(f"   Max output tokens: {max_output}")
    print(f"   Estimated total: {prompt_tokens + max_output}")
    
    # Test context window
    print(f"\n4. Testing get_context_window():")
    context = service.get_context_window(model)
    print(f"   Context window: {context:,}")
    
    return {
        "provider": provider_name,
        "prompt_tokens": prompt_tokens,
        "max_output_tokens": max_output,
        "estimated_total": prompt_tokens + max_output,
        "context_window": context,
        "matches_unified": prompt_tokens == unified_tokens
    }


def test_chat_response_dto():
    """Test that ChatResponseDto includes new token fields."""
    print(f"\n{'='*60}")
    print("Testing ChatResponseDto with OpenAI (live call)")
    print('='*60)
    
    if not os.getenv('OPENAI_API_KEY'):
        print("⚠️  OPENAI_API_KEY not set, skipping live test")
        return None
    
    try:
        service = OpenAIChatService()
        conversation = [
            {"role": "user", "content": "Say 'Hello world' and nothing else."}
        ]
        
        response = service.chat(
            conversation_history=conversation,
            system_prompt="Be concise.",
            best=False
        )
        
        print(f"\n✓ Response received")
        print(f"   Response text: {response.response[:50]}...")
        print(f"   Prompt tokens: {response.prompt_tokens}")
        print(f"   Max output tokens: {response.max_output_tokens}")
        print(f"   Estimated tokens: {response.estimated_tokens}")
        print(f"   Model used: {response.model_used}")
        
        # Verify consistency
        total = response.prompt_tokens + response.max_output_tokens
        print(f"\n   Consistency check:")
        print(f"   - prompt + max_output = {total}")
        print(f"   - estimated_tokens = {response.estimated_tokens}")
        print(f"   - Match: {'✓' if total == response.estimated_tokens else '✗'}")
        
        return {
            "success": True,
            "prompt_tokens": response.prompt_tokens,
            "max_output_tokens": response.max_output_tokens,
            "estimated_tokens": response.estimated_tokens
        }
    except Exception as e:
        print(f"✗ Error: {e}")
        return {"success": False, "error": str(e)}


def main():
    """Run all smoke tests."""
    print("\n" + "="*60)
    print("UNIFIED TOKEN ESTIMATION SMOKE TEST")
    print("="*60)
    
    providers = [
        (OpenAIChatService, "OpenAI"),
        (AnthropicChatService, "Anthropic"),
        (GeminiChatService, "Gemini"),
        (GroqChatService, "Groq"),
    ]
    
    results = []
    for service_class, name in providers:
        try:
            result = test_provider_token_estimation(service_class, name)
            results.append(result)
        except Exception as e:
            print(f"✗ Error testing {name}: {e}")
            results.append({
                "provider": name,
                "error": str(e),
                "matches_unified": False
            })
    
    # Test live chat response
    chat_result = test_chat_response_dto()
    
    # Summary
    print(f"\n\n{'='*60}")
    print("SUMMARY")
    print('='*60)
    
    print("\nToken Estimation Consistency:")
    for result in results:
        provider = result.get("provider", "Unknown")
        matches = result.get("matches_unified", False)
        status = "✓" if matches else "✗"
        print(f"  {status} {provider:15} - {'Uses unified service' if matches else 'NOT using unified service'}")
    
    if chat_result and chat_result.get("success"):
        print(f"\nLive Chat Test:")
        print(f"  ✓ ChatResponseDto includes all new fields")
        print(f"    - prompt_tokens: {chat_result['prompt_tokens']}")
        print(f"    - max_output_tokens: {chat_result['max_output_tokens']}")
        print(f"    - estimated_tokens: {chat_result['estimated_tokens']}")
    
    all_match = all(r.get("matches_unified", False) for r in results)
    
    print(f"\n{'='*60}")
    if all_match:
        print("✓ ALL PROVIDERS USE UNIFIED TOKEN ESTIMATION")
    else:
        print("✗ SOME PROVIDERS NOT USING UNIFIED SERVICE")
    print('='*60)
    
    return all_match


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
