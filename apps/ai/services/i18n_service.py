import copy
from concurrent.futures import ThreadPoolExecutor, as_completed

from apps.ai.constants.enums import AiProvider
from apps.ai.prompts.prompt_utils_i18n import PromptUtilsI18n
from apps.ai.api.dtos.request_data_dto import RequestDataDto
from apps.ai.api.ai_services.ai_management_services import AiManagementServices
from apps.ai.utils.debug_utils import DebugUtils
from apps.ai.utils.i18n_chunk_utils import I18nChunkUtils
from utils.json_utils import JsonUtils
from apps.ai.utils.exception_utils import ExceptionUtils


class I18nService:
    _RETRY_TEMPERATURES = [0.3, 0.4, 0.6]

    def __init__(self):
        pass

    def generate_i18n(self, request_dto: RequestDataDto, attempts: int = 0):  
        try:
            temperature = self._RETRY_TEMPERATURES[attempts] if attempts < len(self._RETRY_TEMPERATURES) else 0.6
            # Get the i18n file from request
            i18n_file = request_dto.ai_task_inputs.get('i18nFile', None)
            if i18n_file is None:
                return None
            
            # Split into chunks for parallel processing
            chunks = I18nChunkUtils.split_i18n_json_into_chunks(i18n_file)
            
            # If only one chunk, process normally without thread overhead
            if len(chunks) <= 1:
                DebugUtils.logger.info("i18n file is small (single chunk), processing sequentially")
                result = self._process_single_i18n_request(request_dto, temperature=temperature)
                if result is None:
                    raise Exception("i18n file is small (single chunk) but returned None")
                else:
                    return result
            
            # Process multiple chunks in parallel
            DebugUtils.logger.info(f"Processing {len(chunks)} i18n chunks in parallel")
            chunk_results = {}
            
            with ThreadPoolExecutor(max_workers=4) as executor:
                futures = {}
                
                # Submit all chunks for processing
                for chunk_data in chunks:
                    # Create a deep copy of request_dto
                    chunk_dto = copy.deepcopy(request_dto)
                    # Replace i18nFile with just this chunk
                    chunk_dto.ai_task_inputs['i18nFile'] = chunk_data['json_chunk']
                    
                    # Submit to executor
                    future = executor.submit(
                        self._process_single_i18n_request,
                        chunk_dto,
                        temperature=temperature
                    )
                    futures[future] = chunk_data['index']
                
                # Collect results as they complete
                for future in as_completed(futures):
                    chunk_index = futures[future]
                    try:
                        result = future.result()
                        chunk_results[chunk_index] = result
                        DebugUtils.logger.info(f"Chunk {chunk_index} processed successfully")
                    except Exception as e:
                        ExceptionUtils.log_exception(e)
                        DebugUtils.logger.error(f"Failed to process chunk {chunk_index}")
                        if attempts < 3:
                            return self.generate_i18n(request_dto, attempts + 1)
                        else:
                            return None
            
            # Verify all chunks were processed
            if len(chunk_results) != len(chunks):
                DebugUtils.logger.error(f"Missing results: got {len(chunk_results)}/{len(chunks)} chunks")
                if attempts < 3:
                    return self.generate_i18n(request_dto, attempts + 1)
                else:
                    return None
            
            # Merge chunks into single result
            merged_result = I18nChunkUtils.merge_i18n_chunks(chunk_results)
            DebugUtils.logger.info("Successfully merged all i18n chunks")
            return merged_result
            
        except Exception as e:
            ExceptionUtils.log_exception(e)
            if attempts < 3:
                return self.generate_i18n(request_dto, attempts + 1)
            else:
                return None
    
    def _process_single_i18n_request(self, request_dto: RequestDataDto, temperature: float = 0.3):
        """
        Process a single i18n request (full file or chunk).

        Args:
            request_dto: Request DTO containing i18n file data
            temperature: Temperature for the AI call (escalates on retry)

        Returns:
            Cleaned/parsed JSON response from LLM
        """
        built_prompt = PromptUtilsI18n.generate_instructional_language_change_prompt(request_dto)
        chatService = AiManagementServices()
        run_result = chatService.single_exchange(
            built_prompt, 
            f'You are an expert translator of all languages in the world. You understand i18n standards',
            aiProvider=AiProvider.GEMINI,
            best=False,
            temperature=temperature
        )
        if run_result is None or len(run_result) == 0:
            return None
        text = run_result.get("message") if isinstance(run_result, dict) else run_result
        cleaned_data = JsonUtils.clean_return_ai_data(text)
        return cleaned_data
        
    def retry_generate_i18n(self, request_dto: RequestDataDto, attempts: int = 0):
        if attempts < 3:
            attempts = attempts + 1
            return self.generate_i18n(request_dto, attempts)
        else:
            return None

                