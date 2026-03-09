from typing import Tuple, Dict, Any, List, Union
import random
import threading
from apps.ai.api.dtos.request_data_dto import RequestDataDto
from apps.ai.constants.enums import AiProvider
from apps.ai.api.ai_services.anthropic_chat_services import AnthropicChatService
from apps.ai.api.ai_services.openai_chat_services import OpenAIChatService
from apps.ai.api.ai_services.gemini_chat_services import GeminiChatService
from apps.ai.api.ai_services.groq_chat_services import GroqChatService
from apps.ai.api.ai_services.token_estimation_service import (
    TokenEstimationService,
    ModelMetadata,
    TokenEstimationPolicy,
)
from apps.ai.utils.debug_utils import DebugUtils
from apps.ai.utils.exception_utils import ExceptionUtils


class AiManagementServices:
    _thread_local = threading.local()
    
    @classmethod
    def _get_services(cls) -> Dict[str, Any]:
        """
        Get or create cached service instances for the current thread.

        These service instances hold underlying SDK clients; using a single global cache
        risks concurrent access when calls are parallelized via threads. Thread-local
        caching preserves reuse while avoiding cross-thread client sharing.
        """
        if not hasattr(cls._thread_local, 'cached_services'):
            cls._thread_local.cached_services = {
                'openai': OpenAIChatService(),
                'anthropic': AnthropicChatService(),
                'gemini': GeminiChatService(),
                'groq': GroqChatService(),
            }
        return cls._thread_local.cached_services
    
    @staticmethod
    def get_random_provider() -> AiProvider:
        """
        Returns a random AI provider from the available providers.
        
        Returns:
            AiProvider: A randomly selected provider (GEMINI, ANTHROPIC, or OPENAI)
        """
        providers = [AiProvider.GEMINI, AiProvider.ANTHROPIC, AiProvider.OPENAI]
        random.shuffle(providers)
        return providers[0]
    
    @classmethod
    def _select_candidates_by_total_budget(cls, total_tokens: int) -> List[Tuple[AiProvider, bool, Any, str]]:
        """
        Select candidate providers based on total token budget.
        Returns list of (Provider, best_flag, service_instance, model_name).
        """
        services = cls._get_services()
        
        # Route based on total budget (prompt + output)
        if total_tokens <= 5000:
            # Small budget: prioritize fast/cheap models
            return [
                (AiProvider.GROQ, False, services['groq'], 'openai/gpt-oss-20b'),
                (AiProvider.GEMINI, False, services['gemini'], 'gemini-2.5-flash-lite'),
                (AiProvider.ANTHROPIC, False, services['anthropic'], 'claude-haiku-4-5-20251001'),
                (AiProvider.OPENAI, False, services['openai'], 'gpt-5-nano'),
            ]
        elif total_tokens <= 10000:
            # Medium-small: Groq best still viable, fast Gemini/Anthropic
            return [
                (AiProvider.GROQ, True, services['groq'], 'openai/gpt-oss-120b'),
                (AiProvider.GEMINI, False, services['gemini'], 'gemini-2.5-flash-lite'),
                (AiProvider.ANTHROPIC, False, services['anthropic'], 'claude-haiku-4-5-20251001'),
            ]
        elif total_tokens <= 70000:
            # Medium-large: Best Anthropic/Gemini, fast OpenAI
            return [
                (AiProvider.ANTHROPIC, True, services['anthropic'], 'claude-haiku-4-5'),
                (AiProvider.GEMINI, False, services['gemini'], 'gemini-2.5-flash-lite'),
                (AiProvider.OPENAI, False, services['openai'], 'gpt-5-nano'),
            ]
        elif total_tokens <= 200000:
            # Large: Best models from Anthropic, Gemini, OpenAI
            return [
                (AiProvider.ANTHROPIC, True, services['anthropic'], 'claude-haiku-4-5'),
                (AiProvider.GEMINI, True, services['gemini'], 'gemini-2.5-pro'),
                (AiProvider.OPENAI, True, services['openai'], 'gpt-5'),
            ]
        elif total_tokens <= 400000:
            # Very large: OpenAI best or Gemini Pro
            return [
                (AiProvider.OPENAI, True, services['openai'], 'gpt-5'),
                (AiProvider.GEMINI, True, services['gemini'], 'gemini-2.5-pro'),
            ]
        else:
            # Massive: Only Gemini Pro has 1M context
            return [
                (AiProvider.GEMINI, True, services['gemini'], 'gemini-2.5-pro'),
            ]
    
    @staticmethod
    def _filter_by_capability(
        candidates: List[Tuple[AiProvider, bool, Any, str]],
        prompt_tokens: int,
        required_output_tokens: int,
        total_tokens: int
    ) -> List[Tuple[AiProvider, bool, Any, str]]:
        """
        Filter candidates by context window and output cap constraints.
        Returns only viable candidates that can handle the request.
        """
        viable = []
        
        for provider, best, service, model_name in candidates:
            context_window = ModelMetadata.get_context_window(model_name)
            output_cap = ModelMetadata.get_max_output_cap(model_name)
            
            # Check context window constraint
            if total_tokens > context_window:
                DebugUtils.logger.debug(
                    f"Skipping {model_name}: total {total_tokens} > context {context_window}"
                )
                continue
            
            # Check output cap constraint
            if required_output_tokens > output_cap:
                DebugUtils.logger.debug(
                    f"Skipping {model_name}: required output {required_output_tokens} > cap {output_cap}"
                )
                continue
            
            # This candidate can handle the request
            viable.append((provider, best, service, model_name))
        
        return viable
    
    def single_exchange_auto(
        self,
        built_prompt: str,
        system_prompt: str,
        token_estimation_policy: Union[TokenEstimationPolicy, str] = TokenEstimationPolicy.GENEROUS,
        temperature: float = 0.3,
    ) -> str:
        """
        Automatically select the appropriate model based on total token budget.
        Routes by total budget (prompt + output), validates context window and output caps.
        
        Args:
            built_prompt: The main prompt content
            system_prompt: System prompt content
            
        Returns:
            Response from the AI model
        """
        # Calculate full token budget
        prompt_tokens = TokenEstimationService.estimate_prompt_tokens(built_prompt, system_prompt)
        required_output_tokens = TokenEstimationService.suggest_output_target_tokens(
            prompt_tokens,
            policy=token_estimation_policy
        )
        total_tokens = prompt_tokens + required_output_tokens
        
        DebugUtils.logger.info(
            f"Token budget: prompt={prompt_tokens}, output={required_output_tokens}, total={total_tokens}"
        )
        
        # Select candidates by total budget
        candidates = self._select_candidates_by_total_budget(total_tokens)
        
        # Filter by capability (context window and output cap)
        viable_candidates = self._filter_by_capability(
            candidates,
            prompt_tokens,
            required_output_tokens,
            total_tokens
        )
        
        # Randomize candidate order to avoid retrying same provider repeatedly
        random.shuffle(viable_candidates)
        
        if not viable_candidates:
            # No models can handle the original request - select best possible candidate
            # and adjust output tokens to fit that model
            
            best_candidate = None
            best_context_window = 0
            
            # Find the model with the largest context window
            for provider, best_flag, service, model_name in candidates:
                context_window = ModelMetadata.get_context_window(model_name)
                if context_window > best_context_window:
                    best_context_window = context_window
                    best_candidate = (provider, best_flag, service, model_name)
            
            if best_candidate is None:
                raise ValueError("No candidates available (unexpected state)")
            
            # Adjust output tokens to fit the best model
            adjusted_output_tokens = max(1000, best_context_window - prompt_tokens)
            
            DebugUtils.logger.warning(
                f"No viable candidates for original request. Adjusting to best model: "
                f"{best_candidate[3]} with adjusted output: {adjusted_output_tokens} tokens "
                f"(original: {required_output_tokens}, context: {best_context_window})"
            )
            
            # Try the best candidate with adjusted tokens
            provider, best, service, model_name = best_candidate
            try:
                DebugUtils.logger.info(f"Attempting fallback {provider.name} ({model_name}) with adjusted tokens")
                result = service.single_exchange(
                    built_prompt,
                    system_prompt,
                    best,
                    temperature=temperature,
                    token_estimation_policy=token_estimation_policy
                )
                
                if result is not None:
                    DebugUtils.logger.info(f"Success with fallback {provider.name}")
                    return result
                
            except Exception as e:
                DebugUtils.logger.error(f"Fallback attempt failed with {provider.name}: {str(e)}")
                raise ValueError(
                    f"Could not handle request even with best candidate: "
                    f"prompt={prompt_tokens}, original_output={required_output_tokens}, "
                    f"adjusted_output={adjusted_output_tokens}, total={prompt_tokens + adjusted_output_tokens}"
                ) from e
            
            raise ValueError(
                f"No viable candidates and fallback returned None: "
                f"prompt={prompt_tokens}, adjusted_output={adjusted_output_tokens}"
            )
        
        DebugUtils.logger.info(
            f"Trying {len(viable_candidates)} viable candidates: "
            f"{[p.name for p, _, _, _ in viable_candidates]}"
        )
        
        last_error = None
        
        # Try each viable candidate
        for provider, best, service, model_name in viable_candidates:
            try:
                DebugUtils.logger.info(f"Attempting {provider.name} ({model_name})")
                
                result = service.single_exchange(
                    built_prompt,
                    system_prompt,
                    best,
                    temperature=temperature,
                    token_estimation_policy=token_estimation_policy
                )
                
                # Accept any non-None result (empty strings are valid)
                if result is not None:
                    DebugUtils.logger.info(f"Success with {provider.name}")
                    return result
                else:
                    DebugUtils.logger.warning(f"None result from {provider.name}")
            
            except Exception as e:
                DebugUtils.logger.error(f"Error with {provider.name}: {str(e)}")
                last_error = e
        
        # All candidates failed
        error_msg = f"All {len(viable_candidates)} candidates failed"
        DebugUtils.logger.error(error_msg)
        
        if last_error:
            raise last_error
        raise RuntimeError(error_msg)
    
    def single_exchange(
        self,
        built_prompt: str,
        system_prompt: str,
        aiProvider: AiProvider = AiProvider.ANTHROPIC,
        best: bool = False,
        attempts: int = 0,
        temperature: float = 0.3,
        token_estimation_policy: Union[TokenEstimationPolicy, str] = TokenEstimationPolicy.GENEROUS
    ):
        try:
            if attempts > 0:
                DebugUtils.logger.info(f"Single exchange: {attempts} {aiProvider.name}")
                
            DebugUtils.log_on_demand('call_ai', built_prompt, toggle=False)
            
            DebugUtils.logger.info(
                f"{aiProvider.name} single_exchange - delegating token budgeting to provider service"
            )

            # Get cached service instances to avoid uninitialized variables
            services = self._get_services()
            
            run_result = ''
            single_exchange_kwargs = {
                'temperature': temperature,
                'token_estimation_policy': token_estimation_policy
            }
            match aiProvider.name:  # pylint: disable=no-else-return
                case AiProvider.OPENAI.name:
                    run_result = services['openai'].single_exchange(built_prompt, system_prompt, best, **single_exchange_kwargs)
                case AiProvider.ANTHROPIC.name:
                    run_result = services['anthropic'].single_exchange(built_prompt, system_prompt, best, **single_exchange_kwargs)
                case AiProvider.GEMINI.name:
                    run_result = services['gemini'].single_exchange(built_prompt, system_prompt, best, **single_exchange_kwargs)
                case AiProvider.GROQ.name:
                    run_result = services['groq'].single_exchange(built_prompt, system_prompt, best, **single_exchange_kwargs)
                case _:
                    # Fallback to OPENAI by default
                    run_result = services['openai'].single_exchange(built_prompt, system_prompt, best, **single_exchange_kwargs)
            if run_result is None or len(run_result) == 0:
                return self.retry_single_exchange(
                    built_prompt, system_prompt, aiProvider, best, attempts, None,
                    temperature=temperature, token_estimation_policy=token_estimation_policy
                )
            
            return run_result
        
        except RuntimeError:
            # Let retry exhaustion errors propagate - don't retry again
            raise
        except Exception as e:
            DebugUtils.logger.error(f"Error in single_exchange: Provider {aiProvider.name}")
            ExceptionUtils.log_exception(e)
            return self.retry_single_exchange(
                built_prompt, system_prompt, aiProvider, best, attempts, e,
                temperature=temperature, token_estimation_policy=token_estimation_policy
            )
        
    def retry_single_exchange(
        self,
        built_prompt: str,
        system_prompt: str,
        aiProvider: AiProvider,
        best: bool = False,
        attempts: int = 0,
        error: Exception | None = None,
        temperature: float = 0.3,
        token_estimation_policy: Union[TokenEstimationPolicy, str] = TokenEstimationPolicy.GENEROUS
    ):
        DebugUtils.logger.info(f"Retry single exchange: attempt {attempts} after {aiProvider.name} failed")
        
        # Check if we've exhausted retry attempts
        if attempts >= 2:
            error_context = f"after {attempts} attempts, last provider: {aiProvider.name}"
            if error:
                ExceptionUtils.log_error_message(f"All retries exhausted {error_context}: {str(error)}")
                raise RuntimeError(f"All retry attempts failed {error_context}") from error
            else:
                ExceptionUtils.log_error_message(f"All retries exhausted {error_context}: empty result")
                raise RuntimeError(f"All retry attempts failed {error_context}: empty or None result")
        
        # Route to next provider with corrected log messages
        retry_kwargs = {
            'temperature': temperature,
            'token_estimation_policy': token_estimation_policy
        }
        match aiProvider.name:
            case AiProvider.OPENAI.name:
                next_provider = AiProvider.ANTHROPIC
                DebugUtils.logger.info(f"Retrying with {next_provider.name} (attempt {attempts + 1})")
                return self.single_exchange(built_prompt, system_prompt, aiProvider=next_provider, best=best, attempts=attempts + 1, **retry_kwargs)
            case AiProvider.GEMINI.name:
                next_provider = AiProvider.OPENAI
                DebugUtils.logger.info(f"Retrying with {next_provider.name} (attempt {attempts + 1})")
                return self.single_exchange(built_prompt, system_prompt, aiProvider=next_provider, best=True, attempts=attempts + 1, **retry_kwargs)
            case AiProvider.ANTHROPIC.name:
                next_provider = AiProvider.GROQ
                DebugUtils.logger.info(f"Retrying with {next_provider.name} (attempt {attempts + 1})")
                return self.single_exchange(built_prompt, system_prompt, aiProvider=next_provider, best=best, attempts=attempts + 1, **retry_kwargs)
            case AiProvider.GROQ.name:
                next_provider = AiProvider.ANTHROPIC
                DebugUtils.logger.info(f"Retrying with {next_provider.name} (attempt {attempts + 1})")
                return self.single_exchange(built_prompt, system_prompt, aiProvider=next_provider, best=best, attempts=attempts + 1, **retry_kwargs)
            case _:
                # Fallback to OPENAI by default
                next_provider = AiProvider.OPENAI
                DebugUtils.logger.info(f"Retrying with {next_provider.name} (fallback, attempt {attempts + 1})")
                return self.single_exchange(built_prompt, system_prompt, aiProvider=next_provider, best=best, attempts=attempts + 1, **retry_kwargs)