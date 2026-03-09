from django.urls import path

from apps.ai.api.views import i18n_api_views

from .views import (
    activity_api_views,
    classroom_activities_api_views,
    course_api_views,
    course_planner_api_views,
    image_api_views,
    openai_voice_api_views,
    quiz_api_views,
    test_api_views,
    vocab_api_views,
    voice_api_views,
    quiz_api_views,
    transcription_api_views,
)

urlpatterns = [
    path('i18n/generate', i18n_api_views.translate_i18n_json),
    path('voice/openai/generate', openai_voice_api_views.generate_voice),
    path('voice/generate', voice_api_views.generate_voice),
    path('voice/checkin', voice_api_views.checkin),
    path('voice/supported-voices', voice_api_views.get_supported_voices),
    path('image/generate', image_api_views.generate_image),
    path('course/generate-syllabus', course_api_views.generate_syllabus),
    path('course/generate-dialog', course_api_views.generate_dialog),
    path('course/generate-dialog-chat', course_api_views.generate_dialog_chat),
    path('course/generate-vocab-multiple-choice', activity_api_views.generate_vocab_multiple_choice),
    path('course/generate-dialog-multiple-choice', activity_api_views.generate_dialog_multiple_choice),

    path('course/generate-listening-multiple-choice', activity_api_views.generate_listening_multiple_choice),
    path('course/generate-listening-comprehension-multiple-choice', activity_api_views.generate_listening_comprehension_multiple_choice),
    
    path('course/generate-syntax-flashcards', activity_api_views.generate_syntax_flashcards),
    path('course/generate-spoken-answer', activity_api_views.generate_spoken_answer),
    path('course/generate-spoken-expected-answer', activity_api_views.generate_spoken_expected_answer),
    path('course/generate-speaking_analyzer', activity_api_views.generate_speaking_analyzer),
    path('course/generate-true-false', activity_api_views.generate_true_false),
    path('course/generate-true-false-dialog', activity_api_views.generate_true_false_dialog),
    path('course/generate-matching', activity_api_views.generate_matching),
    

    path('vocab/generate-vocab', vocab_api_views.generate_vocab_and_phrases),
    path('placement-test/generate/reading', test_api_views.generate_reading_placement),
    path('placement-test/generate/listening', test_api_views.generate_listening_placement),
    path('evaluation/generate', test_api_views.generate_evaluation),

    path('course-planner/generate', course_planner_api_views.generate_course_planner),
    path('course-planner/lesson-content/generate', course_planner_api_views.generate_course_planner_lesson_content),
    path('course-planner/lesson-test/generate', course_planner_api_views.generate_course_planner_classroom_test),

    path('course-planner/generate-dialog', course_planner_api_views.generate_course_planner_dialogs),
    path('course-planner/generate-embedding', course_planner_api_views.generate_embedding),
    path('course-planner/download-pdf', course_planner_api_views.download_course_planner_pdf),
    path('course-planner/classroom-test/download-pdf', course_planner_api_views.download_classroom_test_pdf),
    
    path('input-translation/generate', vocab_api_views.generate_input_translation),

    
    
    path('course-planner/process-document', course_planner_api_views.process_document),
    
    path('activity/writing-advisor-evaluated', activity_api_views.writing_advisor_evaluated),
    path('activity/writing-advisor-topic', activity_api_views.writing_advisor_topic),
   
    path('activity/speaking-evaluated', activity_api_views.speaking_evaluated),
    path('activity/speaking-analyzer', activity_api_views.speaking_analyzer),
    path('activity/spoken-answer', activity_api_views.spoken_answer),
    path('activity/spoken-expected-answer', activity_api_views.spoken_expected_answer),

    path('quiz/generate-questions', quiz_api_views.generate_quiz_questions),

    path('transcription/audio', transcription_api_views.transcribe_audio),
   
    path('classroom-activities/generate-flashcards', classroom_activities_api_views.generate_classroom_flashcards),
    path('classroom-activities/generate-lesson-input', classroom_activities_api_views.generate_classroom_lesson_input),
    path('classroom-activities/generate-multiple-choices', classroom_activities_api_views.generate_classroom_multiple_choice),
    path('classroom-activities/generate-true-false', classroom_activities_api_views.generate_classroom_true_false),
    path('classroom-activities/generate-listening-image-multiple-choices', classroom_activities_api_views.generate_classroom_listening_image_mc),
    path('classroom-activities/generate-reading-true-false', classroom_activities_api_views.generate_classroom_reading_true_false),
]
