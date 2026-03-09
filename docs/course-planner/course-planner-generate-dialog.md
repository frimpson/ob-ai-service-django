# Course Planner Generate Dialog

**Endpoint:** `POST /course-planner/generate-dialog`  
**Auth:** `CustomBasicAuth`  
**View:** `course_planner_api_views.generate_course_planner_dialogs`

## Purpose

Generates or updates dialog content via a conversational AI flow. Supports iterative edits: the client sends the conversation history and receives the next AI response. **Synchronous** – returns the result in the HTTP response.

## Flow

1. Request validated via `RequestSerializer` → `RequestDataDto`
2. On validation failure: returns `400` with `{"error": "<serializer errors>"}`
3. Calls `CoursePlannerServices.generate_course_planner_dialogs_result()`
4. Returns `200` with `{"data": <result>}` or `500` on exception

## Request

| Field | Required | Description |
|-------|----------|-------------|
| `course_data` | Yes | `instructionalLanguageName`, `courseLanguageName`, `level`, `usage` |
| `ai_task_inputs` | Yes | See below |

### `ai_task_inputs` (required)

| Key | Required | Description |
|-----|----------|-------------|
| `updated_conversation` | Yes | Array of conversation messages (user/assistant). Must be non-empty. |
| `targetProfile` | No | Target learner profile |
| `learningGoal` | No | Learning goal |
| `lesson` | No | Lesson context |
| `userPrompt` | No | User instruction |
| `dialogContent` | No | Current dialog content to edit |
| `keyVocabulary` | No | Key vocabulary |
| `grammarFocus` | No | Grammar focus |

## Response

- **Success:** `200` with `{"data": <dialog result>}`
- **Validation error:** `400` with `{"error": "..."}`
- **Server error:** `500` with `{"error": "..."}`

The `data` object is the AI response (e.g. `run_result.response` from Anthropic chat).

## Generation Logic

- Uses **Anthropic** (`AnthropicChatService`), not OpenAI
- System prompt built via `PromptUtilsCoursePlannerConversation.build_system_prompt_update_course_planner_dialogs()`
- Passes `updated_conversation` to `aiChat.chat()` for multi-turn dialog
- Up to 2 retries on failure

## Service

- `CoursePlannerServices.generate_course_planner_dialogs()` → `generate_course_planner_dialogs_result()`
- Used for interactive dialog editing in the course planner UI
