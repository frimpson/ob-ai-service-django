# Course Planner Lesson Test (Classroom Test) Generate

**Endpoint:** `POST /course-planner/lesson-test/generate`  
**Auth:** `CustomBasicAuth`  
**View:** `course_planner_api_views.generate_course_planner_classroom_test`

## Purpose

Generates classroom test activities for a lesson. Each activity type is processed in a separate thread and sent to the webhook as it completes.

## Flow

1. Request validated via `RequestSerializer` → `RequestDataDto`
2. On validation failure: sends failed response to webhook, returns `200` with empty body
3. Sends running status to webhook
4. If lesson has `jsonData.originalDialogs`, uses them; otherwise generates dialogs via `CoursePlannerDialogServices`
5. Spawns one thread per activity in `classroomTestActivities`
6. Each thread generates, validates, and sends its result to webhook independently
7. Returns `200` with empty body immediately (async)

## Request

| Field | Required | Description |
|-------|----------|-------------|
| `assistant_data` | Yes | Contains `currentUuid` for webhook correlation |
| `course_data` | Yes | `usage` (CONVERSATION_COURSE or SKILLS_COURSE) |
| `ai_task_inputs` | Yes | `lesson`, `classroomTestActivities`, `type` (webhook event) |

### `classroomTestActivities`

Array of activity configs. Each has `classroomTestActivityType` and type-specific params.

### Supported Activity Types

**Conversation courses:**
- `VOCABULARY_MULTIPLE_CHOICES`
- `READING_COMPREHENSION`
- `SENTENCE_LISTENING_COMPREHENSION`
- `GRAMMAR_MULTIPLE_CHOICE`
- `WRITTEN_SHORT_ANSWER`
- `MATCHING_TERMINOLOGY`

**Skills courses:**
- `VOCABULARY_MULTIPLE_CHOICES`
- `FILL_IN_THE_BLANKS_READING_COMPREHENSION`
- `WRITTEN_SHORT_ANSWER`
- `MATCHING_TERMINOLOGY`

## Response

- HTTP 200 with empty body `{}`
- Each activity result sent via webhook to `{URL_BE_NESTJS}/course-planner/ai/classroom-test/webhook`
- Webhook event: from `request_dto.type` (e.g. `COURSE_PLANNER_CLASSROOM_TEST_GENERATED`)

## Generation Logic

- One thread per activity; each runs `_process_single_activity_thread`
- Generation via `PromptUtilsCoursePlannerTests` (prompt depends on activity type)
- Validation via `ClassroomTestActivityValidator`
- Up to 3 retries per activity on validation failure or exception

## Service

- `CoursePlannerClassroomTestServices.generate_lesson_test()`
- Webhook URL: `{URL_BE_NESTJS}/course-planner/ai/classroom-test/webhook`
