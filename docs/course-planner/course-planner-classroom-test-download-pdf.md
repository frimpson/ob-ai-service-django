# Course Planner Classroom Test Download PDF

**Endpoint:** `GET /course-planner/classroom-test/download-pdf`  
**Auth:** `CustomBasicAuth`  
**View:** `course_planner_api_views.download_classroom_test_pdf`

## Purpose

Generates HTML content for a classroom test via AI (Gemini). The AI produces formatted HTML from the test structure; the response is the raw HTML string (not converted to PDF in this service). **Synchronous**.

> **Note:** The NestJS backend implements its own PDF generation via `ClassroomTestPdfService` and does not call this AI service endpoint. This endpoint is available for direct AI service usage or alternate integration paths.

## Flow

1. Request validated via `RequestSerializer` → `RequestDataDto`
2. On validation failure: returns `400` with `{"error": "Invalid request data", "details": <serializer errors>}`
3. Extracts `course_planner_data` from request; returns `400` if missing
4. Extracts `ai_task_inputs.classroomTest`; returns error if missing
5. Calls `CoursePlannerPdfServices.generate_pdf_from_classroom_test()`
6. Returns the AI-generated HTML string

## Request

Request data must include:

| Field | Required | Description |
|-------|----------|-------------|
| `course_planner_data` | Yes | Course planner structure |
| `course_data` | Yes | `usage` (CONVERSATION_COURSE or READING_COURSE) |
| `ai_task_inputs.classroomTest` | Yes | Classroom test structure with activities. Service raises if missing. |

### `classroomTest`

Structure describing the test: activities, questions, options, correct answers, etc. Used to build the prompt for AI content generation.

## Response

- **Success:** `200` with AI-generated HTML string (Content-Type depends on client)
- **Validation error:** `400`
- **Server error:** `500` with `{"error": "Failed to generate PDF: ..."}`

## Generation Logic

1. Builds prompt via `PromptUtilsCoursePlannerConversation.build_prompt_generate_classroom_test_content()` (conversation) or `PromptUtilsCoursePlannerReading.build_prompt_generate_reading_classroom_test_content()` (reading)
2. Calls **Gemini** (`AiProvider.GEMINI`) with system prompt: "You are an expert document designer specializing in educational tests. You only respond in html format."
3. Returns the AI-generated HTML (or processed result)

## Service

- `CoursePlannerPdfServices.generate_pdf_from_classroom_test()`
- AI provider: Gemini
- Supports CONVERSATION_COURSE and READING_COURSE usage types
