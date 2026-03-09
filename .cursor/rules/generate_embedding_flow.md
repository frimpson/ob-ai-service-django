## Purpose

A concise guide to the end-to-end flow for generating text embeddings via the `generate_embedding` API in the Course Planner domain.

## High-level flow

- **Endpoint**: `course-planner/generate-embedding`
- **Auth**: `CustomBasicAuth`
- **View**: `apps/ai/api/views/course_planner_api_views.py::generate_embedding`
- **Serializer/DTO**: `RequestSerializer` → `RequestDataDto`
- **Service**: `apps/ai/services/course_planner_service.py::CoursePlannerServices.response_embedding_result`
- **Provider**: OpenAI Embeddings API (`text-embedding-3-small`)

## Request

- **Content-Type**: `application/json`
- **Required**: `ai_task_inputs.chunks` as an array of strings to embed
- **Optional**: `assistant_data`, `course_data`, `metadata`, etc. (standard envelope)

```json
{
  "assistant_data": {},
  "ai_task_inputs": {
    "chunks": [
      "Text chunk 1",
      "Text chunk 2"
    ]
  }
}
```

## Response

- On success: HTTP 200 with list of embedding results under `data`
- On invalid request: HTTP 400 with `{ "data": null }`

```json
{
  "data": [
    {
      "chunk_index": 0,
      "text": "Text chunk 1",
      "embedding": [0.0123, -0.0456, 0.0789]
    },
    {
      "chunk_index": 1,
      "text": "Text chunk 2",
      "embedding": [0.0021, -0.0333, 0.0901]
    }
  ]
}
```

## Detailed execution path

1. Request hits view `generate_embedding` in `apps/ai/api/views/course_planner_api_views.py`.
   - Logs payload via `DebugUtils.log_on_demand('generate_embedding', request.data)`.
   - Validates input with `RequestSerializer`. If invalid, responds `400` with `{ data: null }`.
2. Builds `RequestDataDto` via `serializer.create()`.
3. Instantiates `CoursePlannerServices` with values from `request_dto` (e.g., `assistant_data`).
4. Calls `CoursePlannerServices.response_embedding_result(request_dto)`.
5. In `response_embedding_result` (file: `apps/ai/services/course_planner_service.py`):
   - Iterates `request_dto.ai_task_inputs['chunks']`.
   - For each chunk, creates an `openai.Client()` and calls `client.embeddings.create(model="text-embedding-3-small", input=chunk)`.
   - Appends to `data` array objects of the form: `{ chunk_index, text, embedding }`.
   - Returns the `data` array. Errors are logged via `ExceptionUtils.log_exception(e)` and returned as a string.
6. View returns `Response(data={"data": data}, status=200)` and logs output via `DebugUtils`.

## Authentication

- Requires `CustomBasicAuth`. Ensure valid basic credentials are supplied by the caller.

## OpenAI configuration

- Uses `openai` Python SDK. An API key must be configured in the environment (e.g., `OPENAI_API_KEY`).
- Model: `text-embedding-3-small`.

## Notes and considerations

- **Input contract**: `ai_task_inputs.chunks` must be present and be an array of strings.
- **Performance**: One embedding API call per chunk. Consider batching (the OpenAI API supports multiple inputs) if throughput or latency becomes a concern.
- **Logging**: Controlled by `DebugUtils.log_on_demand` toggles labeled `generate_embedding`.
- **Error handling**: Any exception in the service is logged and the error string is returned as the `data` payload.

## Key references

- View: `apps/ai/api/views/course_planner_api_views.py`
- URLs: `apps/ai/api/urls.py` → `path('course-planner/generate-embedding', ...)`
- Serializer: `apps/ai/api/serializers/requests_serializer.py`
- DTO: `apps/ai/api/dtos/request_data_dto.py`
- Service: `apps/ai/services/course_planner_service.py` (method `response_embedding_result`)
