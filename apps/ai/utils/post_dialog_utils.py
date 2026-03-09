import json
import copy
from dataclasses import dataclass
from apps.ai.api.dtos.dialog_line_dto import DialogLineDto
from apps.ai.api.dtos.request_data_dto import RequestDataDto
from apps.ai.api.dtos.vocabulary_wrapper_dto import VocabularyWrapperDto
from apps.ai.api.dtos.dialog_dto import DialogDto
from apps.ai.services.ai_job_response_services import AiJobResponseServices
from apps.ai.constants.enums import WebhookEvent, DrillType, PromptType
from apps.ai.utils.debug_utils import DebugUtils
from apps.ai.utils.exception_utils import ExceptionUtils
from apps.ai.services.webhook_services import WebhookServices
from apps.ai.api.dtos.vocabulary_data_item_dto import VocabularyDataItemDto
from apps.ai.utils.file_reader_utils import FileReaderUtils
from apps.ai.utils.text_utils import TextUtils


@dataclass
class _ActivityProcessingArgs:
    """Private class for encapsulating dialog processing arguments."""
    vocab_chunk: VocabularyWrapperDto
    request_dto: RequestDataDto
    supports_voice: bool
    lesson_position: int
    dialog_dto: DialogDto
    lesson_flow_group: int = 0


class PostDialogUtils:
    def __init__(self):
        pass
    
    @staticmethod
    def new_lesson_flow_group(lesson_flow_group: int, lesson_position: int):
        lesson_position = 0
        DebugUtils.logger.info(f'new_lesson_flow_group lesson_flow_group was {lesson_flow_group} and lesson_position was {lesson_position}')
        result = {
            'lesson_flow_group': lesson_flow_group + 1000,
            'lesson_position': lesson_position
        }
        DebugUtils.logger.info(f'new_lesson_flow_group result was {result}')
        return result

    @staticmethod
    def increment_lesson_position(lesson_position: int):
        """
        Increment the lesson position by 1 and log the change.
        
        Args:
            lesson_position: The current lesson position
            
        Returns:
            int: The incremented lesson position
        """
        DebugUtils.logger.info(f'increment_lesson_position lesson position is {lesson_position}')
        lesson_position = lesson_position + 1
        DebugUtils.logger.info(f'increment_lesson_position lesson position is now {lesson_position}')
        return lesson_position
    


    @staticmethod
    def create_request_dto_instance(request_dto: RequestDataDto, lesson_position: int, lesson_flow_group: int = 0):
        """
        Create a deep copy of request_dto with updated lesson position and flow group metadata.
        
        Args:
            request_dto: The original request DTO to copy
            lesson_position: The lesson position to set in metadata
            lesson_flow_group: The lesson flow group to set in metadata (default 0)
            
        Returns:
            RequestDataDto: Deep copy with updated metadata
        """
        copied_dto = copy.deepcopy(request_dto)
        copied_dto.metadata['lessonPosition'] = lesson_position + lesson_flow_group
        copied_dto.metadata['lessonFlowGroup'] = lesson_flow_group
        return copied_dto

    @staticmethod
    def split_vocabularies(chunk_size: int, dialog_dto: DialogDto):
        """
        Split vocabularies into chunks with intelligent distribution.
        Ensures that if there are multiple chunks, each chunk has a minimum of 3 elements.
        Returns VocabularyWrapperDto objects with deep copies of vocabularies and reindexed items.
        
        Args:
            chunk_size: Maximum/target number of vocabularies per chunk
            dialog_dto: The dialog DTO containing vocabularies to split
            
        Returns:
            List of VocabularyWrapperDto objects (each with reindexed data items and sequential index)
            
        Raises:
            ValueError: If chunk_size is not positive
        
        Examples:
            - 10 vocabularies, chunk_size=8 → [5, 5] (not [8, 2])
            - 10 vocabularies, chunk_size=7 → [5, 5] (not [7, 3])
            - 11 vocabularies, chunk_size=8 → [5, 6] or [6, 5]
            - 5 vocabularies, chunk_size=8 → [5] (single chunk)
        """
        if chunk_size <= 0:
            raise ValueError("chunk_size must be positive")
        
        if not dialog_dto.vocabularies.data:
            return []

        vocab_data = dialog_dto.vocabularies.data
        total_vocabs = len(vocab_data)
        
        # If total vocabularies fit in one chunk, return as single chunk
        if total_vocabs <= chunk_size:
            chunk_data = copy.deepcopy(vocab_data)
            for index, vocabulary_data_item in enumerate(chunk_data):
                vocabulary_data_item.index = index
            
            vocabulary_wrapper = VocabularyWrapperDto(
                instruction=dialog_dto.vocabularies.instruction,
                index=0,
                type=dialog_dto.vocabularies.type,
                data=chunk_data
            )
            return [vocabulary_wrapper]
        
        # Calculate number of chunks needed
        num_chunks = (total_vocabs + chunk_size - 1) // chunk_size  # Ceiling division
        
        # Distribute vocabularies evenly across chunks
        # Check if we can meet minimum of 3 items per chunk
        min_per_chunk = total_vocabs // num_chunks
        remainder = total_vocabs % num_chunks
        
        # If minimum per chunk is less than 3 and we have multiple chunks, 
        # try to merge chunks to ensure each has at least 3 items
        if min_per_chunk < 3 and num_chunks > 1:
            # Reduce number of chunks
            num_chunks = max(1, total_vocabs // 3)
            min_per_chunk = total_vocabs // num_chunks
            remainder = total_vocabs % num_chunks
        
        chunks = []
        chunk_index = 0
        start_idx = 0
        
        for i in range(num_chunks):
            # Distribute remainder evenly: first 'remainder' chunks get +1 item
            items_in_chunk = min_per_chunk + (1 if i < remainder else 0)
            end_idx = start_idx + items_in_chunk
            
            # Make a deep copy of the chunk
            chunk_data = copy.deepcopy(vocab_data[start_idx:end_idx])
            
            # Reindex each vocabulary in the chunk starting from 0
            for index, vocabulary_data_item in enumerate(chunk_data):
                vocabulary_data_item.index = index
            
            # Create a VocabularyWrapperDto with the same instruction and type, but sequential index
            vocabulary_wrapper = VocabularyWrapperDto(
                instruction=dialog_dto.vocabularies.instruction,
                index=chunk_index,
                type=dialog_dto.vocabularies.type,
                data=chunk_data
            )
            chunks.append(vocabulary_wrapper)
            chunk_index += 1
            start_idx = end_idx
        
        return chunks

    @staticmethod
    def generate_lesson_inputs_response(request_dto: RequestDataDto, lesson_position: int, lesson_flow_group: int, vocab_chunk: VocabularyWrapperDto, webhook_url: str):
        """
        Generate a lesson inputs response for a vocabulary chunk and send to webhook.
        
        Args:
            request_dto: The request DTO
            lesson_position: The lesson position
            lesson_flow_group: The lesson flow group
            vocab_chunk: The vocabulary chunk to process
            webhook_url: The webhook URL to send the response to
            
        Returns:
            dict: The generated response
        """
        req = PostDialogUtils.create_request_dto_instance(request_dto, lesson_position, lesson_flow_group)
        vocab_chunk.type = DrillType.LESSON_INPUTS.value
        response = AiJobResponseServices.generate_completed_response(
            req,
            data=vocab_chunk,
            type=WebhookEvent.LESSON_INPUTS_GENERATED
        )
        WebhookServices.send_data_to_webhook(request_dto=response, webhook_url=webhook_url, label='response_lesson_inputs_to_webhook')
        return response

    @staticmethod
    def send_vocabularies_to_webhook(dialog_dto: DialogDto, request_dto: RequestDataDto, vocabulary_services):
        """
        Send vocabularies to webhook with logging.
        
        Args:
            dialog_dto: The dialog DTO containing vocabularies
            request_dto: The request DTO
            vocabulary_services: The vocabulary services instance
        """
        DebugUtils.log_on_demand('Sending created vocabularies', dialog_dto.to_dict(), toggle=False)
        vocabulary_services.response_vocabularies_to_webhook(
            vocabularies=dialog_dto.vocabularies, 
            request_dto=copy.deepcopy(request_dto)
        )

    @staticmethod
    def sync_syllabus_vocabularies_to_dialog(dialog_dto: DialogDto, request_dto: RequestDataDto, vocab_max_count: int = 15) -> None:
        """
        Syncs syllabus vocabularies from request_dto with dialog_dto vocabularies.
        Prioritizes all syllabus vocabularies first, then adds dialog vocabularies up to vocab_max_count.
        
        Args:
            dialog_dto: The dialog DTO containing existing vocabularies
            request_dto: The request DTO containing syllabus_vocabularies in ai_task_inputs
        """
        
        # Extract syllabus vocabularies from request_dto
        syllabus_vocabularies = request_dto.ai_task_inputs.get('syllabus_vocabularies', [])
        
        # Handle edge case: empty or None syllabus_vocabularies
        if not syllabus_vocabularies:
            return
        
        dialog_content_config = FileReaderUtils.read_dialog_content_config() 
        level = request_dto.course_data.get('level', 3)
        
        # Get voice_id from existing vocabularies or use default
        default_voice_id = 'MALE_1'
        if dialog_dto.vocabularies and len(dialog_dto.vocabularies.data) > 0:
            # Reuse voice_id from first existing vocabulary if available
            first_vocab = dialog_dto.vocabularies.data[0]
            if hasattr(first_vocab, 'voice_id') and first_vocab.voice_id:
                default_voice_id = first_vocab.voice_id
        
        # Create a set of existing vocabulary terms (case-insensitive, locale-aware)
        existing_terms = {TextUtils.normalize_text_for_comparison(vocab.text) for vocab in dialog_dto.vocabularies.data if hasattr(vocab, 'text') and vocab.text}
        
        # Start with syllabus vocabularies (highest priority)
        final_vocabularies = []
        
        # Add all syllabus vocabularies that don't already exist
        for syllabus_vocab in syllabus_vocabularies:
            term = syllabus_vocab.get('term', '')
            definition = syllabus_vocab.get('definition', '')
            
            # Skip if term is empty
            if not term:
                continue
            
            # Check if term exists (case-insensitive, locale-aware)
            if TextUtils.normalize_text_for_comparison(term) not in existing_terms:
                # Create new VocabularyDataItemDto with proper initialization
                json_data = {
                    'value': term,
                    'explanation': definition,
                    'voice_id': default_voice_id,
                    'part_of_speech': ""
                }
                new_vocab = VocabularyDataItemDto(index=len(final_vocabularies), jsonData=json_data)
                final_vocabularies.append(new_vocab)
                # Add to existing_terms set to avoid duplicates (locale-aware)
                existing_terms.add(TextUtils.normalize_text_for_comparison(term))
        
        # Then add dialog vocabularies up to vocab_max_count
        for vocab in dialog_dto.vocabularies.data:
            # Stop if we've reached the max count
            if len(final_vocabularies) >= vocab_max_count:
                break
            
            # Reindex the vocabulary item
            vocab.index = len(final_vocabularies)
            final_vocabularies.append(vocab)
        
        # Update dialog_dto with the final vocabulary list
        dialog_dto.vocabularies.data = final_vocabularies


    @staticmethod
    def find_dialog_lines(dialog_dto: DialogDto, chunk_data: list):
        """
        Find dialog lines that contain vocabulary terms from the chunk data.
        
        Args:
            dialog_dto: The dialog DTO containing lines
            chunk_data: List of vocabulary data to search for in lines
            
        Returns:
            List of dialog lines that contain at least one term
        """
        # Extract vocabulary values from chunk data, filtering out None/empty values
        terms = [vocab.jsonData['value'] for vocab in chunk_data if vocab.jsonData and vocab.jsonData.get('value')]
        
        lines = dialog_dto.lines
        
        # Normalize all terms for case-insensitive, locale-aware comparison
        terms_normalized = [TextUtils.normalize_text_for_comparison(term) for term in terms]
        
        # Filter lines that contain at least one of the terms (case-insensitive, locale-aware)
        matching_lines = [
            line for line in lines
            if any(term in TextUtils.normalize_text_for_comparison(line.content) for term in terms_normalized)
        ]
        
        return matching_lines

    @staticmethod
    def handle_flashcard_kanji(args: _ActivityProcessingArgs, vocabulary_services):
        """
        For CJK languages (JA/ZH/KO), enqueue a single kanji/character flashcard drill using inverted flashcards.

        Returns:
            int: Updated lesson position (incremented once for this step regardless of language match).
        """
        args.lesson_position = PostDialogUtils.increment_lesson_position(args.lesson_position)
        target_language_code = args.request_dto.course_data['courseLanguageCode']

        if (
            'ja' in target_language_code.lower()
            or 'zh' in target_language_code.lower()
            or 'ko' in target_language_code.lower()
        ):
            req_dto = PostDialogUtils.create_request_dto_instance(
                args.request_dto, args.lesson_position, args.lesson_flow_group
            )
            req_dto.ai_task_inputs['invertedFlashcards'] = True

            vocabulary_services.handle_drills_for_combining_vocabulary_and_dialog(
                vocabularies=args.vocab_chunk.data,
                lines=args.dialog_dto.lines,
                request_dto=req_dto,
                drill_type=DrillType.FLASH_CARD,
                prompt_type=PromptType.FLASH_CARD_KANJI,
                item_count=1,
            )

        return args.lesson_position

    @staticmethod
    def handle_syntax_drill(
        dialog_lines: list[DialogLineDto],
        request_dto: RequestDataDto,
        prompt_type,
        lesson_position: int,
        lesson_flow_group: int,
        vocabulary_services,
        item_count: int = 3
    ):
        """
        Handle syntax drill for dialog lines, checking language compatibility first.
        
        Args:
            dialog_lines: List of dialog lines to process
            request_dto: The request DTO
            prompt_type: The prompt type for the drill
            lesson_position: The current lesson position
            lesson_flow_group: The lesson flow group
            vocabulary_services: The vocabulary services instance
            
        Returns:
            int: The lesson position
        """
        instructional_language = request_dto.course_data['instructionalLanguageName']
        target_language = request_dto.course_data['courseLanguageName']
        
        if instructional_language == target_language:
            return lesson_position
        
        request_dto = PostDialogUtils.create_request_dto_instance(request_dto, lesson_position, lesson_flow_group)
        if prompt_type.name == 'FLASH_CARD_SYNTAX_INVERSE':
            request_dto.ai_task_inputs['invertedFlashcards'] = True
        else:
            request_dto.ai_task_inputs['invertedFlashcards'] = False
        
        vocabulary_services.handle_drills_for_dialog(
            lines=dialog_lines,
            request_dto=request_dto,
            drill_type=DrillType.FLASH_CARD,
            prompt_type=prompt_type,
            item_count=item_count
        )
        return lesson_position

    @staticmethod
    def filter_dialog_lines_for_syntax_drill(dialog_dto: DialogDto, item_count: int) -> list[DialogLineDto]:
        """
        Filter dialog lines by removing the 2 longest outliers, then selecting the item_count longest remaining lines.
        Ensures the original dialog_dto.lines remains unchanged by cloning before manipulation.
        
        Args:
            dialog_dto: The dialog DTO containing lines to filter
            item_count: Number of lines to select after removing outliers
            
        Returns:
            List of filtered DialogLineDto objects
        """
        # Clone the lines to ensure original dialog_dto.lines remains unchanged
        lines_copy = copy.deepcopy(dialog_dto.lines)
        
        # Handle edge cases
        if not lines_copy or len(lines_copy) <= 2:
            return []
        
        # Sort lines by content length in descending order
        sorted_lines = sorted(lines_copy, key=lambda line: len(line.content), reverse=True)
        
        # Remove the top 2 longest lines (outliers)
        remaining_lines = sorted_lines[2:]
        
        # If we don't have enough lines after removing outliers, return all remaining
        if len(remaining_lines) < item_count:
            return remaining_lines
        
        # Select the top item_count longest lines from remaining
        filtered_lines = remaining_lines[:item_count]
        
        return filtered_lines

    @staticmethod
    def response_dialog_lines_to_webhook(lines: list[DialogLineDto], generated_dialog: any, request_dto:RequestDataDto):
        try:

            # new_lines = self._get_voice_from_provider(lines, request_data)
            
            response = AiJobResponseServices.generate_completed_response(
                request_dto = request_dto,
                data = {
                    **generated_dialog,
                    
                    'lines': list(map(lambda line: line.__to_dict__(), lines))
                },
                type = WebhookEvent.DIALOG_GENERATED
            )
            
            response = {
                'dialog_lines': (None, json.dumps(response.__to_dict__()), 'application/json'),
            }

            DebugUtils.log_on_demand(f"response_dialog_lines_to_webhook ", response, toggle=False)
            WebhookServices.send_data_to_webhook(request_dto=request_dto, files = response, label ='response_dialog_lines_to_webhook')
            
        except Exception as e:
            ExceptionUtils.log_exception(e)
            raise e  