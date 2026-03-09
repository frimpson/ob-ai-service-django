from typing import List
from apps.ai.api.dtos.dialog_line_dto import DialogLineDto
from apps.ai.api.dtos.vocabulary_data_item_dto import VocabularyDataItemDto

def create_vocabulary_dtos(vocabularies: List[dict]) -> List[VocabularyDataItemDto]:
    """Helper function to create vocabulary DTOs"""
    return [
        VocabularyDataItemDto(
            vocab.get('index', 0),
            vocab.get('jsonData', {}),
        ) for vocab in vocabularies
    ]
    
def _create_dialog_line_dtos(dialog_lines: List[dict]) -> List[DialogLineDto]:
    """Helper function to create dialog line DTOs"""
    return [
        DialogLineDto(
            l['index'],
            l['content'],
            'na',
            'na'
        ) for l in dialog_lines
    ]
    
