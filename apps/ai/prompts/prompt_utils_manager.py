from apps.ai.constants.enums import PromptType, Usage
from apps.ai.constants.enums import DrillType
from apps.ai.api.dtos.request_data_dto import RequestDataDto
from apps.ai.prompts.prompt_utils_drills import PromptUtilsDrills
from apps.ai.prompts.prompt_utils_skills_drills import PromptUtilsSkillsDrills
from apps.ai.prompts.prompt_utils_tests import PromptUtilsTests
from apps.ai.utils.debug_utils import DebugUtils
from apps.ai.utils.exception_utils import ExceptionUtils


def get_prompt_type( request_dto: RequestDataDto, target_language, instructional_language, level):
    """
    Select the appropriate prompt builder based on drill type and prompt type.
    
    Args:
        request_dto: Data transfer object containing the request information
        target_language: Language being taught/learned
        instructional_language: Language used for instructions
        level: Proficiency level of the learner
        
    Returns:
        The constructed prompt
    """
    
    drill_type = request_dto.ai_task_inputs['drill_type']
    prompt_type = request_dto.ai_task_inputs['prompt_type']
    
    prompt_builders = {
        (DrillType.MULTIPLE_CHOICES.value, PromptType.MULTIPLE_CHOICES_READING.value): 
            PromptUtilsDrills.build_prompt_for_multiple_choices,
            
        (DrillType.READING_MULTIPLE_CHOICES_TEST.value, PromptType.MULTIPLE_CHOICES_READING.value): 
            PromptUtilsDrills.build_prompt_for_multiple_choices,
            
        (DrillType.MULTIPLE_CHOICES.value, PromptType.MULTIPLE_CHOICES_READING_DIALOG.value): 
            PromptUtilsDrills.build_prompt_for_multiple_choices_dialog,
            
        (DrillType.MULTIPLE_CHOICES.value, PromptType.MULTIPLE_CHOICES_LISTENING_VOCABULARY):
            PromptUtilsDrills.build_prompt_for_listening_multiple_choice_vocabulary,
            
        (DrillType.MULTIPLE_CHOICES.value, PromptType.MULTIPLE_CHOICES_DIALOG_GRAMMAR.value): 
            PromptUtilsDrills.build_prompt_for_grammar_multiple_choices,
            
        (DrillType.READING_MULTIPLE_CHOICES_TEST.value, PromptType.MULTIPLE_CHOICES_READING_TEST.value): 
            PromptUtilsDrills.build_prompt_for_multiple_choices_reading_test,
            
        (DrillType.READING_MULTIPLE_CHOICES_TEST.value, PromptType.MULTIPLE_CHOICES_DIALOG_GRAMMAR.value): 
            PromptUtilsTests.build_prompt_for_grammar_multiple_choices,
            
        (DrillType.TRUE_FALSE.value, PromptType.TRUE_FALSE_READING.value): 
            PromptUtilsDrills.build_prompt_for_true_false,
            
        (DrillType.TRUE_FALSE.value, PromptType.TRUE_FALSE_DIALOG.value): 
            PromptUtilsDrills.build_prompt_for_true_false_dialog,
            
        (DrillType.FLASH_CARD.value, PromptType.FLASH_CARD_SYNTAX.value): 
            PromptUtilsDrills.build_prompt_for_flashcard_syntax,
        
        (DrillType.FLASH_CARD.value, PromptType.FLASH_CARD_KANJI.value): 
            PromptUtilsDrills.build_prompt_for_flashcard_kanji,
            
        (DrillType.FLASH_CARD.value, PromptType.FLASH_CARD_SYNTAX_INVERSE.value): 
            PromptUtilsDrills.build_prompt_for_flashcard_syntax_inverse,
            
        (DrillType.LISTENING_MULTIPLE_CHOICES.value, PromptType.MULTIPLE_CHOICES_LISTENING.value): 
            PromptUtilsDrills.build_prompt_for_listening_multiple_choice, 
            
        (DrillType.LISTENING_MULTIPLE_CHOICES.value, PromptType.MULTIPLE_CHOICES_LISTENING_GRAMMAR.value): 
            PromptUtilsDrills.build_prompt_for_listening_multiple_choice_grammar, 
            
        (DrillType.LISTENING_MULTIPLE_CHOICES.value, PromptType.MULTIPLE_CHOICES_LISTENING_VOCABULARY.value): 
            PromptUtilsDrills.build_prompt_for_listening_multiple_choice_vocabulary, 
            
        (DrillType.LISTENING_MULTIPLE_CHOICES.value, PromptType.MULTIPLE_CHOICES_LISTENING_PRONUNCIATION.value): 
            PromptUtilsDrills.build_prompt_for_listening_multiple_choice_pronunciation, 
        
        (DrillType.LISTENING_MULTIPLE_CHOICES.value, PromptType.MULTIPLE_CHOICES_LISTENING_COMPREHENSION.value): 
            PromptUtilsTests.build_prompt_for_dialog_listening_test_multiple_choice,
            
        (DrillType.LISTENING_MULTIPLE_CHOICES.value, PromptType.MULTIPLE_CHOICES_DIALOG_LISTENING.value): 
            PromptUtilsDrills.build_prompt_for_listening_multiple_choice_comprehension,
    
        (DrillType.LISTENING_MULTIPLE_CHOICES_TEST.value, PromptType.MULTIPLE_CHOICES_LISTENING.value): 
            PromptUtilsDrills.build_prompt_for_listening_multiple_choice,
            
        (DrillType.LISTENING_MULTIPLE_CHOICES_TEST.value, PromptType.MULTIPLE_CHOICES_DIALOG_LISTENING.value): 
            PromptUtilsTests.build_prompt_for_dialog_listening_test_multiple_choice,
            
        (DrillType.SPOKEN_ANSWER.value, PromptType.SPOKEN_ANSWER.value): 
            PromptUtilsDrills.build_prompt_for_spoken_answer,
            
        (DrillType.SPOKEN_ANSWER.value, PromptType.SPOKEN_EXPECTED_ANSWER.value): 
            PromptUtilsDrills.build_prompt_for_spoken_expected_answer,
        
        (DrillType.SPOKEN_ANSWER.value, PromptType.SPOKEN_EXPECTED_ANSWER_WORD.value): 
            PromptUtilsDrills.build_prompt_for_spoken_expected_answer_word,
            
        (DrillType.SPOKEN_ANSWER.value, PromptType.SPOKEN_EXPECTED_ANSWER_PRONOUNCIATION.value): 
            PromptUtilsDrills.build_prompt_for_spoken_expected_answer_pronounciation,
                
        (DrillType.SPOKEN_ANSWER.value, PromptType.READING_SPOKEN_EXPECTED_ANSWER.value): 
            PromptUtilsDrills.build_prompt_for_reading_spoken_expected_answer,
            
        (DrillType.SPEAKING_ANALYZER.value, PromptType.SPEAKING_ANALYZER_SENTENCE.value): 
            PromptUtilsDrills.build_prompt_for_speaking_analyzer,
            
        (DrillType.SPEAKING_ANALYZER.value, PromptType.SPEAKING_ANALYZER_DIALOG.value): 
            PromptUtilsDrills.build_prompt_for_speaking_analyzer_dialog,
            
        (DrillType.PRACTICE_WHAT_YOU_KNOW.value, PromptType.PRACTICE_WHAT_YOU_KNOW.value): 
            PromptUtilsDrills.build_prompt_for_practice_what_you_know,

        (DrillType.MATCHING.value, PromptType.MATCHING.value): 
            PromptUtilsDrills.build_prompt_for_matching,
            
        ################# SKILLS PROMPTS #################
            
        (DrillType.MULTIPLE_CHOICES.value, PromptType.SKILLS_MULTIPLE_CHOICES_READING.value): 
            PromptUtilsSkillsDrills.build_prompt_for_multiple_choices,
        
        (DrillType.MULTIPLE_CHOICES.value, PromptType.SKILLS_MULTIPLE_CHOICES_READING_DIALOG.value): 
            PromptUtilsSkillsDrills.build_prompt_for_multiple_choices_dialog,
        
        (DrillType.PRACTICE_WHAT_YOU_KNOW.value, PromptType.SKILLS_PRACTICE_WHAT_YOU_KNOW.value): 
            PromptUtilsSkillsDrills.build_prompt_for_practice_what_you_know,
            
        (DrillType.TRUE_FALSE.value, PromptType.SKILLS_TRUE_FALSE_READING.value): 
            PromptUtilsSkillsDrills.build_prompt_for_true_false,
            
        (DrillType.TRUE_FALSE.value, PromptType.SKILLS_TRUE_FALSE_DIALOG.value): 
            PromptUtilsSkillsDrills.build_prompt_for_true_false_dialog,
            
        (DrillType.FLASH_CARD.value, PromptType.SKILLS_FLASH_CARD_FACTS.value): 
            PromptUtilsSkillsDrills.build_prompt_for_spoken_expected_answer,
            
        (DrillType.SPOKEN_ANSWER.value, PromptType.SKILLS_SPOKEN_EXPECTED_ANSWER.value): 
            PromptUtilsSkillsDrills.build_prompt_for_spoken_expected_answer,
            
        (DrillType.SPOKEN_ANSWER.value, PromptType.SKILLS_SPOKEN_WARMUP_ANSWER.value): 
            PromptUtilsSkillsDrills.build_prompt_for_spoken_answer_warmup,
    }
    
    # Look up the appropriate prompt builder function
    key = (drill_type, prompt_type)
    prompt_builder = prompt_builders.get(key)
    DebugUtils.logger.debug(f"Building prompt for {key}")
    
    # Return the constructed prompt if a builder was found, otherwise None
    if prompt_builder:
        prompt = prompt_builder(request_dto, target_language, instructional_language, level)
        DebugUtils.log_on_demand('prompt_for_types', prompt, toggle=False)
        DebugUtils.log_on_demand('prompt_for_types', key, toggle=False)

        return prompt
    
    raise ValueError(f"No prompt builder found for drill_type='{drill_type}' and prompt_type='{prompt_type}'. Supported combinations: {list(prompt_builders.keys())}")



            
            
            
            
            
         