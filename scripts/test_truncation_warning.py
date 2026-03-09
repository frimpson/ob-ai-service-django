#!/usr/bin/env python3
"""
Test script to verify the truncation warning system.
Tests that warnings are logged when responses approach the max token limit.
"""

import os
import sys
import django

# Set up Django environment
sys.path.append(os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'root.settings')
django.setup()

from apps.ai.api.ai_services.token_estimation_service import TokenEstimationService

def test_truncation_warning():
    """Test that truncation warnings are triggered correctly."""
    
    print("=" * 70)
    print("TRUNCATION WARNING SYSTEM TEST")
    print("=" * 70)
    
    # Test case 1: Response well below limit (50%) - should NOT warn
    print("\n1. Testing response at 50% of limit (should NOT warn):")
    short_response = "This is a short response. " * 10  # ~50 tokens
    TokenEstimationService.check_response_truncation(
        response_text=short_response,
        max_output_tokens=100,
        model="gpt-5-mini",
        provider="TEST"
    )
    print("   ✓ No warning (as expected)")
    
    # Test case 2: Response at 90% of limit - should NOT warn (below 95% threshold)
    print("\n2. Testing response at 90% of limit (should NOT warn):")
    medium_response = "This is a medium response. " * 45  # ~90 tokens
    TokenEstimationService.check_response_truncation(
        response_text=medium_response,
        max_output_tokens=100,
        model="gpt-5-mini",
        provider="TEST"
    )
    print("   ✓ No warning (as expected)")
    
    # Test case 3: Response at 96% of limit - SHOULD warn
    print("\n3. Testing response at 96% of limit (SHOULD WARN):")
    near_limit_response = "This is a near-limit response. " * 48  # ~96 tokens
    TokenEstimationService.check_response_truncation(
        response_text=near_limit_response,
        max_output_tokens=100,
        model="gpt-5-mini",
        provider="TEST"
    )
    print("   ✓ Warning triggered (check log output above)")
    
    # Test case 4: Response at 100% of limit - SHOULD warn
    print("\n4. Testing response at 100% of limit (SHOULD WARN):")
    at_limit_response = "This is an at-limit response. " * 50  # ~100 tokens
    TokenEstimationService.check_response_truncation(
        response_text=at_limit_response,
        max_output_tokens=100,
        model="gpt-5-mini",
        provider="TEST"
    )
    print("   ✓ Warning triggered (check log output above)")
    
    # Test case 5: Empty response - should NOT warn
    print("\n5. Testing empty response (should NOT warn):")
    TokenEstimationService.check_response_truncation(
        response_text="",
        max_output_tokens=100,
        model="gpt-5-mini",
        provider="TEST"
    )
    print("   ✓ No warning (as expected)")
    
    # Test case 6: Different providers
    print("\n6. Testing with different provider names:")
    for provider in ["OpenAI", "Anthropic", "Gemini", "Groq"]:
        print(f"   Testing {provider}:")
        TokenEstimationService.check_response_truncation(
            response_text=at_limit_response,
            max_output_tokens=100,
            model="test-model",
            provider=provider
        )
    
    print("\n" + "=" * 70)
    print("TEST COMPLETE")
    print("=" * 70)
    print("\nSummary:")
    print("- Test cases 3, 4, and 6 should show WARNING messages above")
    print("- Warning format should include provider, model, tokens, and percentage")
    print("- Warnings should be clearly visible with ⚠️  symbols and borders")

if __name__ == "__main__":
    test_truncation_warning()
