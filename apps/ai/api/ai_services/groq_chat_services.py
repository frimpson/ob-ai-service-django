import os
import time
import json
from typing import Dict, Any, Optional, List, Union
from groq import Groq

from apps.ai.api.dtos.chat_response_dto import ChatResponseDto, ChatMessageDto
from apps.ai.services.chat_service_interface import ChatServiceInterface  # Still in services
from apps.ai.api.ai_services.token_estimation_service import TokenEstimationService, ModelMetadata, TokenEstimationPolicy
from apps.ai.utils.debug_utils import DebugUtils
from apps.ai.utils.exception_utils import ExceptionUtils
from utils.json_utils import JsonUtils


class GroqChatService(ChatServiceInterface):
    """
    Stateless service class for handling interactions with Groq models.
    All conversation state must be passed as parameters.
    """

    def __init__(self):
        self.client = Groq(api_key=os.getenv('GROQ_API_KEY'))
        # User requested to keep only openai/gpt-oss-120b.
        # Mapping both best and fast to the same model.
        self.best_model = 'openai/gpt-oss-120b'
        self.fast_model = 'openai/gpt-oss-20b'

    def get_context_window(self, model: str) -> int:
        """
        Get the context window size for a given model.
        Delegates to unified ModelMetadata.
        
        Args:
            model: The model name
            
        Returns:
            Context window size in tokens
        """
        return ModelMetadata.get_context_window(model, default=8192)

    def get_max_tokens(
        self,
        model: str,
        estimated_tokens: int = 0,
        policy: Union[TokenEstimationPolicy, str] = TokenEstimationPolicy.GENEROUS
    ) -> int:
        """
        Calculate max completion tokens based on model and estimated usage.
        Delegates to unified TokenEstimationService.
        
        Args:
            model: The model name
            estimated_tokens: Estimated prompt token count
            policy: Output budget policy (generous, balanced, minimal, max)
            
        Returns:
            Maximum completion tokens (response budget)
        """
        return TokenEstimationService.suggest_max_output_tokens(
            estimated_tokens,
            model,
            policy=policy
        )

    def estimate_tokens(self, prompt: str, sys_prompt: str) -> int:
        """
        Estimate prompt token count (input only, excludes response).
        Delegates to unified TokenEstimationService for consistency.
        """
        return TokenEstimationService.estimate_prompt_tokens(prompt, sys_prompt)

    def estimate_conversation_tokens(self, conversation_history: List[Dict[str, str]], system_prompt: Optional[str] = None) -> int:
        """
        Estimate prompt tokens for conversation history (input only).
        Delegates to unified TokenEstimationService for consistency.
        """
        return TokenEstimationService.estimate_conversation_prompt_tokens(
            conversation_history,
            system_prompt
        )

    def single_exchange(
        self,
        prompt: str,
        sys_prompt: str,
        best: bool = False,
        temperature: float = 0.3,
        token_estimation_policy: Union[TokenEstimationPolicy, str] = TokenEstimationPolicy.GENEROUS
    ) -> str:
        """
        Execute a single exchange with Groq.
        """
        try:
            model = self.best_model if best else self.fast_model
            
            prompt_tokens = self.estimate_tokens(prompt, sys_prompt)
            max_output_tokens = self.get_max_tokens(model, prompt_tokens, policy=token_estimation_policy)
            
            DebugUtils.logger.info(
                f"Groq Request: Model={model}, Prompt tokens={prompt_tokens}, "
                f"Max output tokens={max_output_tokens}"
            )
            
            messages = []
            if sys_prompt:
                messages.append({"role": "system", "content": sys_prompt})
            messages.append({"role": "user", "content": prompt})

            response = self.client.chat.completions.create(
                model=model,
                messages=messages,
                max_tokens=max_output_tokens,
                temperature=temperature
            )
            
            response_text = response.choices[0].message.content if response.choices else ""
            
            # Check for potential truncation
            if response_text:
                TokenEstimationService.check_response_truncation(
                    response_text=response_text,
                    max_output_tokens=max_output_tokens,
                    model=model,
                    provider="Groq"
                )
            
            return response_text
            
        except Exception as e:
            DebugUtils.logger.error(f"Error in Groq single_exchange: {str(e)}")
            raise e

    def chat(self, conversation_history: Optional[List[Dict[str, str]]] = None, 
             system_prompt: Optional[str] = None, best: bool = False) -> ChatResponseDto:
        """
        Stateless chat method that sends the provided conversation to the model.
        """
        try:
            # Require non-empty conversation history
            if conversation_history is None or len(conversation_history) == 0:
                raise ValueError("conversation_history must be provided and non-empty")
            
            updated_history = conversation_history.copy()
            
            # Add system prompt if not present
            if system_prompt:
                has_system = any(m.get('role') == 'system' for m in updated_history)
                if not has_system:
                    updated_history.insert(0, {"role": "system", "content": system_prompt})
            
            model = self.best_model if best else self.fast_model
            
            # Context management (simplified for now)
            managed_history = self._manage_context_window(updated_history, system_prompt, model)
            
            messages = self._build_messages(managed_history)
            
            prompt_tokens = self.estimate_conversation_tokens(managed_history, None)
            max_output_tokens = self.get_max_tokens(model, prompt_tokens)
            estimated_tokens = prompt_tokens + max_output_tokens
            
            DebugUtils.logger.info(
                f"Groq Chat: Model={model}, Prompt tokens={prompt_tokens}, "
                f"Max output tokens={max_output_tokens}, Msgs={len(messages)}"
            )
            
            api_start = time.time()
            response = self.client.chat.completions.create(
                model=model,
                messages=messages,
                max_tokens=max_output_tokens,
                temperature=0.7
            )
            api_end = time.time()
            DebugUtils.logger.info(f"Groq API time: {api_end - api_start}")
            
            ai_response = response.choices[0].message.content if response.choices else ""
            
            # Check for potential truncation before cleaning
            if ai_response:
                TokenEstimationService.check_response_truncation(
                    response_text=ai_response,
                    max_output_tokens=max_output_tokens,
                    model=model,
                    provider="Groq"
                )
            
            ai_response_cleaned = JsonUtils.clean_return_ai_data(ai_response)
            
            if ai_response:
                managed_history.append({"role": "assistant", "content": ai_response_cleaned})
            
            return ChatResponseDto(
                response=ai_response_cleaned,
                updated_conversation=[ChatMessageDto.from_dict(m) for m in managed_history],
                system_prompt=system_prompt,
                model_used=model,
                estimated_tokens=estimated_tokens,
                prompt_tokens=prompt_tokens,
                max_output_tokens=max_output_tokens,
            )
            
        except Exception as e:
            ExceptionUtils.log_error_message(f"Error in Groq chat: {str(e)}")
            raise e

    def _manage_context_window(self, conversation_history: List[Dict[str, str]], system_prompt: Optional[str] = None, model: Optional[str] = None) -> List[Dict[str, str]]:
        """
        Manage context window by truncating old messages if necessary.
        """
        history = conversation_history.copy()
        # Deduplicate system messages
        system_indices = [i for i, m in enumerate(history) if m.get('role') == 'system']
        if len(system_indices) > 0:
            latest_sys_idx = system_indices[-1]
            latest_system_msg = history[latest_sys_idx]
            history = [m for m in history if m.get('role') != 'system']
            # Re-insert system message at top
            history.insert(0, latest_system_msg)

        # Simple truncation strategy if implementation needed...
        # For now, returning history as is, assuming moderate usage
        return history

    def _build_messages(self, managed_history: List[Dict[str, Any]]) -> List[Dict[str, str]]:
        messages: List[Dict[str, str]] = []
        for msg in managed_history:
            role = msg.get('role', 'user')
            # Ensure content is string
            content = msg.get('content', '')
            if not isinstance(content, str):
                if isinstance(content, (dict, list)):
                    content = json.dumps(content, ensure_ascii=False)
                else:
                    content = str(content)
            messages.append({"role": role, "content": content})
        return messages

    def get_conversation_summary(self, conversation_history: List[Dict[str, str]], 
                               system_prompt: Optional[str] = None, 
                               model: Optional[str] = None) -> Dict[str, Any]:
        estimated_tokens = self.estimate_conversation_tokens(conversation_history, system_prompt)
        model_to_use = model or self.fast_model
        context_window = self.get_context_window(model_to_use)
        return {
            "message_count": len(conversation_history),
            "estimated_tokens": estimated_tokens,
            "model": model_to_use,
            "system_prompt": system_prompt,
            "context_window_usage": f"{(estimated_tokens / context_window) * 100:.1f}%"
        }

    def continue_conversation(self, message: str, conversation_data: Dict[str, Any]) -> ChatResponseDto:
        history = conversation_data.get('conversation_history', []) or []
        updated_history = history + [{"role": "user", "content": message}]
        return self.chat(
            conversation_history=updated_history,
            system_prompt=conversation_data.get('system_prompt'),
            best= conversation_data.get('model_used') == self.best_model
        )

    def export_conversation(self, conversation_history: List[Dict[str, str]], 
                          system_prompt: Optional[str] = None,
                          model_used: Optional[str] = None) -> Dict[str, Any]:
        return {
            "conversation_history": conversation_history.copy(),
            "system_prompt": system_prompt,
            "model_used": model_used or self.fast_model,
            "estimated_tokens": self.estimate_conversation_tokens(conversation_history, system_prompt)
        }

    @staticmethod
    def is_valid_json(response: str) -> bool:
        try:
            json.loads(response)
            return True
        except json.JSONDecodeError:
            return False
