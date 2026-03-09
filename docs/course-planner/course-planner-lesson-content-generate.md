# Course Planner Lesson Content Generate

**Endpoint:** `POST /course-planner/lesson-content/generate`  
**Auth:** `CustomBasicAuth`  
**View:** `course_planner_api_views.generate_course_planner_lesson_content`

## Purpose

Generates detailed lesson content (activities, dialogs, vocabulary, grammar) for a single lesson. Runs asynchronously and delivers results via webhook.

## Flow

1. Request validated via `RequestSerializer` → `RequestDataDto`
2. On validation failure: sends failed response to webhook, returns `200` with empty body
3. Spawns two background threads:
   - **Thread 1:** Sends running status to webhook
   - **Thread 2:** Generates lesson content and sends result to webhook
4. Returns `200` with empty body immediately (async)

## Request

| Field | Required | Description |
|-------|----------|-------------|
| `assistant_data` | Yes | Contains `currentUuid` for webhook correlation |
| `course_data` | Yes | `instructionalLanguageName`, `courseLanguageName`, `level`, `usage` |
| `ai_task_inputs` | Yes | `lesson`, `lessonId`, `coursePlannerId`, `coursePlannerLessonId`, `keyVocabulary` |

### `lesson`

Object with `title`, `id`, and base `jsonData` (objectives, setting). Used as context for generation.

## Response

- HTTP 200 with empty body `{}`
- Results delivered via webhook to `{URL_BE_NESTJS}/course-planner/ai/webhook`
- Webhook event: `COURSE_PLANNER_LESSON_CONTENT_GENERATED`

## Generation Logic

1. **Dialog examples:** `CoursePlannerDialogServices.generate_course_planner_dialogs()` – generates sample dialogs/readings for the lesson (prompt varies by `usage`)
2. **Lesson content:** Single AI call using dialog examples to produce full lesson content
3. Output includes: `originalDialogs`, `keyVocabulary`, `essentialPhrases`, `grammarFocus`, etc.
4. Retries: up to 4 attempts on failure or invalid output
5. Validation via `CoursePlannerValidator.is_valid_course_planner_lesson_content()`

## Service

- `CoursePlannerServices.generate_course_planner_lesson_content()`
- Uses `CoursePlannerDialogServices` for dialog/reading examples
- Prompts vary by `usage` (Conversation, Pronunciation, Reading, Skills)
