from enum import Enum


class WebhookEvent(Enum):
    ASSISTANT_ID = 'assistant.info'
    DIALOG_GENERATED = 'course.dialog_generated'
    DIALOG_IMAGE_GENERATED = 'course.dialog_image_generated'
    FLASH_CARDS_AUGMENTED = 'drill.flash_cards_augmented'
    FLASHCARD_GENERATED = 'drill.flashcard_generated'
    IMAGE_GENERATED = 'ai.image_generated'
    LISTENING_MULTIPLE_CHOICES_AUGMENTED = 'drill.multiple_choices_augmented'
    LISTENING_PLACEMENT_GENERATED = 'placement.listening_generated'
    LESSON_EVALUATION_GENERATED = 'evaluation.lesson_evaluation_generated'
    READING_PLACEMENT_GENERATED = 'placement.reading_generated'
    MULTIPLE_CHOICES_AUGMENTED = 'drill.multiple_choices_augmented'
    MULTIPLE_CHOICES_GENERATED = 'drill.multiple_choices_generated'
    TRUE_FALSE_GENERATED = 'drill.true_false_generated'
    TRUE_FALSE_AUGMENTED = 'drill.true_false_augmented'
    MATCHING_GENERATED = 'drill.matching_generated'
    LESSON_INPUTS_GENERATED = 'drill.lesson_inputs_generated'
    SPOKEN_ANSWER_GENERATED = 'drill.spoken_answer_generated'
    SPOKEN_ANSWER_AUGMENTED = 'drill.spoken_answer_augmented'
    SPOKEN_EXPECTED_ANSWER_AUGMENTED = 'drill.spoken_expected_answer_augmented'
    SPOKEN_EXPECTED_ANSWER_GENERATED = 'drill.spoken_expected_answer_generated'
    SPEAKING_ANALYZER_GENERATED = 'drill.speaking_analyzer_generated'
    SYLLABUS_GENERATED = 'course.syllabus_generated'
    UNDEFINED = 'undefined'
    VOICE_GENERATED = 'ai.voice_generated'
    VOCABULARY_GENERATED = 'course.vocabulary_generated'
    VOCABULARY_AUGMENTED = 'course.vocabulary_augmented'
    COURSE_PLANNER_GENERATED = 'course.course_planner_generated'
    COURSE_PLANNER_LESSON_CONTENT_GENERATED = 'course.course_planner_lesson_content_generated'
    COURSE_PLANNER_CLASSROOM_TEST_GENERATED = 'course.course_planner_classroom_test_generated'
    COURSE_PLANNER_CLASSROOM_TEST_DOWNLOAD_PDF = 'course.course_planner_classroom_test_download_pdf'

    COURSE_PLANNER_LESSON_TEST_GENERATED = 'course.course_planner_lesson_test_generated'

    WRITING_ADVISOR_EVALUATED = 'writing.advisor_evaluated'
    SPOKEN_EXPECTED_ANSWER_EVALUATED = 'speaking.expected_answer_evaluated'
    SPOKEN_ANSWER_EVALUATED = 'speaking.answer_evaluated'

    SPEAKING_EVALUATED = 'speaking.advisor_evaluated'
    PRACTICE_WHAT_YOU_KNOW_GENERATED = 'drill.ieltsSpeaking_generated'
    PRACTICE_WHAT_YOU_KNOW_AUGMENTED = 'drill.ieltsSpeaking_augmented'

    QUIZ_QUESTIONS_GENERATED = 'quiz.questions_generated'
    FLASHCARD_CLASSROOM_GENERATED = 'classroom_activity.flashcard_generated'
    LESSON_INPUT_CLASSROOM_GENERATED = 'classroom_activity.lesson_input_generated'
    MULTIPLE_CHOICE_CLASSROOM_GENERATED = 'classroom_activity.multiple_choices_generated'
    TRUE_FALSE_CLASSROOM_GENERATED = 'classroom_activity.true_false_generated'
    IMAGE_MC_CLASSROOM_GENERATED = 'classroom_activity.listening_image_mc_generated'
    READING_TRUE_FALSE_CLASSROOM_GENERATED = 'classroom_activity.reading_true_false_generated'


class VoiceProvider(Enum):
    GOOGLE = "GOOGLE"
    POLLY = "POLLY"
    ZALO = "ZALO"
    VBEE = "VBEE"
    ELEVENLABS = "ELEVENLABS"
    BOTH = "BOTH"


class ImageProvider(Enum):
    STABLE_DIFFUSION = "STABLE_DIFFUSION"
    DEEPAI = "DEEPAI"
    DALLE = "DALLE"


class AiProvider(Enum):
    OPENAI = 'OPENAI'
    ANTHROPIC = 'ANTHROPIC'
    GEMINI = 'GEMINI'
    GROQ = 'GROQ'
    
class PlacementTestType(Enum):
    LISTENING = "listening"
    READING = "reading"


class AIJobEvent(Enum):
    CREATE = "CREATE"
    SEND_TO_AI = "SEND_TO_AI"
    SEND_TO_BE = "SEND_TO_BE"
    START_DRILL_GENERATION = "START_DRILL_GENERATION"
    FINISH_DRILL_GENERATION = "FINISH_DRILL_GENERATION"
    FINISH_VOCAB_GENERATION = "FINISH_VOCAB_GENERATION"

    RECEIVE_FROM_BE = "RECEIVE_FROM_BE"
    RECEIVE_FROM_AI = "RECEIVE_FROM_AI"
    AI_SEND_TO_CLOUD_SERVICE = "AI_SEND_TO_CLOUD_SERVICE"
    AI_RECEIVE_FROM_CLOUD_SERVICE = "AI_RECEIVE_FROM_CLOUD_SERVICE"
    BE_RECEIVE_FROM_AI = "BE_RECEIVE_FROM_AI"
    BE_PERSIST_TO_POSTGRES = "BE_PERSIST_TO_POSTGRES"
    BE_FAILED = "BE_FAILED"
    AI_FAILED = "AI_FAILED"


class AIJobEventStatus(Enum):
    COMPLETE = "COMPLETE"
    UNKNOWN = "UNKNOWN"
    FAILED = "FAILED"


class AiMediaTarget(Enum):
    DIALOG_AUDIO = "DIALOG_AUDIO"
    DIALOG_IMAGE = "DIALOG_IMAGE"
    VOCABULARY_AUDIO = "VOCABULARY_AUDIO"
    VOCABULARY_IMAGE = "VOCABULARY_IMAGE"
    ACTIVITY_AUDIO = "ACTIVITY_AUDIO"
    ACTIVITY_IMAGE = "ACTIVITY_IMAGE"
    STUDIO_MAGIC_IMAGE = "STUDIO_MAGIC_IMAGE"
    STUDIO_MAGIC_AUDIO = "STUDIO_MAGIC_AUDIO"
    QUIZ_LISTENING_AUDIO = "QUIZ_LISTENING_AUDIO"


class Usage(Enum):
    COURSE = "COURSE"
    LISTENING_PLACEMENT = "LISTENING_PLACEMENT"
    SPEAKING_PLACEMENT = "SPEAKING_PLACEMENT"
    READING_PLACEMENT = "READING_PLACEMENT"
    LESSON_EVALUATION = "LESSON_EVALUATION"
    LISTENING_LEARNING_EVALUATION = "LISTENING_LEARNING_EVALUATION"
    SPEAKING_LEARNING_EVALUATION = "SPEAKING_LEARNING_EVALUATION"
    READING_LEARNING_EVALUATION = "READING_LEARNING_EVALUATION"
    TEST_PREPARATION = "TEST_PREPARATION"
    SKILLS_COURSE = "SKILLS_COURSE"
    READING_COURSE = "READING_COURSE"
    LESSON_EVALUATION_READING = "LESSON_EVALUATION_READING"
    SHORTS_COURSE = "SHORTS_COURSE"
    PRONUNCIATION = "PRONUNCIATION"


class DrillType(Enum):
    FLASH_CARD = "flashCards"
    DRAG_AND_DROP = "dragAndDrops"
    DRAG_THE_WORDS = "dragTheWords"
    MULTIPLE_CHOICES = "multipleChoices"
    PRACTICE_WHAT_YOU_KNOW = "ieltsSpeaking"
    
    LISTENING_MULTIPLE_CHOICES = "listeningMultipleChoices"
    
    LISTENING_MULTIPLE_CHOICES_TEST = "listeningMultipleChoicesTest"
    READING_MULTIPLE_CHOICES_TEST = "readingMultipleChoicesTest"
    LISTENING_IMAGE_MULTIPLE_CHOICES = "listeningImageMultipleChoices"
    IMAGE_LISTENING_MULTIPLE_CHOICES = "imageListeningMultipleChoices"
    SORT_THE_PARAGRAPH = "sortTheParagraphs"
    LISTEN_AND_FILL_BLANKS = "fillInTheBlanks"
    TRUE_FALSE = "trueOrFalses"
    SPOKEN_ANSWER = "spokenAnswer"
    SPEAKING_ANALYZER = "speakingAnalyzer"
    MATCHING = "matching"
    LESSON_INPUTS = "lessonInput"
    LESSON_INPUTS_GENERATED = "lessonInputGenerated"


class PromptType(Enum):
    FLASH_CARD_VOCAB = "flashCardsVocab"
    FLASH_CARD_SYNTAX = "flashCardSyntax"
    FLASH_CARD_SYNTAX_INVERSE = "flashCardSyntaxInverse"
    FLASH_CARD_KANJI = "flashCardKanji"

    MULTIPLE_CHOICES_READING = "multipleChoicesReading"
    MULTIPLE_CHOICES_READING_TEST = "multipleChoicesReadingTest"
    MULTIPLE_CHOICES_READING_DIALOG = "multipleChoicesReadingDialog"
    MULTIPLE_CHOICES_LISTENING = "multipleChoicesListening"
    MULTIPLE_CHOICES_LISTENING_GRAMMAR = "multipleChoicesListeningGrammar"
    MULTIPLE_CHOICES_LISTENING_COMPREHENSION = "multipleChoicesListeningComprehension"
    MULTIPLE_CHOICES_LISTENING_VOCABULARY = "multipleChoicesListeningVocabulary"
    MULTIPLE_CHOICES_LISTENING_PRONUNCIATION = "multipleChoicesListeningPronunciation"
    MULTIPLE_CHOICES_DIALOG_LISTENING = "multipleChoicesDialogListening"
    MULTIPLE_CHOICES_DIALOG_GRAMMAR = "multipleChoicesDialogGrammar"

    TRUE_FALSE_READING = "trueOrFalseReading"
    TRUE_FALSE_DIALOG = "trueOrFalseDialog"
    SPOKEN_ANSWER = "spokenAnswer"
    MATCHING = "matching"
    SPOKEN_EXPECTED_ANSWER = "spokenExpectedAnswer"
    SPOKEN_EXPECTED_ANSWER_WORD = "spokenExpectedAnswerWord"
    SPOKEN_EXPECTED_ANSWER_PRONOUNCIATION = "spokenExpectedAnswerPronunciation"

    READING_SPOKEN_EXPECTED_ANSWER = "ReadingSpokenExpectedAnswer"
    SPEAKING_ANALYZER_SENTENCE = "speakingAnalyzerSentence"
    SPEAKING_ANALYZER_DIALOG = "speakingAnalyzerDialog"
    PRACTICE_WHAT_YOU_KNOW = "ieltsSpeaking"
    SKILLS_PRACTICE_WHAT_YOU_KNOW = "ieltsSpeakingSkills"

    SKILLS_FLASH_CARD_VOCAB = "skillsFlashCardsVocab"
    SKILLS_FLASH_CARD_FACTS = "skillsFlashCardFacts"
    SKILLS_MULTIPLE_CHOICES_READING = "skillsMultipleChoicesReading"
    SKILLS_MULTIPLE_CHOICES_READING_DIALOG = "skillsMultipleChoicesReadingDialog"
    SKILLS_MULTIPLE_CHOICES_LISTENING = "skillsMultipleChoicesListening"
    SKILLS_MULTIPLE_CHOICES_DIALOG_LISTENING = "skillsMultipleChoicesDialogListening"
    SKILLS_MULTIPLE_CHOICES_DIALOG_GRAMMAR = "skillsMultipleChoicesDialogGrammar"

    SKILLS_TRUE_FALSE_READING = "skillsTrueOrFalseReading"
    SKILLS_TRUE_FALSE_DIALOG = "skillsTrueOrFalseDialog"
    SKILLS_SPOKEN_ANSWER = "skillsSpokenAnswer"
    SKILLS_SPOKEN_EXPECTED_ANSWER = "skillsSpokenExpectedAnswer"
    SKILLS_SPOKEN_WARMUP_ANSWER = "skillsSpokenWarmupAnswer"
    SKILLS_SPEAKING_ANALYZER_SENTENCE = "skillsSpeakingAnalyzerSentence"


class LessonStyle(Enum):
    SPEAKING_FOCUSED = 'speakingFocused'
    LISTENING_FOCUSED = 'listeningFocused'
    READING_FOCUSED = 'readingFocused'
    VOCABULARY_FOCUSED = 'vocabularyFocused'
    GRAMMAR_FOCUSED = 'grammarFocused'
    ALL_SKILLS_PRACTICED = 'allSkillsPracticed'


class ClassroomTestType(Enum):
    VOCABULARY_MULTIPLE_CHOICES = "vocabularyMultipleChoices"
    READING_COMPREHENSION = "readingComprehension"
    SENTENCE_LISTENING_COMPREHENSION = "sentenceListeningComprehension"
    PASSAGE_LISTENING_COMPREHENSION = "passageListeningComprehension"
    GRAMMAR_MULTIPLE_CHOICE = "grammarMultipleChoice"
    VOCABULARY_TRUE_OR_FALSE = "vocabularyTrueOrFalse"
    FILL_IN_THE_BLANKS_READING_COMPREHENSION = "fillInTheBlanksReadingComprehension"
    MATCHING_TERMINOLOGY = "matchingTerminology"
    WRITTEN_SHORT_ANSWER = "writtenShortAnswer"
