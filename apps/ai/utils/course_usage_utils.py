from apps.ai.constants.enums import Usage

def is_language_course(usage: str):
    return usage == Usage.COURSE.value or usage == Usage.READING_COURSE.value or usage == Usage.SHORTS_COURSE.value or usage == Usage.PRONUNCIATION.value

def is_language_course_or_eval(usage: str):
    return usage == Usage.COURSE.value or usage == Usage.READING_COURSE.value or usage == Usage.LESSON_EVALUATION_READING.value or usage == Usage.LESSON_EVALUATION.value or usage == Usage.SHORTS_COURSE.value

def is_skills_course(usage: str):
    return usage == Usage.SKILLS_COURSE.value


def is_reading_course(usage: str):
    return usage == Usage.READING_COURSE.value

def is_conversation_course(usage: str):
    return usage == Usage.COURSE.value or usage == Usage.SHORTS_COURSE.value

def is_pronunciation_course(usage: str):
    return usage == Usage.PRONUNCIATION.value

def is_lesson_evaluation(usage: str):
    return usage == Usage.LESSON_EVALUATION.value or usage == Usage.LESSON_EVALUATION_READING.value

def is_conversation_course_or_eval(usage: str):
    return usage == Usage.COURSE.value or usage == Usage.LESSON_EVALUATION.value or usage == Usage.SHORTS_COURSE.value

def is_language_course_or_eval_or_placement(usage: str):
    return usage in (
        Usage.COURSE.value,
        Usage.READING_PLACEMENT.value,
        Usage.LISTENING_PLACEMENT.value,
        Usage.LESSON_EVALUATION.value,
        Usage.LESSON_EVALUATION_READING.value,
        Usage.SHORTS_COURSE.value,
    )

def is_skills_or_speaking_eval(usage: str):
    return usage == Usage.SKILLS_COURSE.value or usage == Usage.SPEAKING_LEARNING_EVALUATION.value