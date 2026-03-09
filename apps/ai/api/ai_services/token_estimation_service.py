"""
Token Estimation Service - Provider-neutral token counting and budgeting.

This service provides consistent token estimation across all AI providers using
tiktoken as the baseline tokenizer. All providers use this service to ensure
consistent routing, budgeting, and capacity planning.

Contract:
- prompt_tokens: Estimated tokens for input only (system + messages + overhead)
- max_output_tokens: Requested generation budget (bounded by model caps)
- estimated_tokens: Total estimated budget (prompt_tokens + max_output_tokens)
"""

from dataclasses import dataclass
from functools import lru_cache
from typing import Dict, List, Optional, Any, Union
from enum import Enum
import tiktoken
from apps.ai.utils.debug_utils import DebugUtils
from apps.ai.utils.exception_utils import ExceptionUtils


@dataclass
class TokenBudget:
    """
    Unified token budget for AI requests.
    
    Attributes:
        prompt_tokens: Estimated tokens in the input (system + messages)
        max_output_tokens: Maximum tokens to generate in the response
        estimated_tokens: Total estimated tokens (prompt + output)
    """
    prompt_tokens: int
    max_output_tokens: int
    estimated_tokens: int
    
    def to_dict(self) -> Dict[str, int]:
        return {
            "prompt_tokens": self.prompt_tokens,
            "max_output_tokens": self.max_output_tokens,
            "estimated_tokens": self.estimated_tokens,
        }


class ModelMetadata:
    """
    Centralized metadata for AI models across providers.
    
    Defines context windows and output caps for capacity planning and routing.
    """
    
    # Model metadata: {model_name: (context_window, max_output_cap)}
    MODEL_SPECS: Dict[str, tuple[int, int]] = {
        # OpenAI models
        "gpt-5": (400000, 128000),
        "gpt-5-mini": (400000, 16000),
        "gpt-5-nano": (400000, 16000),
        "gpt-4": (128000, 4096),
        "gpt-4-turbo": (128000, 4096),
        "gpt-3.5-turbo": (16000, 4096),
        
        # Anthropic models
        "claude-haiku-4-5": (200000, 64000),
        "claude-sonnet-4-6": (200000, 64000),
        
        # Gemini models
        "gemini-2.5-pro": (1000000, 65536),
        "gemini-2.5-flash-lite": (131072, 65536),
        
        # Groq models
        "openai/gpt-oss-120b": (8192, 4096),
        "openai/gpt-oss-20b": (8192, 4096),
    }
    
    @classmethod
    def get_context_window(cls, model: str, default: int = 128000) -> int:
        """Get context window size for a model."""
        return cls.MODEL_SPECS.get(model, (default, 4096))[0]
    
    @classmethod
    def get_max_output_cap(cls, model: str, default: int = 4096) -> int:
        """Get maximum output tokens cap for a model."""
        return cls.MODEL_SPECS.get(model, (128000, default))[1]


class TokenEstimationPolicy(str, Enum):
    """Supported output budgeting policies for token estimation."""
    MAX = "max"
    GENEROUS = "generous"
    BALANCED = "balanced"
    MINIMAL = "minimal"
    


class TokenEstimationService:
    """
    Provider-neutral token estimation using tiktoken as the baseline.
    
    All token counts use cl100k_base encoding (OpenAI's tokenizer) as a
    consistent approximation across providers. While not exact for non-OpenAI
    models, this provides reliable consistency for routing and budgeting.
    """
    
    # Constants
    FIXED_MESSAGE_OVERHEAD = 4  # Per-message formatting overhead
    FIXED_REQUEST_OVERHEAD = 10  # Fixed overhead per request
    
    # Singleton encoding instance
    _encoding = None
    
    @classmethod
    def _get_encoding(cls):
        """Get cached tiktoken encoding instance."""
        if cls._encoding is None:
            cls._encoding = tiktoken.get_encoding("cl100k_base")
        return cls._encoding
    
    @classmethod
    @lru_cache(maxsize=1024)
    def count_text_tokens(cls, text: str) -> int:
        """
        Count tokens in text using tiktoken (cached).
        
        Args:
            text: Text to count tokens for
            
        Returns:
            int: Token count
        """
        if not text:
            return 0
        
        try:
            encoding = cls._get_encoding()
            return len(encoding.encode(text))
        except Exception as e:
            # Fallback: approximate 4 chars per token
            ExceptionUtils.log_error_message(f"Error in count_text_tokens: {str(e)}")
            return len(text) // 4
    
    @classmethod
    def estimate_prompt_tokens(cls, prompt: str, system_prompt: Optional[str] = None) -> int:
        """
        Estimate tokens for a prompt + system prompt.
        
        Args:
            prompt: Main user prompt
            system_prompt: Optional system prompt
            
        Returns:
            int: Estimated prompt tokens (input only, excludes response)
        """
        total = cls.FIXED_REQUEST_OVERHEAD
        
        if prompt:
            total += cls.count_text_tokens(prompt)
            total += cls.FIXED_MESSAGE_OVERHEAD
        
        if system_prompt:
            total += cls.count_text_tokens(system_prompt)
            total += cls.FIXED_MESSAGE_OVERHEAD
        
        return total
    
    @classmethod
    def estimate_conversation_prompt_tokens(
        cls,
        conversation_history: List[Dict[str, str]],
        system_prompt: Optional[str] = None
    ) -> int:
        """
        Estimate tokens for an entire conversation history.
        
        Args:
            conversation_history: List of message dicts with 'role' and 'content'
            system_prompt: Optional system prompt
            
        Returns:
            int: Estimated prompt tokens for the conversation (input only)
        """
        try:
            total = cls.FIXED_REQUEST_OVERHEAD
            
            # Add system prompt tokens if provided
            if system_prompt:
                total += cls.count_text_tokens(system_prompt)
                total += cls.FIXED_MESSAGE_OVERHEAD
            
            # Add conversation history tokens
            for message in conversation_history:
                content = str(message.get('content', ''))
                if content:
                    total += cls.count_text_tokens(content)
                    total += cls.FIXED_MESSAGE_OVERHEAD
            
            return total
        except Exception as e:
            ExceptionUtils.log_error_message(
                f"Error in estimate_conversation_prompt_tokens: {str(e)}"
            )
            return -1
    
    @classmethod
    def suggest_max_output_tokens(
        cls,
        prompt_tokens: int,
        model: str,
        policy: Union[TokenEstimationPolicy, str] = TokenEstimationPolicy.GENEROUS
    ) -> int:
        """
        Suggest max output tokens based on prompt size and model capabilities.
        
        Args:
            prompt_tokens: Estimated prompt token count
            model: Model name for capability lookup
            policy: Budget policy - generous (6x), balanced (3x), minimal (1x)
            
        Returns:
            int: Suggested max output tokens, bounded by model caps
        """
        # Get model's maximum output capability
        max_cap = ModelMetadata.get_max_output_cap(model)
        
        # If no prompt estimation, return conservative default
        if prompt_tokens <= 0:
            return min(4096, max_cap)
        
        normalized_policy = cls._normalize_policy(policy)

        # Apply policy
        if normalized_policy == TokenEstimationPolicy.MAX:
            suggested = prompt_tokens * 10
        elif normalized_policy == TokenEstimationPolicy.GENEROUS:
            suggested = prompt_tokens * 6
        elif normalized_policy == TokenEstimationPolicy.BALANCED:
            suggested = prompt_tokens * 3
        else:  # minimal
            suggested = prompt_tokens
        
        # Apply bounds: min 1000, max model_cap
        return max(min(suggested, max_cap), 1000)

    @classmethod
    def suggest_output_target_tokens(
        cls,
        prompt_tokens: int,
        policy: Union[TokenEstimationPolicy, str] = TokenEstimationPolicy.GENEROUS
    ) -> int:
        """
        Suggest a model-neutral output token target for routing.

        Unlike suggest_max_output_tokens(), this does not apply model-specific caps.
        It is intended for provider/model selection before a concrete model is chosen.

        Args:
            prompt_tokens: Estimated prompt token count
            policy: Budget policy - generous (6x), balanced (3x), minimal (2x)

        Returns:
            int: Target output tokens for neutral routing budgets
        """
        if prompt_tokens <= 0:
            return 1000

        normalized_policy = cls._normalize_policy(policy)
        if normalized_policy == TokenEstimationPolicy.MAX:
            suggested = prompt_tokens * 10
        elif normalized_policy == TokenEstimationPolicy.GENEROUS:
            suggested = prompt_tokens * 5
        elif normalized_policy == TokenEstimationPolicy.BALANCED:
            suggested = prompt_tokens * 2
        else:  # minimal
            suggested = prompt_tokens * 1

        return max(suggested, 1000)

    @classmethod
    def _normalize_policy(
        cls,
        policy: Union[TokenEstimationPolicy, str]
    ) -> TokenEstimationPolicy:
        """Normalize policy input while preserving legacy string behavior."""
        if isinstance(policy, TokenEstimationPolicy):
            return policy
        if isinstance(policy, str):
            raw_policy = policy.strip().lower()
            if raw_policy == TokenEstimationPolicy.GENEROUS.value:
                return TokenEstimationPolicy.GENEROUS
            if raw_policy == TokenEstimationPolicy.BALANCED.value:
                return TokenEstimationPolicy.BALANCED
        return TokenEstimationPolicy.MINIMAL
    
    @classmethod
    def build_budget(
        cls,
        prompt: Optional[str] = None,
        system_prompt: Optional[str] = None,
        conversation_history: Optional[List[Dict[str, str]]] = None,
        model: str = "gpt-5-mini",
        policy: Union[TokenEstimationPolicy, str] = TokenEstimationPolicy.GENEROUS
    ) -> TokenBudget:
        """
        Build a complete token budget for a request.
        
        Args:
            prompt: Optional single prompt
            system_prompt: Optional system prompt
            conversation_history: Optional conversation history
            model: Model name for capability lookup
            policy: Output budget policy
            
        Returns:
            TokenBudget: Complete budget with prompt, output, and total tokens
        """
        # Estimate prompt tokens
        if conversation_history:
            prompt_tokens = cls.estimate_conversation_prompt_tokens(
                conversation_history,
                system_prompt
            )
        elif prompt is not None:
            prompt_tokens = cls.estimate_prompt_tokens(prompt, system_prompt)
        else:
            prompt_tokens = 0
        
        # Suggest output budget
        max_output_tokens = cls.suggest_max_output_tokens(
            prompt_tokens,
            model,
            policy
        )
        
        # Calculate total
        estimated_tokens = prompt_tokens + max_output_tokens
        
        DebugUtils.log_on_demand(
            'token_budget',
            f"model={model}, prompt={prompt_tokens}, output={max_output_tokens}, total={estimated_tokens}",
            toggle=False
        )
        
        return TokenBudget(
            prompt_tokens=prompt_tokens,
            max_output_tokens=max_output_tokens,
            estimated_tokens=estimated_tokens
        )
    
    @classmethod
    def get_context_window_usage(
        cls,
        prompt_tokens: int,
        max_output_tokens: int,
        model: str
    ) -> float:
        """
        Calculate context window usage percentage.
        
        Args:
            prompt_tokens: Estimated prompt tokens
            max_output_tokens: Max output tokens
            model: Model name
            
        Returns:
            float: Usage percentage (0-100)
        """
        context_window = ModelMetadata.get_context_window(model)
        total_usage = prompt_tokens + max_output_tokens
        return (total_usage / context_window) * 100.0 if context_window > 0 else 0.0
    
    @classmethod
    def check_response_truncation(
        cls,
        response_text: str,
        max_output_tokens: int,
        model: str,
        provider: str
    ) -> None:
        """
        Check if response may have been truncated by comparing actual tokens to max limit.
        Logs a substantial warning if response is within 5% of the max token limit.
        
        Args:
            response_text: The actual response text from the LLM
            max_output_tokens: The max_tokens limit that was sent to the LLM
            model: Model name used
            provider: Provider name (OpenAI, Anthropic, Gemini, Groq)
        """
        if not response_text or max_output_tokens <= 0:
            return
        
        # Count actual tokens in the response
        actual_tokens = cls.count_text_tokens(response_text)
        
        # Calculate percentage of limit used
        percentage = (actual_tokens / max_output_tokens) * 100.0
        
        # Warn if response is within 5% of the limit (≥95%)
        if percentage >= 95.0:
            from apps.ai.utils.debug_utils import DebugUtils
            DebugUtils.logger.warning(
                f"\n{'='*70}\n"
                f"⚠️  POTENTIAL TRUNCATION WARNING ⚠️\n"
                f"{'='*70}\n"
                f"Provider: {provider}\n"
                f"Model: {model}\n"
                f"Response tokens: {actual_tokens} / Max: {max_output_tokens} ({percentage:.1f}%)\n"
                f"Response may have been truncated!\n"
                f"Consider increasing max_output_tokens or using a model with higher output cap.\n"
                f"{'='*70}"
            )
