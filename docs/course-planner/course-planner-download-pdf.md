# Course Planner Download PDF

**Endpoint:** `GET /course-planner/download-pdf`  
**Auth:** `CustomBasicAuth`  
**View:** `course_planner_api_views.download_course_planner_pdf`

## Purpose

Generates a PDF e-book from a course planner structure. Uses WeasyPrint to render an HTML template to PDF. **Synchronous** – returns the PDF as an HTTP response.

## Flow

1. Request validated via `RequestSerializer` → `RequestDataDto`
2. On validation failure: returns `400` with `{"error": "Invalid request data", "details": <serializer errors>}`
3. Extracts `course_planner_data` from request; returns `400` if missing
4. Builds `CoursePlannerPdfDto` with `course_planner_data`, `metadata`, `course_data`, `assistant_data`
5. Calls `CoursePlannerPdfServices.generate_pdf_from_course_planner()`
6. Returns `HttpResponse` with PDF attachment

## Request

Request data (query params or body, depending on client) must include:

| Field | Required | Description |
|-------|----------|-------------|
| `course_planner_data` | Yes | Full course planner structure (sections, lessons, content) |
| `metadata` | No | Additional metadata |
| `course_data` | No | Course info (language, level) |
| `assistant_data` | No | Assistant config |

### `course_planner_data` structure

- `title`, `instructionalLanguage`, `sections[]`
- Each section: `lessons[]`
- Each lesson: `title`, `dialogContent`, `content` (keyVocabulary, essentialPhrases, grammarFocus, originalDialogs, etc.)
- `content[]` – course-level content items with `title`, `description`
- `thumbnail` – course/lesson thumbnails (URLs validated before rendering)

## Response

- **Success:** `200` with `Content-Type: application/pdf`, `Content-Disposition: attachment; filename="<title>.pdf"`
- **Validation error:** `400`
- **Server error:** `500` with `{"error": "Failed to generate PDF: ..."}`

## Generation Logic

1. Renders `course_planner/course_planner_ebook.html` with processed context
2. Processes thumbnails (validates URLs; removes invalid ones)
3. Converts level to CEFR (1→A1, 2→A2, etc.)
4. Applies translations via `TextUtils.translate()` for template labels
5. Uses WeasyPrint with Noto Sans fonts
6. Filename derived from `course_planner_data.title` (sanitized)

## Service

- `CoursePlannerPdfServices.generate_pdf_from_course_planner()`
- Template: `course_planner/course_planner_ebook.html`
- Requires WeasyPrint
