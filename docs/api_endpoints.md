# AI Service API Endpoints Documentation

This document describes the API endpoints available in the Immersio AI Service, as defined in `apps/ai/api/urls.py`.

## Internationalization (I18n)

### `POST /i18n/generate`
Generates translation JSON files for internationalization purposes. It uses the `I18nService` to process a request DTO and returns the translated structure to be used across the application.

## Voice Services

### `POST /voice/openai/generate`
Generates audio from text using OpenAI's text-to-speech service. It takes a request with text and voice parameters and returns a direct audio/mpeg stream.

### `POST /voice/generate`
A multi-provider voice generation endpoint that supports Google, AWS Polly, Zalo, Vbee, and ElevenLabs. It validates the request and places the generation task into a provider-specific background queue for asynchronous processing.

### `GET /voice/checkin`
A simple health check endpoint for the voice service. It returns a success status if the voice generation infrastructure is reachable and functional.

### `GET /voice/supported-voices`
Retrieves a list of all supported voices and their providers for a specific language code. It merges and enriches voice metadata from multiple providers to give the user available options.

## Image Services

### `POST /image/generate`
Generates images based on textual descriptions provided in the request. The task is offloaded to a background queue to handle the potentially long-running generation process asynchronously.

## Course Generation

### `POST /course/generate-syllabus`
Generates a comprehensive course syllabus based on parameters like lesson count, language level, and target language. The generation happens in a background thread, and the results are eventually sent back via a webhook.

### `POST /course/generate-dialog`
Generates natural-sounding dialogues tailored for language learning. It processes the request using `DialogServices` and returns the generated dialogue lines through an asynchronous webhook callback.

### `POST /course/generate-dialog-chat`
An alternative dialogue generation endpoint optimized for interactive chat scenarios. Like the standard dialogue endpoint, it operates asynchronously to handle complex language model interactions.

## Lesson Activity Generation (Augmentation)

### `POST /course/generate-vocab-multiple-choice`
Generates multiple-choice questions focused on specific vocabulary words in a lesson. It automatically adjusts the prompt based on whether the course is a "skills" course or a standard language course.

### `POST /course/generate-dialog-multiple-choice`
Creates multiple-choice comprehension questions based on a provided dialogue. This helps test the student's understanding of the context and interaction within the generated conversation.

### `POST /course/generate-listening-multiple-choice`
Generates multiple-choice questions specifically designed for listening activities. These questions focus on auditory comprehension of the lesson's target language.

### `POST /course/generate-listening-comprehension-multiple-choice`
An endpoint for generating more advanced listening comprehension questions. It aims to test deeper understanding of spoken passages rather than just simple word recognition.

### `POST /course/generate-syntax-flashcards`
Generates flashcards designed to practice sentence structure and grammar (syntax). It can adapt the content for specific skills courses or general language learning levels.

### `POST /course/generate-spoken-answer`
Generates activities where the student is required to provide a spoken response. This endpoint creates the framework for the activity, including the prompts the student will react to.

### `POST /course/generate-spoken-expected-answer`
Generates the reference "expected" answers for spoken activities. These are used later by evaluation services to score student recordings against a gold standard.

### `POST /course/generate-speaking_analyzer`
Creates sentence-level analysis activities for speaking practice. It generates the necessary content for the speaking analyzer tool to provide feedback to students.

### `POST /course/generate-true-false`
Generates true/false reading comprehension questions based on lesson texts. It analyzes the input material to create plausible statements that test a student's reading accuracy.

### `POST /course/generate-true-false-dialog`
Similar to the standard true/false generator, but specifically tailored to test comprehension of generated dialogues. It produces statements that students must evaluate as true or false based on the conversation.

### `POST /course/generate-matching`
Generates word-to-definition or word-to-translation matching activities. This provides a classic drill format for reinforcing vocabulary and phrase associations.

## Student Activity Evaluation

### `POST /activity/writing-advisor-evaluated`
Evaluates a student's writing submission for a given topic. It provides scoring, feedback on grammar and style, and suggestions for improvement using `UserActivityServices`.

### `POST /activity/writing-advisor-topic`
Suggests a relevant writing topic for a student based on their current course context. This endpoint helps guide students toward productive writing practice sessions.

### `POST /activity/speaking-evaluated`
Provides a comprehensive evaluation of a student's spoken audio recording. It analyzes pronunciation, fluency, and correctness to provide feedback to the learner.

### `POST /activity/speaking-analyzer`
A specialized endpoint for analyzing spoken input at a linguistic level. It provides detailed feedback on how the student pronounced specific words or phrases.

### `POST /activity/spoken-answer`
Evaluates a student's spoken response to a prompt. It checks if the student's answer was appropriate and correct within the context of the activity.

### `POST /activity/spoken-expected-answer`
Compares a student's spoken recording directly against a pre-defined expected answer. This is often used for drills where there is one clearly correct way to respond.

## Vocabulary and Translation

### `POST /vocab/generate-vocab`
Augments a lesson by automatically generating relevant vocabulary and phrases. It ensures that the lesson content is supported by the necessary linguistic building blocks for the student's level.

### `POST /input-translation/generate`
A general-purpose translation endpoint that takes input text and returns its translation. It is designed to be used as a helper for various translation needs within the application.

## Placement and Evaluation Tests

### `POST /placement-test/generate/reading`
Generates reading-based placement tests to determine a new student's proficiency level. The test is generated asynchronously and sent to a webhook for integration into the user profile.

### `POST /placement-test/generate/listening`
Generates listening-based placement tests for proficiency assessment. Like the reading placement test, it processes the request in the background and reports results via webhook.

### `POST /evaluation/generate`
Generates lesson-specific evaluation tests to assess a student's mastery of recently taught content. It creates a set of questions that cover the key learning objectives of a specific lesson.

## Course Planner

### `POST /course-planner/generate`
Generates a structured course plan, including lesson titles and high-level objectives. This serves as the foundation for building out detailed course content.

### `POST /course-planner/lesson-content/generate`
Fills in the detailed content for a specific lesson within a course plan. It generates the actual educational material, exercises, and drills for that lesson.

### `POST /course-planner/lesson-test/generate`
Generates a test specifically for a lesson within the course planner. This allows for automated creation of assessments that match the generated lesson content.

### `POST /course-planner/generate-dialog`
Generates relevant dialogue scenarios for lessons within the course planner. This ensures that the course plan includes practical conversation practice.

### `POST /course-planner/generate-embedding`
Generates vector embeddings for course content. This is likely used for semantic search, content recommendation, or checking for content similarity.

### `GET /course-planner/download-pdf`
Generates a downloadable PDF version of a full course plan. This allows instructors to have a portable and printable version of the AI-generated curriculum.

### `GET /course-planner/classroom-test/download-pdf`
Converts a generated classroom test into a professionally formatted PDF for distribution to students in a physical classroom setting.

### `POST /course-planner/process-document`
Processes uploaded documents (like PDFs or text files) to extract educational content. The extracted data can then be used by the course planner to build structured lessons.

## Quiz Management

### `POST /quiz/generate-questions`
Generates a set of quiz questions based on specific topics or provided reference materials. It uses AI to ensure variety and relevance in the generated assessments.

## Transcription

### `POST /transcription/audio`
Transcribes uploaded audio files into text. It supports multiple transcription models (like Whisper via Groq) and can handle different languages and response formats.

## Classroom Activities

### `POST /classroom-activities/generate-flashcards`
Generates flashcard sets specifically designed for use in a classroom environment. It can include images and supports various language levels and topics.

### `POST /classroom-activities/generate-lesson-input`
Generates the primary input materials (words and phrases) for a classroom lesson. This helps teachers quickly prepare the core content for their teaching sessions.

### `POST /classroom-activities/generate-multiple-choices`
Creates multiple-choice activities for classroom use. These are typically generated based on a specific topic or theme provided by the teacher.

### `POST /classroom-activities/generate-true-false`
Generates true/false activities for classroom drills. This provides a quick way for teachers to check for basic understanding during a lesson.

### `POST /classroom-activities/generate-listening-image-multiple-choices`
A specialized classroom activity generator that creates listening exercises where students choose the correct image based on audio input.

### `POST /classroom-activities/generate-reading-true-false`
Generates reading comprehension activities for the classroom, consisting of short passages followed by true/false questions.
