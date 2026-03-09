# Course Planner Generate

**Endpoint:** `POST /course-planner/generate`  
**Auth:** `CustomBasicAuth`  
**View:** `course_planner_api_views.generate_course_planner`

## Purpose

Generates a complete course plan (syllabus structure with sections and lessons) from user input. Runs asynchronously and delivers results via webhook.

## Flow

1. Request validated via `RequestSerializer` → `RequestDataDto`
2. On validation failure: sends failed response to webhook, returns `200` with empty body
3. Spawns two background threads:
   - **Thread 1:** Sends running status to webhook
   - **Thread 2:** Generates course planner and sends result to webhook
4. Returns `200` with empty body immediately (async)

## Request

| Field | Required | Description |
|-------|----------|-------------|
| `assistant_data` | Yes | Contains `currentUuid` for webhook correlation |
| `course_data` | Yes | `instructionalLanguageName`, `courseLanguageName`, `level`, `usage` |
| `ai_task_inputs` | Yes | `lessonCount`, `prompt`, optional `structuredSummary` (JSON string) |

### `usage` (course type)

- `CONVERSATION_COURSE` – conversation/language
- `PRONUNCIATION_COURSE` – pronunciation
- `READING_COURSE` – reading
- `SKILLS_COURSE` – skills-based

### `structuredSummary`

If present, must be JSON with `sections` array. Each section has `title`, `content_summary` or `content`. The AI keeps section count and lesson titles from this structure.

## Response

- HTTP 200 with empty body `{}`
- Results delivered via webhook to `{URL_BE_NESTJS}/course-planner/ai/webhook`
- Webhook event: `COURSE_PLANNER_GENERATED`

## Generation Logic

1. **Base plan:** Single AI call to produce sections and lessons (titles, objectives, setting)
2. **Detailed plan:** Parallel per-lesson AI calls (up to `COURSE_PLANNER_PARALLEL_DETAILS_MAX_WORKERS`, default 3) to enrich `jsonData` (vocabulary, grammar, dialogs, etc.)
3. Uses `vocabularyLists` from `ai_task_inputs` to align vocabulary with lessons when available
4. Retries: base plan up to 3 attempts; per-lesson details up to 2 retries on validation failure
5. Falls back to base plan if detailed generation fails

## Service

- `CoursePlannerServices.generate_course_planner_all()`
- Prompts vary by `usage` (Conversation, Pronunciation, Reading, Skills)
- Validation via `CoursePlannerValidator`
