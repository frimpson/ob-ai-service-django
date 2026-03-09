import openai
from typing import Dict, Any, Optional, List, Union
import json
from apps.ai.api.dtos.chat_response_dto import ChatResponseDto, ChatMessageDto
from apps.ai.utils.debug_utils import DebugUtils
from apps.ai.utils.exception_utils import ExceptionUtils
from utils.json_utils import JsonUtils
from apps.ai.services.chat_service_interface import ChatServiceInterface  # Still in services
from apps.ai.api.ai_services.token_estimation_service import TokenEstimationService, ModelMetadata, TokenEstimationPolicy
import time

class OpenAIChatService(ChatServiceInterface):
    """
    Stateless service class for handling interactions with OpenAI's GPT models.
    All conversation state must be passed as parameters.
    """
    # Models that only support temperature=1 (API rejects other values)
    MODELS_FIXED_TEMPERATURE = frozenset({"gpt-5", "gpt-5-nano"})

    # OpenAI Embeddings API Limits
    EMBEDDING_MAX_BATCH_SIZE = 2048      # Max texts per API request
    EMBEDDING_MAX_TOKENS_PER_TEXT = 8191 # Max tokens per individual text
    
    def __init__(self):
        self.best_model = 'gpt-5'
        self.fast_model = 'gpt-5-nano'
        self.client = openai.Client(
            timeout=120.0,     # 2 minute timeout prevents indefinite hangs
            max_retries=2      # Retry on transient failures
        )
    
    def _count_tokens(self, text: str) -> int:
        """
        Count tokens using the unified TokenEstimationService.
        Kept for backward compatibility; delegates to shared service.
        """
        return TokenEstimationService.count_text_tokens(text)
    
    def get_context_window(self, model: str) -> int:
        """
        Get the context window size for a given model.
        Delegates to unified ModelMetadata.
        
        Args:
            model: The model name
            
        Returns:
            Context window size in tokens
        """
        return ModelMetadata.get_context_window(model, default=128000)
    
    def get_max_tokens(
        self,
        model: str,
        estimated_tokens: int = 0,
        policy: Union[TokenEstimationPolicy, str] = TokenEstimationPolicy.GENEROUS
    ) -> int:
        """
        Calculate max_completion_tokens for chat completions.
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

    def estimate_tokens(self, prompt: str, sys_prompt: str = "", response_template: Optional[Dict[str, Any]] = None) -> int:
        """
        Estimate prompt token count (input only, excludes response).
        Delegates to unified TokenEstimationService for consistency.
        
        Returns PROMPT tokens only (not including response).
        """
        DebugUtils.log_on_demand('estimate_tokens prompt', prompt, toggle=False)
        DebugUtils.log_on_demand('estimate_tokens sys_prompt', sys_prompt, toggle=False)
        return TokenEstimationService.estimate_prompt_tokens(prompt, sys_prompt)
    
    def estimate_conversation_tokens(self, conversation_history: List[Dict[str, str]], system_prompt: Optional[str] = None) -> int:
        """
        Estimate prompt tokens for conversation history (input only).
        Delegates to unified TokenEstimationService for consistency.
        """
        DebugUtils.log_on_demand('estimate_conversation_tokens system_prompt', system_prompt, toggle=False)
        return TokenEstimationService.estimate_conversation_prompt_tokens(
            conversation_history,
            system_prompt
        )
    
    @staticmethod
    def is_valid_json(response: str) -> bool:
        """
        Validate if response is valid JSON.
        
        Args:
            response: Response string to validate
            
        Returns:
            bool: True if valid JSON, False otherwise
        """
        try:
            json.loads(response)
            return True
        except json.JSONDecodeError:
            return False

    def single_exchange(
        self,
        prompt: str,
        sys_prompt: str,
        best=False,
        response_template: Optional[Dict[str, Any]] = None,
        temperature: float = 0.3,
        token_estimation_policy: Union[TokenEstimationPolicy, str] = TokenEstimationPolicy.GENEROUS
    ) -> str:
        """
        Execute a single exchange with OpenAI.
        """
        
        try:
            DebugUtils.log_on_demand('single_exchange prompt', prompt, toggle=False)
            DebugUtils.log_on_demand('single_exchange sys_prompt', sys_prompt, toggle=False)
            prompt = f"Return json_object in vcalid json format '{prompt}'"
            model = self.best_model if best else self.fast_model
                
            if not sys_prompt:
                sys_prompt = "You are an expert teacher of a second language"
                
            prompt_tokens = self.estimate_tokens(prompt, sys_prompt, response_template)
            max_output_tokens = self.get_max_tokens(model, prompt_tokens, policy=token_estimation_policy)
            
            DebugUtils.logger.info(
                f"Model: {model}, Prompt tokens: {prompt_tokens}, Max output tokens: {max_output_tokens}"
            )
            
            api_start = time.time()
            if model in self.MODELS_FIXED_TEMPERATURE:
                temperature = 1.0
            response = self.client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": sys_prompt},
                    {"role": "user", "content": prompt}
                ],
                max_completion_tokens=max_output_tokens,
                response_format={"type": "json_object"},
                temperature=temperature
            )
            api_end = time.time()
            DebugUtils.logger.info(f"single_exchange completed in {api_end - api_start:.2f}s")
            if not response.choices[0] or not response.choices[0].message:
                DebugUtils.logger.error(f"single_exchange: No choices in response: {response}")
                return ""
            
            response_text = response.choices[0].message.content
            
            # Check for potential truncation
            TokenEstimationService.check_response_truncation(
                response_text=response_text,
                max_output_tokens=max_output_tokens,
                model=model,
                provider="OpenAI"
            )
            
            return response_text
        except Exception as e:
            ExceptionUtils.log_error_message(f"Error in single_exchange: {str(e)}")
            raise e

    def chat(self,  conversation_history: Optional[List[Dict[str, str]]] = None, 
             system_prompt: Optional[str] = None, best: bool = False) -> ChatResponseDto:
        """
        Stateless chat method that sends the provided conversation to the model.
        
        Args:
            conversation_history: Required non-empty list of messages (each with 'role' and 'content') We assume the latest message is populated by client.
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
            response = self.client.chat.completions.create(
                model=model,
                messages=messages,
                max_completion_tokens=max_output_tokens
            )
            api_end = time.time()
            DebugUtils.logger.info(f"API time: {api_end - api_start}")
            ai_response = response.choices[0].message.content if response.choices else ""
            
            # Check for potential truncation before cleaning
            if ai_response:
                TokenEstimationService.check_response_truncation(
                    response_text=ai_response,
                    max_output_tokens=max_output_tokens,
                    model=model,
                    provider="OpenAI"
                )
            
            ai_response_cleaned = JsonUtils.clean_return_ai_data(ai_response)
            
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
        if system_prompt:
            messages.append({"role": "system", "content": self._normalize_message_content(system_prompt)})
        for msg in managed_history:
            role = msg.get('role', 'user')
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

    def embed_texts(self, texts: List[str], model: str = "text-embedding-3-small") -> List[List[float]]:
        """
        Create embeddings for a list of texts using OpenAI's embeddings API.
        Returns a list of embedding vectors in the same order as inputs.
        Automatically chunks large batches to stay within API limits.
        """
        try:
            if texts is None or len(texts) == 0:
                raise ValueError("texts must be a non-empty list of strings")

            # Validate per-text token limits
            for i, text in enumerate(texts):
                token_count = self._count_tokens(text)
                if token_count > self.EMBEDDING_MAX_TOKENS_PER_TEXT:
                    error_msg = (
                        f"Text at index {i} exceeds token limit: "
                        f"{token_count} tokens (max {self.EMBEDDING_MAX_TOKENS_PER_TEXT})"
                    )
                    ExceptionUtils.log_error_message(error_msg)
                    raise ValueError(error_msg)

            # Calculate sizes for logging
            total_chars = sum(len(t) for t in texts)
            avg_chars = total_chars // len(texts) if texts else 0
            
            # Determine if batching is needed
            needs_batching = len(texts) > self.EMBEDDING_MAX_BATCH_SIZE
            num_batches = (len(texts) + self.EMBEDDING_MAX_BATCH_SIZE - 1) // self.EMBEDDING_MAX_BATCH_SIZE
            
            # Log request details
            DebugUtils.logger.info(
                f"embed_texts: Starting embedding request - "
                f"model={model}, texts={len(texts)}, "
                f"total_chars={total_chars}, avg_chars={avg_chars}, "
                f"batches={num_batches}"
            )
            
            # Warn on large batches
            if needs_batching:
                DebugUtils.logger.warning(
                    f"embed_texts: Splitting {len(texts)} texts into {num_batches} batches "
                    f"(limit: {self.EMBEDDING_MAX_BATCH_SIZE} per request)"
                )

            # Process in batches
            all_embeddings = []
            
            for batch_idx in range(num_batches):
                start_idx = batch_idx * self.EMBEDDING_MAX_BATCH_SIZE
                end_idx = min(start_idx + self.EMBEDDING_MAX_BATCH_SIZE, len(texts))
                batch_texts = texts[start_idx:end_idx]
                
                if needs_batching:
                    DebugUtils.logger.info(
                        f"embed_texts: Processing batch {batch_idx + 1}/{num_batches} "
                        f"(texts {start_idx} to {end_idx - 1})"
                    )
                
                # Make API call for this batch
                response = self.client.embeddings.create(
                    model=model,
                    input=batch_texts,
                )
                
                batch_embeddings = [item.embedding for item in response.data]
                all_embeddings.extend(batch_embeddings)
                
                if needs_batching:
                    DebugUtils.logger.info(
                        f"embed_texts: Batch {batch_idx + 1}/{num_batches} completed - "
                        f"received {len(batch_embeddings)} embeddings"
                    )
            
            # Log completion
            DebugUtils.logger.info(
                f"embed_texts: Successfully received {len(all_embeddings)} embeddings total"
            )
            
            return all_embeddings
            
        except Exception as e:
            ExceptionUtils.log_error_message(
                f"Error in embed_texts: {str(e)} "
                f"(attempted {len(texts) if texts else 0} texts)"
            )
            raise e

    def embed_text(self, text: str, model: str = "text-embedding-3-small") -> List[float]:
        """
        Convenience wrapper to create an embedding for a single text.
        """
        try:
            # Log single text embedding request
            DebugUtils.logger.info(
                f"embed_text: Embedding single text - "
                f"chars={len(text)}, model={model}"
            )
            
            embeddings = self.embed_texts([text], model=model)
            return embeddings[0]
        except Exception as e:
            ExceptionUtils.log_error_message(f"Error in embed_text: {str(e)}")
            raise e