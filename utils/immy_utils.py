from random import shuffle
from typing import List

class ImmyUtils:
    
    @staticmethod
    def split_array(arr, num_parts):
        if num_parts <= 0:
            raise ValueError("Number of parts must be positive")
        if not arr:
            return tuple([] for _ in range(num_parts))
            
        n = len(arr)
        base_size = n // num_parts
        remainder = n % num_parts
        
        result = []
        current_position = 0
        
        for i in range(num_parts):
            part_size = base_size + (1 if i < remainder else 0)
            current_part = list(arr[current_position:current_position + part_size])
            shuffle(current_part)
            result.append(current_part)
            current_position += part_size
            
        return tuple(result)
    
    @staticmethod
    def split_dialog_lines_by_sentences(dialog_lines: List) -> List:
        """
        Takes a list of DialogLineDto objects and splits each line's content by periods.
        Creates a new DialogLineDto for each sentence, preserving other fields.
        Returns a potentially longer list of DialogLineDto objects.
        """
        # Import here to avoid circular imports
        from apps.ai.api.dtos.dialog_line_dto import DialogLineDto
        
        result = []
        current_index = 0
        
        for dialog_line in dialog_lines:
            # Split content by periods and filter out empty strings
            sentences = [sentence.strip() for sentence in dialog_line.content.split('.') if sentence.strip()]
            
            # If no sentences found (empty content or only periods), keep original
            if not sentences:
                result.append(DialogLineDto(
                    index=current_index,
                    content=dialog_line.content,
                    speaker_id=dialog_line.speaker_id,
                    gender=dialog_line.gender,
                    voice_id=dialog_line.voice_id
                ))
                current_index += 1
            else:
                # Create a new DialogLineDto for each sentence
                for sentence in sentences:
                    result.append(DialogLineDto(
                        index=current_index,
                        content=sentence,
                        speaker_id=dialog_line.speaker_id,
                        gender=dialog_line.gender,
                        voice_id=dialog_line.voice_id
                    ))
                    current_index += 1
        
        return result