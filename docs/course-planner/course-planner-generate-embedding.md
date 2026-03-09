# Course Planner Generate Embedding

**Endpoint:** `POST /course-planner/generate-embedding`  
**Auth:** `CustomBasicAuth`  
**View:** `course_planner_api_views.generate_embedding`

## Purpose

Generates vector embeddings for text chunks and optionally a document summary. Used for semantic search and content similarity. **Synchronous** – returns the result in the HTTP response.

## Flow

1. Request validated via `RequestSerializer` → `RequestDataDto`
2. On validation failure: returns `400` with `{"data": null}`
3. Calls `CoursePlannerServices.response_embedding_result_with_retry()`
4. Returns `200` with `{"data": <result>}`

## Request

| Field | Required | Description |
|-------|----------|-------------|
| `ai_task_inputs` | Yes | Must contain `chunks` |
| `assistant_data` | No | Standard envelope |

### `ai_task_inputs.chunks`

**Required.** Non-empty array of strings to embed.

### `ai_task_inputs.include_summary`

**Optional.** Boolean, default `True`. When true, generates a summary and its embedding.

## Response

```json
{
  "data": {
    "summary": {
      "text": "<summary string>",
      "embedding": [0.0123, -0.0456, ...]
    },
    "chunks": [
      {
        "chunk_index": 0,
        "text": "Original chunk text",
        "embedding": [0.0123, -0.0456, ...]
      }
    ]
  }
}
```

- `summary`: Present when `include_summary` is true. Empty `{"text": "", "embedding": []}` on failure.
- `chunks`: One object per input chunk with `chunk_index`, `text`, `embedding`.

## Generation Logic

1. **Embeddings:** `OpenAIChatService.embed_texts()` with `text-embedding-3-small`. Batches all chunks in one call.
2. **Summary (if enabled):**
   - Target sentence count: ~10% of chunks if &lt;250, ~5% if &lt;500, ~2% otherwise (min 3)
   - Uses embedding-aware selection (clustering/diversity) when NumPy/sklearn available
   - Fallback: single-pass or map-reduce summarization
   - Summary is embedded with the same model
3. **Retries:** Up to 3 attempts if `chunks` is empty; returns `{"summary": "", "chunks": []}` after all retries

## Provider

- **OpenAI** `text-embedding-3-small` only (do not change – affects search behavior)

## Service

- `CoursePlannerServices.response_embedding_result()` → `response_embedding_result_with_retry()`
