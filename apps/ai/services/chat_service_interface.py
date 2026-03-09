from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List, Union
from apps.ai.api.dtos.chat_response_dto import ChatResponseDto
from apps.ai.api.ai_services.token_estimation_service import TokenEstimationPolicy


class ChatServiceInterface(ABC):
    """
    Abstract base class defining the interface for AI chat services.
    All implementing services must provide these core methods.
    """
    
    @abstractmethod
    def get_context_window(self, model: str) -> int:
        """
        Get the context window size for a given model.
        
        Args:
            model: The model name/identifier
            
        Returns:
            int: Context window size in tokens
        """
        pass
    
    @abstractmethod
    def get_max_tokens(
        self,
        model: str,
        estimated_tokens: int = 0,
        policy: Union[TokenEstimationPolicy, str] = TokenEstimationPolicy.GENEROUS
    ) -> int:
        """
        Calculate max completion tokens based on model and estimated usage.
        
        Args:
            model: The model name
            estimated_tokens: Estimated token count for the request
            policy: Output budget policy (generous, balanced, minimal, max)
            
        Returns:
            int: Maximum completion tokens
        """
        pass
    
    @abstractmethod
    def estimate_tokens(self, prompt: str, sys_prompt: str) -> int:
        """
        Estimate PROMPT token count (input only, excludes response).
        
        Note: This now uses the unified TokenEstimationService for consistency.
        Returns prompt tokens only; use TokenBudget for complete budget calculation.
        
        Args:
            prompt: Main prompt content
            sys_prompt: System prompt content
            
        Returns:
            int: Estimated prompt token count (input only)
        """
        pass
    
    @abstractmethod
    def estimate_conversation_tokens(
        self, 
        conversation_history: List[Dict[str, str]], 
        system_prompt: Optional[str] = None
    ) -> int:
        """
        Estimate PROMPT tokens for the entire conversation history (input only).
        
        Note: This now uses the unified TokenEstimationService for consistency.
        Returns prompt tokens only; does not include response budget.
        
        Args:
            conversation_history: List of message dictionaries with 'role' and 'content'
            system_prompt: Optional system prompt
            
        Returns:
            int: Estimated prompt token count for entire conversation (input only)
        """
        pass
    
    @abstractmethod
    def single_exchange(
        self,
        prompt: str,
        sys_prompt: str,
        best: bool = False,
        temperature: float = 0.3,
        token_estimation_policy: Union[TokenEstimationPolicy, str] = TokenEstimationPolicy.GENEROUS
    ) -> str:
        """
        Execute a single exchange with the AI model.
        
        Args:
            prompt: Main prompt content
            sys_prompt: System prompt content
            best: Whether to use the best model (True) or fast model (False)
            token_estimation_policy: Output budget policy (generous, balanced, minimal, max)
            
        Returns:
            str: Response from the AI model
        """
        pass
    
    @abstractmethod
    def chat(
        self, 
        conversation_history: Optional[List[Dict[str, str]]] = None,
        system_prompt: Optional[str] = None, 
        best: bool = False
    ) -> ChatResponseDto:
        """
        Stateless chat method that sends the provided conversation to the model.
        
        Args:
            conversation_history: Required non-empty list of messages with 'role' and 'content'
            system_prompt: Optional system message
            best: Whether to use the best model
            
        Returns:
            ChatResponseDto: Response with model output and updated conversation history
        """
        pass
    
    @abstractmethod
    def get_conversation_summary(
        self, 
        conversation_history: List[Dict[str, str]],
        system_prompt: Optional[str] = None,
        model: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Get summary information about a conversation.
        
        Args:
            conversation_history: List of messages in the conversation
            system_prompt: Optional system prompt used in conversation
            model: Optional specific model name
            
        Returns:
            dict: Conversation metadata (message count, token usage, model info, etc.)
        """
        pass
    
    @abstractmethod
    def continue_conversation(
        self, 
        message: str, 
        conversation_data: Dict[str, Any]
    ) -> ChatResponseDto:
        """
        Continue a conversation using previously exported conversation data.
        
        Args:
            message: New user message to add
            conversation_data: Previously exported conversation data
            
        Returns:
            ChatResponseDto: Updated conversation response
        """
        pass
    
    @abstractmethod
    def export_conversation(
        self, 
        conversation_history: List[Dict[str, str]],
        system_prompt: Optional[str] = None,
        model_used: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Export conversation data for storage/persistence.
        
        Args:
            conversation_history: List of messages
            system_prompt: System prompt used in conversation
            model_used: Name of the model used
            
        Returns:
            dict: Conversation data with history, prompts, and metadata
        """
        pass
    
    @staticmethod
    @abstractmethod
    def is_valid_json(response: str) -> bool:
        """
        Validate if response is valid JSON.
        
        Args:
            response: Response string to validate
            
        Returns:
            bool: True if valid JSON, False otherwise
        """
        pass
