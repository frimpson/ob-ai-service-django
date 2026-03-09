import logging
from typing import Any, Dict

from django.http import HttpResponse
from django.template.loader import render_to_string
from weasyprint import CSS

from apps.ai.prompts.prompt_utils_course_planner_reading import PromptUtilsCoursePlannerReading
from apps.ai.utils.course_usage_utils import is_conversation_course, is_reading_course
from apps.ai.utils.debug_utils import DebugUtils
from apps.ai.constants.enums import AiProvider
from apps.ai.prompts.prompt_utils_course_planner_conversation import PromptUtilsCoursePlannerConversation

try:
    from weasyprint import HTML
    from weasyprint.text.fonts import FontConfiguration

    WEASYPRINT_AVAILABLE = True
except ImportError:
    WEASYPRINT_AVAILABLE = False
    HTML = None
    FontConfiguration = None
from apps.ai.api.dtos.request_data_dto import RequestDataDto
from apps.ai.api.dtos.course_planner_pdf_dto import CoursePlannerPdfDto
from apps.ai.api.ai_services.ai_management_services import AiManagementServices
from apps.ai.utils.exception_utils import ExceptionUtils
from apps.ai.utils.text_utils import TextUtils


class CoursePlannerPdfServices:
    """Service for generating e-book style PDF documents from course planner structures using WeasyPrint"""

    def __init__(self):
        self.logger = logging.getLogger("ai")
        self.ai_service = AiManagementServices()

        if not WEASYPRINT_AVAILABLE:
            raise ImportError(
                "WeasyPrint is not installed. Please install it with: pip install WeasyPrint"
            )

        self.font_config = FontConfiguration()

    def generate_pdf_from_classroom_test(self, request_dto: RequestDataDto) -> HttpResponse:
        """
        Generate PDF from classroom test data using WeasyPrint and HTML templates
        """
        try:
            course_planner_data = request_dto.course_planner_data
            if not course_planner_data:
                raise ValueError("Missing course_planner_data")
            
            classroom_test_data = request_dto.ai_task_inputs.get("classroomTest", None)
            if not classroom_test_data:
                raise ValueError("Missing classroom_test_data")
            
            DebugUtils.log_on_demand('classroom_test_data', classroom_test_data, toggle=False)
            built_prompt = None
            if is_conversation_course(request_dto.course_data['usage']):
                built_prompt = PromptUtilsCoursePlannerConversation.build_prompt_generate_classroom_test_content(classroom_test_data, request_dto)
            elif is_reading_course(request_dto.course_data['usage']):
                built_prompt = PromptUtilsCoursePlannerReading.build_prompt_generate_reading_classroom_test_content(classroom_test_data, request_dto)
            else:
                raise ValueError("Invalid usage")
            built_prompt = PromptUtilsCoursePlannerConversation.build_prompt_generate_classroom_test_content(classroom_test_data, request_dto)
            ai_management_services = AiManagementServices()
            run_result = ai_management_services.single_exchange(built_prompt, "You are an expert document designer specializing in educational tests. You only respond in html format.", aiProvider=AiProvider.GEMINI)

            DebugUtils.log_on_demand('run_result', run_result, toggle=False)
            if run_result is None:
                raise ValueError("Failed to process document")
            return run_result
            
        except Exception as e:
            ExceptionUtils.log_exception(e)
            raise e

    def generate_pdf_from_course_planner(self, dto: CoursePlannerPdfDto) -> HttpResponse:
        """
        Generate PDF e-book from course planner structure using WeasyPrint and HTML templates

        Args:
            dto: CoursePlannerPdfDto containing course planner data

        Returns:
            HttpResponse with PDF attachment
        """
        try:
            course_data = dto.course_planner_data

            # Extract language code for translations
            self.language_code = (
                course_data.get("instructionalLanguage")
                or dto.course_data.get("instructionalLanguageName")
                or "en"  # Default fallback
            )
            self.language_code = str(self.language_code).lower()
            self.logger.info(f"Using language code '{self.language_code}' for PDF translations")

            # Prepare context for template rendering
            context = self._prepare_template_context(course_data, dto)

            # Process thumbnails for better rendering
            context = self._process_thumbnails(context)

            # Render HTML template
            html_content = render_to_string("course_planner/course_planner_ebook.html", context)

            # Generate PDF using WeasyPrint
            html = HTML(string=html_content)

            css = CSS(
                string="""            
              div { font-family: 'Noto Sans', 'Noto Sans Local','Noto Sans JP'}""",
                font_config=self.font_config,
            )

            # Create PDF with proper font configuration
            pdf_bytes = html.write_pdf(font_config=self.font_config, stylesheets=[css])

            # Validate PDF output
            if not pdf_bytes or len(pdf_bytes) < 100:
                raise ValueError("Generated PDF is empty or too small")

            # Create HTTP response
            response = HttpResponse(pdf_bytes, content_type="application/pdf")
            course_title = self._safe_filename(course_data.get("title", "Course_Planner"))
            response["Content-Disposition"] = f'attachment; filename="{course_title}.pdf"'

            self.logger.info(f"PDF generated successfully: {len(pdf_bytes)} bytes")
            return response

        except Exception as e:
            ExceptionUtils.log_exception(e)
            raise e

    def _prepare_template_context(
        self, course_data: Dict[str, Any], dto: CoursePlannerPdfDto
    ) -> Dict[str, Any]:
        """
        Prepare context data for HTML template rendering

        Args:
            course_data: Course planner data
            dto: Complete DTO with additional data

        Returns:
            Dictionary with template context
        """
        # Process sections and lessons
        processed_sections = []
        for i, section in enumerate(course_data.get("sections", []), 1):
            processed_lessons = []
            for j, lesson in enumerate(section.get("lessons", []), 1):
                processed_lesson = {
                    **lesson,
                    "lesson_number": f"{i}.{j}",
                    "processed_dialog": self._process_dialog_content(
                        lesson.get("dialogContent", "")
                    ),
                    "processed_content": self._process_lesson_content(lesson.get("content", {})),
                }
                processed_lessons.append(processed_lesson)

            processed_section = {**section, "section_number": i, "lessons": processed_lessons}
            processed_sections.append(processed_section)

        # Process content items with translations
        processed_content = []
        for item in course_data.get("content", []):
            original_title = item.get("title", "")
            description = item.get("description", "")

            if original_title and description:
                # Convert title to snake_case for translation key
                snake_case_title = TextUtils.camel_to_snake_case(original_title)
                translation_key = f"course_planner.{snake_case_title}"

                # Get translated title, fallback to formatted original if not found
                translated_title = self._get_translation(translation_key)
                if translated_title == translation_key:
                    # Translation not found, use formatted original title
                    translated_title = original_title.replace("_", " ").title()

                processed_content.append({"title": translated_title, "description": description})

        # Process course info with level conversion
        processed_course_info = dto.course_data.copy() if dto.course_data else {}
        if "level" in processed_course_info:
            processed_course_info["level"] = self._convert_level_to_cefr(
                processed_course_info["level"]
            )

        # Build nested translations for template dot-notation access
        flat_translations = self._get_translations()
        nested_translations = self._build_nested_translations(flat_translations)

        # Prepare template context
        context = {
            "course_data": course_data,
            "sections": processed_sections,
            "content_items": processed_content,
            "language_code": self.language_code,
            "translations": nested_translations,
            "metadata": dto.metadata,
            "course_info": processed_course_info,
            "assistant_info": dto.assistant_data,
        }
        return context

    def _build_nested_translations(self, flat: Dict[str, str]) -> Dict[str, Any]:
        """Convert flat translation dict (with dot keys) into nested dict for template dot access."""
        nested: Dict[str, Any] = {}
        for key, value in flat.items():
            parts = key.split(".")
            cursor = nested
            for part in parts[:-1]:
                if part not in cursor or not isinstance(cursor[part], dict):
                    cursor[part] = {}
                cursor = cursor[part]
            cursor[parts[-1]] = value
        return nested

    def _process_dialog_content(self, dialog_content: str) -> list:
        """
        Process dialog content into structured format for template rendering

        Args:
            dialog_content: Raw dialog content string

        Returns:
            List of dialog lines with speaker and text
        """
        if not dialog_content:
            return []

        dialog_lines = []
        lines = dialog_content.split("\n")

        for line in lines:
            line = line.strip()
            if line:
                if ":" in line:
                    # Speaker line
                    speaker, text = line.split(":", 1)
                    dialog_lines.append({
                        "type": "speaker",
                        "speaker": speaker.strip(),
                        "text": text.strip(),
                    })
                else:
                    # Narrative or description line
                    dialog_lines.append({"type": "narrative", "text": line})

        return dialog_lines

    def _process_lesson_content(self, lesson_content: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process lesson content for better template rendering

        Args:
            lesson_content: Raw lesson content dictionary

        Returns:
            Processed lesson content
        """
        if not lesson_content:
            return {}

        processed = lesson_content.copy()
        # Process vocabulary items
        if 'keyVocabulary' in processed and processed['keyVocabulary'] is not None:
            vocab_items = []
            for item in processed["keyVocabulary"]:
                if isinstance(item, dict):
                    vocab_items.append(item)
                else:
                    # Handle string items
                    vocab_items.append({"word": str(item), "definition": "", "example": ""})
            processed["keyVocabulary"] = vocab_items

        # Process essential phrases
        if 'essentialPhrases' in processed and processed['essentialPhrases'] is not None:
            phrase_items = []
            for item in processed["essentialPhrases"]:
                if isinstance(item, dict):
                    phrase_items.append(item)
                else:
                    # Handle string items
                    phrase_items.append({"phrase": str(item), "meaning": "", "usage": ""})
            processed["essentialPhrases"] = phrase_items

        # Process grammar focus
        if 'grammarFocus' in processed and processed['grammarFocus'] is not None:
            grammar_items = []
            for item in processed["grammarFocus"]:
                if isinstance(item, dict):
                    normalized = item.copy()
                    # Normalize examples: handle keys 'realLifeExamples' or 'example'
                    examples_value = None
                    if "realLifeExamples" in normalized:
                        examples_value = normalized.get("realLifeExamples")
                    elif "example" in normalized:
                        examples_value = normalized.get("example")

                    # Coerce examples_value to a list
                    if examples_value is None:
                        normalized["realLifeExamples"] = []
                    elif isinstance(examples_value, list):
                        normalized["realLifeExamples"] = examples_value
                    else:
                        normalized["realLifeExamples"] = [str(examples_value)]

                    # Ensure required keys exist
                    if "concept" not in normalized:
                        normalized["concept"] = str(normalized.get("title", ""))
                    if "explanation" not in normalized:
                        normalized["explanation"] = str(normalized.get("description", ""))

                    grammar_items.append(normalized)
                else:
                    # Handle string items
                    grammar_items.append({
                        "concept": str(item),
                        "explanation": "",
                        "realLifeExamples": [],
                    })
            processed["grammarFocus"] = grammar_items

        # Process additional dialogs
        if 'originalDialogs' in processed and processed['originalDialogs'] is not None:
            dialog_items = []
            original_dialogs = processed.get("originalDialogs") or []
            if not isinstance(original_dialogs, list):
                original_dialogs = [original_dialogs]
            for dialog in original_dialogs:
                if isinstance(dialog, dict):
                    processed_dialog = dialog.copy()
                    if "content" in processed_dialog:
                        processed_dialog["processed_content"] = self._process_dialog_content(
                            processed_dialog["content"]
                        )
                    dialog_items.append(processed_dialog)
                else:
                    # Handle string items
                    dialog_items.append({
                        "title": "",
                        "context": "",
                        "content": str(dialog),
                        "processed_content": self._process_dialog_content(str(dialog)),
                        "focusPoints": [],
                    })
            processed["originalDialogs"] = dialog_items

        return processed

    def _get_translation(self, key: str) -> str:
        """Get translation for a key using the current language code"""
        return TextUtils.translate(key, getattr(self, "language_code", "en"))

    def _get_translations(self) -> Dict[str, str]:
        """
        Get all relevant translations for the template

        Returns:
            Dictionary of translated strings
        """
        translation_keys = [
            "course_planner.table_of_contents",
            "course_planner.course_overview",
            "course_planner.introduction_video_narrative",
            "course_planner.context",
            "course_planner.dialog",
            "course_planner.lesson_objectives",
            "course_planner.key_vocabulary",
            "course_planner.essential_phrases",
            "course_planner.grammar_focus",
            "course_planner.language_tips",
            "course_planner.online_content_and_practice_activities",
            "course_planner.additional_dialogs",
            "course_planner.time_estimates",
            "course_planner.live_lesson_time",
            "course_planner.online_study_time",
            "course_planner.example",
            "course_planner.usage",
            "course_planner.focus_points",
            "course_planner.self_study_modules",
            "course_planner.live_class_objective",
            "course_planner.assessment_strategy",
            "course_planner.description",
        ]

        translations = {}
        for key in translation_keys:
            translated = self._get_translation(key)
            # Use the key as fallback if translation not found
            if translated == key:
                # Convert key to readable format
                readable_key = key.split(".")[-1].replace("_", " ").title()
                translations[key] = readable_key
            else:
                translations[key] = translated

        return translations

    def _safe_filename(self, filename: str) -> str:
        """
        Convert filename to safe format for download

        Args:
            filename: Original filename

        Returns:
            Safe filename for download
        """
        if not filename:
            return "Course_Planner"

        # Replace spaces with underscores and remove special characters
        safe_name = "".join(c for c in filename if c.isalnum() or c in (" ", "-", "_")).rstrip()
        safe_name = safe_name.replace(" ", "_")

        return safe_name if safe_name else "Course_Planner"

    def _convert_level_to_cefr(self, level) -> str:
        """
        Convert numeric level to CEFR level string

        Args:
            level: Numeric level (1-6) or existing string

        Returns:
            CEFR level string (A1, A2, B1, B2, C1, C2)
        """
        # If level is already a string, check if it's a valid CEFR level
        if isinstance(level, str):
            valid_cefr_levels = ["A1", "A2", "B1", "B2", "C1", "C2"]
            if level.upper() in valid_cefr_levels:
                return level.upper()
            # If string but not valid CEFR, try to convert to int
            try:
                level = int(level)
            except (ValueError, TypeError):
                return "B1"  # Default for invalid strings

        # Convert numeric level to CEFR
        try:
            level_num = int(level)
            level_map = {1: "A1", 2: "A2", 3: "B1", 4: "B2", 5: "C1", 6: "C2"}
            return level_map.get(level_num, "B1")  # Default to B1
        except (ValueError, TypeError):
            return "B1"  # Default fallback

    def _process_thumbnails(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process thumbnails in the context to ensure they render properly in PDF

        Args:
            context: Template context dictionary

        Returns:
            Updated context with processed thumbnails
        """
        try:
            # Process course thumbnail
            course_data = context.get("course_data", {})
            thumbnail_url = course_data.get("thumbnail", "")

            if thumbnail_url:
                # Validate and process thumbnail URL
                processed_thumbnail = self._validate_thumbnail_url(thumbnail_url)
                if processed_thumbnail:
                    context["course_data"]["thumbnail"] = processed_thumbnail
                    self.logger.info(f"Course thumbnail processed: {processed_thumbnail}")
                else:
                    # Remove invalid thumbnail
                    context["course_data"]["thumbnail"] = None
                    self.logger.warning(f"Invalid course thumbnail URL removed: {thumbnail_url}")

            # Process lesson thumbnails
            sections = context.get("sections", [])
            for section in sections:
                lessons = section.get("lessons", [])
                for lesson in lessons:
                    lesson_thumbnail = lesson.get("thumbnail", "")
                    if lesson_thumbnail:
                        processed_lesson_thumbnail = self._validate_thumbnail_url(lesson_thumbnail)
                        if processed_lesson_thumbnail:
                            lesson["thumbnail"] = processed_lesson_thumbnail
                            self.logger.info(
                                f"Lesson thumbnail processed: {processed_lesson_thumbnail}"
                            )
                        else:
                            # Remove invalid thumbnail
                            lesson["thumbnail"] = None
                            self.logger.warning(
                                f"Invalid lesson thumbnail URL removed: {lesson_thumbnail}"
                            )

            return context

        except Exception as e:
            self.logger.error(f"Error processing thumbnails: {str(e)}")
            # Return context without thumbnails if processing fails
            return context

    def _validate_thumbnail_url(self, url: str) -> str:
        """
        Validate and process thumbnail URL for PDF rendering

        Args:
            url: Thumbnail URL to validate

        Returns:
            Validated URL or empty string if invalid
        """
        if not url or not isinstance(url, str):
            return ""

        url = url.strip()

        # Check if URL is valid
        if not url.startswith(("http://", "https://", "data:")):
            return ""

        # Check for common image extensions (including query parameters)
        valid_extensions = (".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg")
        url_lower = url.lower()

        # Allow data URLs (base64 images)
        if url.startswith("data:image/"):
            return url

        # Check if URL has valid image extension (including with query parameters)
        has_valid_extension = any(ext in url_lower for ext in valid_extensions)

        # Check for common image hosting services and placeholder services
        is_image_service = any(
            service in url_lower
            for service in [
                "imgur.com",
                "cloudinary.com",
                "amazonaws.com",
                "googleusercontent.com",
                "unsplash.com",
                "pexels.com",
                "pixabay.com",
                "shutterstock.com",
                "via.placeholder.com",
                "placeholder.com",
                "picsum.photos",
                "dummyimage.com",
                "fakeimg.pl",
                "placehold.it",
                "placeimg.com",
            ]
        )

        # Check if URL looks like an image (has image-related keywords or extensions)
        looks_like_image = any(
            keyword in url_lower
            for keyword in [
                "image",
                "img",
                "photo",
                "picture",
                "thumbnail",
                "avatar",
                ".jpg",
                ".jpeg",
                ".png",
                ".gif",
                ".webp",
                ".svg",
            ]
        )

        if has_valid_extension or is_image_service or looks_like_image:
            return url

        return ""
