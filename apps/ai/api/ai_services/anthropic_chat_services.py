import os
import json
from pickle import FALSE
import re
from anthropic import Anthropic
import logging
import time
from typing import List, Dict, Any, Optional, Union
from apps.ai.utils.debug_utils import DebugUtils
from apps.ai.utils.exception_utils import ExceptionUtils
from apps.ai.api.dtos.chat_response_dto import ChatResponseDto, ChatMessageDto
from utils.json_utils import JsonUtils
from apps.ai.api.ai_services.openai_chat_services import OpenAIChatService
from apps.ai.services.chat_service_interface import ChatServiceInterface  # Still in services
from apps.ai.api.ai_services.token_estimation_service import TokenEstimationService, ModelMetadata, TokenEstimationPolicy

class AnthropicChatService(ChatServiceInterface):
    """
    Service class for handling interactions with Anthropic's Claude models.
    """
    
    def __init__(self):
        """
        Initialize the AnthropicChatService with both fast and best model options.
        """
        self.client = Anthropic(api_key=os.getenv('ANTHROPIC_API_KEY'))
        self.best_model = 'claude-sonnet-4-6'
        self.fast_model = 'claude-haiku-4-5-20251001'

    def get_context_window(self, model: str) -> int:
        """
        Get the context window size for a given model.
        Delegates to unified ModelMetadata.
        """
        return ModelMetadata.get_context_window(model, default=128000)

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
        if prompt is None or prompt == "":
            return 0
        return TokenEstimationService.estimate_prompt_tokens(prompt, sys_prompt)

    def single_exchange(
        self,
        prompt: str,
        sys_prompt: str,
        best: bool = False,
        temperature: float = 0.3,
        token_estimation_policy: Union[TokenEstimationPolicy, str] = TokenEstimationPolicy.GENEROUS
    ) -> str:
        """
        Execute a single exchange with Claude.
        
        Args:
            prompt (str): Main prompt content
            sys_prompt (str): System prompt content
            best (bool): Whether to use the best model (Sonnet 4) or fast model (Haiku)
            token_estimation_policy: Output budget policy (generous, balanced, minimal, max)
            
        Returns:
            str: Response from Claude
        """
        try:
            model = self.best_model if best else self.fast_model
            
            json_req = '\n - IMPORTANT: Always return responses as valid JSON without any natural language text. Do not include any explanations or natural language wrapper text in your responses. Follow json structure provided in this prompt.\n\n'
            validate_req = '\n - Finally, validate that your response is only in valid JSON format'
            combined_prompt = f"{sys_prompt} {json_req} {prompt} {validate_req}"
            
            prompt_tokens = self.estimate_tokens(prompt, sys_prompt)
            if prompt_tokens == 0:
                raise ValueError("Estimated tokens is 0")
            max_output_tokens = self.get_max_tokens(model, prompt_tokens, policy=token_estimation_policy)
            
            DebugUtils.logger.info(
                f"Request details:\nModel: {model}\nPrompt tokens: {prompt_tokens}\n"
                f"Max output tokens: {max_output_tokens}\nBest model: {best}"
            )
            
            message = self.client.messages.create(
                max_tokens=max_output_tokens,
                messages=[{"role": "user", "content": combined_prompt}],
                model=model,
                temperature=temperature,
            )
            
            response_text = self._normalize_content_to_json_string(message.content)
            
            # Check for potential truncation
            TokenEstimationService.check_response_truncation(
                response_text=response_text,
                max_output_tokens=max_output_tokens,
                model=model,
                provider="Anthropic"
            )
            
            return response_text
            
        except Exception as e:
            DebugUtils.logger.error(f"Error in single_exchange: {str(e)}")
            raise e

    @staticmethod
    def is_valid_json(response: str) -> bool:
        """
        Validate if response is valid JSON.
        
        Args:
            response (str): Response string to validate
            
        Returns:
            bool: True if valid JSON, False otherwise
        """
        try:
            json.loads(response)
            return True
        except json.JSONDecodeError:
            return False

    @staticmethod
    def _normalize_content_to_json_string(raw_content) -> str:
        # Convert Anthropic content blocks to a plain string
        if isinstance(raw_content, list):
            parts = []
            for block in raw_content:
                # Prefer the text attribute if available; otherwise fall back to str()
                text_value = getattr(block, "text", None)
                parts.append(text_value if text_value is not None else str(block))
            text_content = "".join(parts)
        else:
            text_content = str(raw_content)

        # Remove TextBlock wrapper artifacts if present
        cleaned = text_content
        cleaned = cleaned.replace("TextBlock(text='", "")
        cleaned = cleaned.replace("', type='text')", "")
        cleaned = cleaned.replace('TextBlock(text="', "")
        cleaned = cleaned.replace('", type="text")', "")

        cleaned = cleaned.strip()

        # If response is wrapped in ```json ... ``` fences, extract inner content
        if "```" in cleaned:
            match = re.search(r"```(?:json)?\s*([\s\S]*?)```", cleaned)
            if match:
                cleaned = match.group(1).strip()

        # Try to parse the entire cleaned string as JSON first
        try:
            parsed = json.loads(cleaned)
            cleaned = json.dumps(parsed)
            return cleaned
        except Exception:
            pass

        # If direct parsing fails, extract the first complete JSON structure
        # This handles cases where JSON is followed by explanatory text
        json_start = None
        brace_stack = []  # Track opening braces/brackets to handle nesting
        in_string = False
        escape_next = False
        
        for i, char in enumerate(cleaned):
            if escape_next:
                escape_next = False
                continue
                
            if char == '\\':
                escape_next = True
                continue
                
            if char == '"' and not escape_next:
                in_string = not in_string
                continue
                
            if in_string:
                continue
            
            # Track opening braces/brackets
            if char == '{' or char == '[':
                if json_start is None:
                    json_start = i
                brace_stack.append(char)
            elif char == '}' or char == ']':
                if not brace_stack:
                    continue  # Mismatched closing brace, skip
                    
                # Check if this closes the matching opening brace
                opening = brace_stack[-1]
                if (opening == '{' and char == '}') or (opening == '[' and char == ']'):
                    brace_stack.pop()
                    # If stack is empty, we found a complete JSON structure
                    if len(brace_stack) == 0 and json_start is not None:
                        # Extract the complete JSON structure
                        extracted_json = cleaned[json_start:i+1]
                        try:
                            # Validate it's actually valid JSON
                            parsed = json.loads(extracted_json)
                            cleaned = json.dumps(parsed)
                            return cleaned
                        except Exception:
                            # If extracted JSON is invalid, continue searching
                            json_start = None
                else:
                    # Mismatched brace type, clear the stack
                    brace_stack = []
                    json_start = None

        # Best effort: if we couldn't extract valid JSON, return as-is
        # This allows clean_return_ai_data to try other parsing strategies
        return cleaned

    def estimate_conversation_tokens(self, conversation_history: List[Dict[str, str]], system_prompt: Optional[str] = None) -> int:
        """
        Estimate prompt tokens for conversation history (input only).
        Delegates to unified TokenEstimationService for consistency.
        """
        return TokenEstimationService.estimate_conversation_prompt_tokens(
            conversation_history,
            system_prompt
        )

    def chat(self, conversation_history: Optional[List[Dict[str, str]]] = None, 
             system_prompt: Optional[str] = None, best: bool = False) -> ChatResponseDto:
        """
        Stateless chat method that sends the provided conversation to the model.
        
        Args:
            conversation_history: Required non-empty list of messages (each with 'role' and 'content'). We assume the latest message is populated by client.
            system_prompt: Optional system message to include. Caller controls when to include it.
            best: Whether to use the best model.
            
        Returns:
            ChatResponseDto with model response and updated conversation history.
        """
        try:
            # Require non-empty conversation history
            if conversation_history is None or len(conversation_history) == 0:
                raise ValueError("conversation_history must be provided and non-empty")
            
            # Do not set a default system prompt; callers must manage prompts at conversation start

            # Use provided conversation history; inject system prompt into history if provided and not already present
            updated_history = conversation_history.copy()
            if system_prompt:
                has_system = any(m.get('role') == 'system' for m in updated_history)
                if not has_system:
                    updated_history.insert(0, {"role": "system", "content": system_prompt})
            
            # Determine model before managing context
            model = self.best_model if best else self.fast_model
            
            # Manage context window
            managed_history = self._manage_context_window(updated_history, system_prompt, model)
            
            # Build messages array for API call with normalized content (string)
            # System prompt is already embedded in history; do not add separately
            DebugUtils.log_on_demand('managed_history', managed_history, toggle=False)
            messages = self._build_messages(managed_history, None)
            DebugUtils.log_on_demand('messages', messages, toggle=False)

            # System prompt is embedded in history; avoid double-counting
            prompt_tokens = self.estimate_conversation_tokens(managed_history, None)
            max_output_tokens = self.get_max_tokens(model, prompt_tokens)
            estimated_tokens = prompt_tokens + max_output_tokens
            
            DebugUtils.logger.info(
                f"Model: {model}, Prompt tokens: {prompt_tokens}, "
                f"Max output tokens: {max_output_tokens}, Total estimated: {estimated_tokens}, "
                f"Messages in history: {len(managed_history)}"
            )
            api_start = time.time()
            
            response = self.client.messages.create(
                model=model,
                max_tokens=max_output_tokens,
                system=system_prompt if system_prompt else None,
                messages=messages
            )
            api_end = time.time()
            DebugUtils.logger.info(f"API time: {api_end - api_start}")
            DebugUtils.log_on_demand('response', response, toggle=False)
            ai_response = self._normalize_content_to_json_string(response.content) if response else ""
            DebugUtils.log_on_demand('ai_response', ai_response, toggle=False)
            
            # Check for potential truncation before cleaning
            if ai_response:
                TokenEstimationService.check_response_truncation(
                    response_text=ai_response,
                    max_output_tokens=max_output_tokens,
                    model=model,
                    provider="Anthropic"
                )
            
            ai_response_cleaned = JsonUtils.clean_return_ai_data(ai_response)
            DebugUtils.log_on_demand('ai_response_cleaned', ai_response_cleaned, toggle=False)
            # Add AI response to history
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
            ExceptionUtils.log_error_message(f"Error in chat: {str(e)}")
            raise e

    def _manage_context_window(self, conversation_history: List[Dict[str, str]], system_prompt: Optional[str] = None, model: Optional[str] = None) -> List[Dict[str, str]]:
        """
        Manage context window by truncating old messages if necessary.
        - Preserve one system message if present; if multiple, remove the oldest and keep the latest at the top.
        Returns a new list without modifying the original.
        """
        history = conversation_history.copy()

        # Deduplicate system messages: keep the last (most recent) one and ensure it is at index 0
        system_indices = [i for i, m in enumerate(history) if m.get('role') == 'system']
        if len(system_indices) > 0:
            latest_sys_idx = system_indices[-1]
            latest_system_msg = history[latest_sys_idx]
            history = [m for m in history if m.get('role') != 'system']
            history.insert(0, latest_system_msg)

        estimated_tokens = self.estimate_conversation_tokens(history, None)
        
        # Use provided model or default to fast_model
        model_to_use = model or self.fast_model
        context_window = self.get_context_window(model_to_use)
        max_tokens = self.get_max_tokens(model_to_use, estimated_tokens)
        
        # Reserve space for response tokens (roughly 25% of max_tokens)
        available_tokens = context_window - (max_tokens * 1.25)
        
        # If we're approaching the limit, remove oldest non-system messages first; keep at least the last exchange
        def non_system_count(msgs: List[Dict[str, str]]) -> int:
            return sum(1 for m in msgs if m.get('role') != 'system')

        while estimated_tokens > available_tokens and non_system_count(history) > 2:
            # Remove the first non-system message
            remove_idx = next((i for i, m in enumerate(history) if m.get('role') != 'system'), None)
            if remove_idx is None:
                break
            removed = history.pop(remove_idx)
            DebugUtils.logger.info(
                f"Removed 1 old message with role={removed.get('role')} to stay within context window"
            )
            estimated_tokens = self.estimate_conversation_tokens(history, None)
        
        return history

    def _normalize_message_content(self, content: Any) -> str:
        try:
            if isinstance(content, str):
                return content
            if isinstance(content, (dict, list)):
                return json.dumps(content, ensure_ascii=False)
            return str(content)
        except Exception:
            return str(content)

    def _build_messages(self, managed_history: List[Dict[str, Any]], system_prompt: Optional[str]) -> List[Dict[str, str]]:
        messages: List[Dict[str, str]] = []
        # For Anthropic API, system prompt is passed separately, so exclude from messages
        for msg in managed_history:
            role = msg.get('role', 'user')
            if role == 'system':
                # Skip system role as it's handled separately in the API call
                continue
            content = self._normalize_message_content(msg.get('content', ''))
            messages.append({"role": role, "content": content})
        return messages

    def get_conversation_summary(self, conversation_history: List[Dict[str, str]], 
                               system_prompt: Optional[str] = None, 
                               model: Optional[str] = None) -> Dict[str, Any]:
        """
        Get summary information about a conversation.
        
        Returns:
            Dictionary with conversation metadata
        """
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

    def continue_conversation(self, message: str, conversation_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Continue a conversation using previously exported conversation data.
        
        Args:
            message: New user message
            conversation_data: Previously exported conversation data
            
        Returns:
            Updated conversation response
        """
        # Append the new user message to the provided history and continue the chat
        history = conversation_data.get('conversation_history', []) or []
        updated_history = history + [{"role": "user", "content": message}]
        return self.chat(
            conversation_history=updated_history,
            system_prompt=conversation_data.get('system_prompt'),
            best=conversation_data.get('model_used') == self.best_model
        )

    def export_conversation(self, conversation_history: List[Dict[str, str]], 
                          system_prompt: Optional[str] = None,
                          model_used: Optional[str] = None) -> Dict[str, Any]:
        """
        Export conversation data for storage/persistence.
        
        Returns:
            Dictionary with all conversation data
        """
        return {
            "conversation_history": conversation_history.copy(),
            "system_prompt": system_prompt,
            "model_used": model_used or self.fast_model,
            "estimated_tokens": self.estimate_conversation_tokens(conversation_history, system_prompt)
        }

    def get_model_info(self, best: bool = False) -> dict:
        """
        Get information about the model configuration.
        
        Args:
            best (bool): Whether to get info for best or fast model
            
        Returns:
            dict: Model information
        """
        model = self.best_model if best else self.fast_model
        max_output_tokens = 64000 if best else 8192
        
        return {
            "model": model,
            "max_output_tokens": max_output_tokens,
            "is_best_model": best,
            "model_type": "Sonnet 4" if best else "Haiku 3.5"
        }

    