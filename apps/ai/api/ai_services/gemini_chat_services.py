from google import genai
from google.genai import types
import json
from typing import Dict, Any, Optional, List, Union
import time
from apps.ai.api.dtos.chat_response_dto import ChatResponseDto, ChatMessageDto
from apps.ai.utils.debug_utils import DebugUtils
from apps.ai.utils.exception_utils import ExceptionUtils
from utils.json_utils import JsonUtils
from apps.ai.services.chat_service_interface import ChatServiceInterface  # Still in services
from apps.ai.api.ai_services.token_estimation_service import TokenEstimationService, ModelMetadata, TokenEstimationPolicy
import os
import re
import base64


class GeminiChatService(ChatServiceInterface):
    """
    Stateless service class for handling interactions with Gemini models.
    All conversation state must be passed as parameters.
    """
    
    def __init__(self):
        self.client = genai.Client(api_key=os.getenv('GEMINI_API_KEY'))
        self.best_model = 'gemini-2.5-pro'
        self.fast_model = 'gemini-2.5-flash-lite'
    
    def get_context_window(self, model: str) -> int:
        """
        Get the context window size for a given model.
        Delegates to unified ModelMetadata.
        """
        return ModelMetadata.get_context_window(model, default=131072)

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

    def single_exchange(
        self,
        prompt: str,
        sys_prompt: str,
        best: bool = False,
        temperature: float = 0.3,
        token_estimation_policy: Union[TokenEstimationPolicy, str] = TokenEstimationPolicy.GENEROUS
    ) -> str:
        """
        Execute a single exchange with Gemini.
        
        Args:
            prompt (str): Main prompt content
            sys_prompt (str): System prompt content
            best (bool): Whether to use the best model (Gemini 2.5 Pro) or fast model (Gemini 2.5 Flash Lite)
            token_estimation_policy: Output budget policy (generous, balanced, minimal, max)
            
        Returns:
            str: Response from Gemini
        """
        try:
            model = self.best_model if best else self.fast_model
            
            json_req = '\n - IMPORTANT: Always return responses as valid JSON without any natural language text. Do not include any explanations or natural language wrapper text in your responses. Follow json structure provided in this prompt.\n\n'
            validate_req = '\n - Finally, validate that your response is only in valid JSON format'
            combined_prompt = f"{sys_prompt} {json_req} {prompt} {validate_req}"
            
            prompt_tokens = self.estimate_tokens(prompt, sys_prompt)
            max_output_tokens = self.get_max_tokens(model, prompt_tokens, policy=token_estimation_policy)
            
            DebugUtils.logger.info(
                f"Request details:\nModel: {model}\nPrompt tokens: {prompt_tokens}\n"
                f"Max output tokens: {max_output_tokens}\nBest model: {best}"
            )
            
            message = self.client.models.generate_content(
                model=model, 
                contents=combined_prompt,
                config=types.GenerateContentConfig(
                    thinking_config=types.ThinkingConfig(include_thoughts=False), # Disables thinking
                    max_output_tokens=max_output_tokens,
                    temperature=temperature
                )
            )

            response_text = self._normalize_content_to_json_string(message.text)
            
            # Check for potential truncation
            TokenEstimationService.check_response_truncation(
                response_text=response_text,
                max_output_tokens=max_output_tokens,
                model=model,
                provider="Gemini"
            )
            
            return response_text
            
        except Exception as e:
            DebugUtils.logger.error(f"Error in single_exchange: {str(e)}")
            raise e

    @staticmethod
    def _validate_and_convert_file_data(file_data, max_size_mb: int = 100) -> bytes:
        """
        Convert various file_data formats to bytes with comprehensive validation.
        Handles: bytes, list of integers, strings, and file paths.
        
        Args:
            file_data: File data in various formats
            max_size_mb: Maximum file size in MB (default 100MB for Gemini API)
            
        Returns:
            bytes: Properly formatted bytes object
            
        Raises:
            TypeError: If file_data format is unsupported
            ValueError: If conversion fails, file exceeds size limit, or file is corrupted
        """
        max_size_bytes = max_size_mb * 1024 * 1024
        
        if isinstance(file_data, bytes):
            # Already bytes, validate integrity
            GeminiChatService._validate_file_integrity(file_data, max_size_bytes)
            return file_data
        elif isinstance(file_data, list):
            # List of integers - convert to bytes
            try:
                converted = bytes(file_data)
                # Validate the converted result
                GeminiChatService._validate_file_integrity(converted, max_size_bytes)
                return converted
            except (ValueError, TypeError) as e:
                if "exceeds limit" in str(e) or "corrupted" in str(e):
                    raise
                raise ValueError(f"Failed to convert list to bytes: {str(e)}")
        elif isinstance(file_data, str):
            # Could be file path or base64 string
            if os.path.isfile(file_data):
                try:
                    file_size = os.path.getsize(file_data)
                    if file_size > max_size_bytes:
                        raise ValueError(
                            f"File size ({file_size / (1024*1024):.1f}MB) exceeds "
                            f"limit of {max_size_mb}MB"
                        )
                    with open(file_data, 'rb') as f:
                        data = f.read()
                    GeminiChatService._validate_file_integrity(data, max_size_bytes)
                    return data
                except (IOError, ValueError) as e:
                    raise ValueError(f"Failed to read file '{file_data}': {str(e)}")
            else:
                # Try encoding as UTF-8
                try:
                    encoded = file_data.encode('utf-8')
                    if len(encoded) > max_size_bytes:
                        raise ValueError(
                            f"String size ({len(encoded) / (1024*1024):.1f}MB) exceeds "
                            f"limit of {max_size_mb}MB"
                        )
                    return encoded
                except UnicodeEncodeError as e:
                    raise ValueError(f"Failed to encode string as UTF-8: {str(e)}")
        elif hasattr(file_data, 'read'):
            # File-like object
            try:
                data = file_data.read()
                GeminiChatService._validate_file_integrity(data, max_size_bytes)
                return data
            except Exception as e:
                if "exceeds limit" in str(e) or "corrupted" in str(e):
                    raise
                raise ValueError(f"Failed to read from file-like object: {str(e)}")
        else:
            raise TypeError(
                f"Unsupported file_data type: {type(file_data).__name__}. "
                "Expected bytes, list of integers, string path, or file-like object."
            )
    
    @staticmethod
    def _validate_file_integrity(file_data: bytes, max_size_bytes: int) -> None:
        """
        Validate file integrity: size, content, and format.
        
        Args:
            file_data: The file data to validate
            max_size_bytes: Maximum allowed file size
            
        Raises:
            ValueError: If file is invalid or corrupted
        """
        # Check if empty
        if len(file_data) == 0:
            raise ValueError("File data is empty")
        
        # Check size
        if len(file_data) > max_size_bytes:
            raise ValueError(
                f"File size ({len(file_data) / (1024*1024):.1f}MB) exceeds "
                f"limit of {int(max_size_bytes / (1024*1024))}MB"
            )
        
        # Check for PDF header if appears to be PDF
        if file_data.startswith(b'%PDF'):
            # Valid PDF header found
            DebugUtils.logger.debug("PDF header validated: %PDF magic number present")
        elif len(file_data) > 4:
            # File might have been corrupted during conversion
            first_4_bytes = file_data[:4]
            if first_4_bytes == b'\x00\x00\x00\x00':
                raise ValueError(
                    f"File appears corrupted: First 4 bytes are null. "
                    f"This suggests data loss during conversion."
                )
            # Log warning but don't fail - might not be PDF
            DebugUtils.logger.warning(
                f"File does not start with PDF header. "
                f"First 4 bytes: {first_4_bytes} (as integers: {list(first_4_bytes)}). "
                f"This might indicate corruption or wrong file type."
            )

    def document_exchange(self, file_data: bytes, file_type: str, prompt: str, best: bool = False) -> str:
        """
        Execute a document exchange with Gemini.
        
        Args:
            file_data (bytes or compatible): File data (bytes, list, path, or file-like)
            file_type (str): MIME type of the file (e.g., 'application/pdf')
            prompt (str): Main prompt content
            best (bool): Whether to use the best model (Gemini 2.5 Pro) or fast model (Gemini 2.5 Flash Lite)
            
        Returns:
            str: Response from Gemini
            
        Raises:
            TypeError: If file_data format is invalid
            ValueError: If file processing or size validation fails
        """
        try:
            # Validate and convert file_data to bytes (includes size check)
            file_data = self._validate_and_convert_file_data(file_data)
            
            # Additional MIME type validation
            self._validate_mime_type(file_type)
            
            model = self.best_model if best else self.fast_model
            
            json_req = '\n - IMPORTANT: Always return responses as valid JSON without any natural language text. Do not include any explanations or natural language wrapper text in your responses. Follow json structure provided in this prompt.\n\n'
            validate_req = '\n - Finally, validate that your response is only in valid JSON format'
            combined_prompt = f"{json_req} {prompt} {validate_req}"
            
            prompt_tokens = self.estimate_tokens(prompt, '')
            max_output_tokens = self.get_max_tokens(model, prompt_tokens)
            
            file_size_mb = len(file_data) / (1024 * 1024)
            DebugUtils.logger.info(
                f"Request details:\nModel: {model}\nPrompt tokens: {prompt_tokens}\n"
                f"Max output tokens: {max_output_tokens}\nBest model: {best}"
            )
            DebugUtils.logger.info(f"document_exchange File size: {file_size_mb:.2f}MB, MIME type: {file_type}")
            
            message = self.client.models.generate_content(
                model=model, 
                contents=[
                    types.Part.from_bytes(
                        data=file_data,
                        mime_type=file_type
                    ),
                    types.Part.from_text(text=combined_prompt)
                ],
                config=types.GenerateContentConfig(
                    thinking_config=types.ThinkingConfig(include_thoughts=False), # Disables thinking
                    max_output_tokens=max_output_tokens
                )
            )
            
            DebugUtils.log_on_demand(f"Response text", f"{message.text}", toggle=False)
            
            response_text = self._normalize_content_to_json_string(message.text)
            
            # Check for potential truncation
            TokenEstimationService.check_response_truncation(
                response_text=response_text,
                max_output_tokens=max_output_tokens,
                model=model,
                provider="Gemini"
            )
            
            return response_text
            
        except Exception as e:
            DebugUtils.logger.error(f"Error in document_exchange: {str(e)}")
            raise e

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
            
            # Build contents array for Gemini API
            contents = []
            for msg in messages:
                contents.append(types.Part.from_text(text=msg['content']))
            
            response = self.client.models.generate_content(
                model=model,
                contents=contents,
                config=types.GenerateContentConfig(
                    thinking_config=types.ThinkingConfig(include_thoughts=False),
                    max_output_tokens=max_output_tokens
                )
            )
            api_end = time.time()
            DebugUtils.logger.info(f"API time: {api_end - api_start}")
            
            ai_response = response.text if response else ""
            
            # Check for potential truncation before cleaning
            if ai_response:
                TokenEstimationService.check_response_truncation(
                    response_text=ai_response,
                    max_output_tokens=max_output_tokens,
                    model=model,
                    provider="Gemini"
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
    
    @staticmethod
    def _validate_mime_type(file_type: str) -> None:
        """
        Validate that the MIME type is supported by Gemini API.
        
        Args:
            file_type (str): MIME type to validate
            
        Raises:
            ValueError: If MIME type is not supported
        """
        supported_types = {
            'application/pdf': 'PDF documents',
            'image/jpeg': 'JPEG images',
            'image/png': 'PNG images',
            'image/gif': 'GIF images',
            'image/webp': 'WebP images',
            'application/vnd.openxmlformats-officedocument.wordprocessingml.document': 'Word documents (.docx)',
            'application/vnd.openxmlformats-officedocument.presentationml.presentation': 'PowerPoint (.pptx)',
            'text/plain': 'Plain text files',
            'text/csv': 'CSV files'
        }
        
        if file_type not in supported_types:
            supported_list = ', '.join([f"{k} ({v})" for k, v in supported_types.items()])
            raise ValueError(
                f"Unsupported MIME type: {file_type}. "
                f"Supported types: {supported_list}"
            )
    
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
        # Convert Anthropic content blocks to a plain string'
        if raw_content is None:
            return None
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

        # Best effort: if it's valid JSON, normalize it; otherwise return as-is
        try:
            parsed = json.loads(cleaned)
            cleaned = json.dumps(parsed)
        except Exception:
            pass

        return cleaned