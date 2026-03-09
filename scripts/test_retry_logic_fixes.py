#!/usr/bin/env python3
"""
Test script to verify retry logic fixes in AiManagementServices.single_exchange

Tests:
1. Provider dispatch safety (no NameError on OPENAI)
2. Consistent retry counting for both failure modes (exception vs empty result)
3. Terminal failure raises explicit exception (not None)
4. Log messages show correct next provider
"""

import os
import sys
import django
from unittest.mock import MagicMock, patch
from typing import Optional

# Set up Django environment
sys.path.append(os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'root.settings')
django.setup()

from apps.ai.api.ai_services.ai_management_services import AiManagementServices
from apps.ai.constants.enums import AiProvider


def test_openai_dispatch_no_name_error():
    """Test that OPENAI provider can be dispatched without NameError."""
    print("\n" + "=" * 70)
    print("TEST 1: OPENAI Dispatch Safety (No NameError)")
    print("=" * 70)
    
    service = AiManagementServices()
    
    # Mock all provider services to return a valid response
    with patch.object(service, '_get_services') as mock_get_services:
        mock_openai = MagicMock()
        mock_openai.single_exchange.return_value = "Mock OpenAI response"
        
        mock_get_services.return_value = {
            'openai': mock_openai,
            'anthropic': MagicMock(),
            'gemini': MagicMock(),
            'groq': MagicMock(),
        }
        
        try:
            result = service.single_exchange(
                built_prompt="Test prompt",
                system_prompt="Test system",
                aiProvider=AiProvider.OPENAI,
                best=False,
                attempts=0
            )
            
            if result == "Mock OpenAI response":
                print("✅ PASS: OPENAI provider dispatched successfully")
                print("   No NameError encountered")
                return True
            else:
                print(f"❌ FAIL: Unexpected result: {result}")
                return False
                
        except NameError as e:
            print(f"❌ FAIL: NameError encountered: {e}")
            return False
        except Exception as e:
            print(f"⚠️  Unexpected error: {e}")
            return False


def test_consistent_retry_counting():
    """Test that retry attempts are counted consistently for both failure modes."""
    print("\n" + "=" * 70)
    print("TEST 2: Consistent Retry Counting")
    print("=" * 70)
    
    service = AiManagementServices()
    
    # Test empty result path - track service calls, not recursive single_exchange calls
    print("\nTesting empty result failure path:")
    with patch.object(service, '_get_services') as mock_get_services:
        mock_services = {
            'openai': MagicMock(),
            'anthropic': MagicMock(),
            'gemini': MagicMock(),
            'groq': MagicMock(),
        }
        
        # All services return empty string
        for mock_service in mock_services.values():
            mock_service.single_exchange.return_value = ""
        
        mock_get_services.return_value = mock_services
        
        try:
            service.single_exchange(
                built_prompt="Test",
                system_prompt="Test",
                aiProvider=AiProvider.OPENAI,
                best=False,
                attempts=0
            )
        except RuntimeError as e:
            empty_error_message = str(e)
            print(f"   Terminal error: {empty_error_message}")
    
    # Test exception path
    print("\nTesting exception failure path:")
    with patch.object(service, '_get_services') as mock_get_services:
        mock_services = {
            'openai': MagicMock(),
            'anthropic': MagicMock(),
            'gemini': MagicMock(),
            'groq': MagicMock(),
        }
        
        # All services raise exception
        for mock_service in mock_services.values():
            mock_service.single_exchange.side_effect = Exception("Mock error")
        
        mock_get_services.return_value = mock_services
        
        try:
            service.single_exchange(
                built_prompt="Test",
                system_prompt="Test",
                aiProvider=AiProvider.OPENAI,
                best=False,
                attempts=0
            )
        except RuntimeError as e:
            exception_error_message = str(e)
            print(f"   Terminal error: {exception_error_message}")
    
    # Compare - both should report "after 2 attempts" since we start at 0 and allow up to attempts < 2
    print("\nComparison:")
    print(f"   Empty result error: {empty_error_message}")
    print(f"   Exception error: {exception_error_message}")
    
    # Both should fail after 2 attempts
    if "after 2 attempts" in empty_error_message and "after 2 attempts" in exception_error_message:
        print("✅ PASS: Both failure modes exhausted after 2 attempts")
        return True
    else:
        print("❌ FAIL: Retry counts differ between failure modes")
        return False


def test_terminal_failure_raises_exception():
    """Test that exhausted retries raise an explicit exception."""
    print("\n" + "=" * 70)
    print("TEST 3: Terminal Failure Raises Exception")
    print("=" * 70)
    
    service = AiManagementServices()
    
    # Mock all services to return empty results (triggers retry exhaustion)
    with patch.object(service, '_get_services') as mock_get_services:
        mock_services = {
            'openai': MagicMock(),
            'anthropic': MagicMock(),
            'gemini': MagicMock(),
            'groq': MagicMock(),
        }
        
        for mock_service in mock_services.values():
            mock_service.single_exchange.return_value = ""
        
        mock_get_services.return_value = mock_services
        
        result = None
        exception_raised = False
        exception_message = ""
        
        try:
            result = service.single_exchange(
                built_prompt="Test prompt",
                system_prompt="Test system",
                aiProvider=AiProvider.OPENAI,
                best=False,
                attempts=0
            )
        except RuntimeError as e:
            exception_raised = True
            exception_message = str(e)
        
        print(f"\nResult: {result}")
        print(f"Exception raised: {exception_raised}")
        print(f"Exception message: {exception_message}")
        
        if exception_raised and result is None:
            print("✅ PASS: Terminal failure raises explicit RuntimeError")
            print("   No silent None return")
            return True
        elif result is None and not exception_raised:
            print("❌ FAIL: Terminal failure returned None without raising exception")
            return False
        else:
            print("❌ FAIL: Unexpected behavior")
            return False


def test_provider_fallback_sequence():
    """Test that provider fallback follows expected sequence by tracking service calls."""
    print("\n" + "=" * 70)
    print("TEST 4: Provider Fallback Sequence")
    print("=" * 70)
    
    service = AiManagementServices()
    
    # Map each provider to the expected sequence of services that get called
    # Starting provider -> sequence of providers tried (3 attempts total: 0, 1, 2)
    expected_sequences = {
        AiProvider.OPENAI: ['openai', 'anthropic', 'groq'],
        AiProvider.ANTHROPIC: ['anthropic', 'groq', 'anthropic'],
        AiProvider.GEMINI: ['gemini', 'openai', 'anthropic'],
        AiProvider.GROQ: ['groq', 'anthropic', 'groq'],
    }
    
    all_pass = True
    
    for start_provider, expected_service_names in expected_sequences.items():
        print(f"\nTesting sequence starting with {start_provider.name}:")
        print(f"   Expected services: {expected_service_names}")
        
        with patch.object(service, '_get_services') as mock_get_services:
            called_services = []
            mock_services = {}
            
            for service_name in ['openai', 'anthropic', 'gemini', 'groq']:
                mock_service = MagicMock()
                
                # Track when this service is called
                def make_tracker(name):
                    def tracker(*args, **kwargs):
                        called_services.append(name)
                        return ""  # Return empty to trigger retry
                    return tracker
                
                mock_service.single_exchange = make_tracker(service_name)
                mock_services[service_name] = mock_service
            
            mock_get_services.return_value = mock_services
            
            try:
                service.single_exchange(
                    built_prompt="Test",
                    system_prompt="Test",
                    aiProvider=start_provider,
                    best=False,
                    attempts=0
                )
            except RuntimeError:
                pass  # Expected
            
            print(f"   Actual services:   {called_services}")
            
            if called_services == expected_service_names:
                print("   ✅ Sequence matches")
            else:
                print("   ❌ Sequence mismatch")
                all_pass = False
    
    if all_pass:
        print("\n✅ PASS: All provider fallback sequences correct")
        return True
    else:
        print("\n❌ FAIL: Some sequences incorrect")
        return False


def main():
    """Run all retry logic tests."""
    print("\n" + "=" * 70)
    print("RETRY LOGIC FIXES VERIFICATION TEST SUITE")
    print("=" * 70)
    print("\nTesting fixes for:")
    print("  1. Provider dispatch safety (no NameError)")
    print("  2. Consistent retry counting")
    print("  3. Explicit terminal failure (no silent None)")
    print("  4. Correct provider fallback sequence")
    
    results = []
    
    # Run all tests
    results.append(("OPENAI Dispatch Safety", test_openai_dispatch_no_name_error()))
    results.append(("Consistent Retry Counting", test_consistent_retry_counting()))
    results.append(("Terminal Failure Exception", test_terminal_failure_raises_exception()))
    results.append(("Provider Fallback Sequence", test_provider_fallback_sequence()))
    
    # Summary
    print("\n" + "=" * 70)
    print("TEST SUMMARY")
    print("=" * 70)
    
    for test_name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status}: {test_name}")
    
    all_passed = all(result for _, result in results)
    
    print("\n" + "=" * 70)
    if all_passed:
        print("✅ ALL TESTS PASSED - Retry logic fixes verified!")
    else:
        print("❌ SOME TESTS FAILED - Review results above")
    print("=" * 70)
    
    return all_passed


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
