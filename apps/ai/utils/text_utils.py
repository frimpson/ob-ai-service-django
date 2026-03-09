import json
import os
import re
import unicodedata
from markdown_it import MarkdownIt
from mdit_plain.renderer import RendererPlain

class TextUtils:
    
    @staticmethod
    def remove_markdown_formatting(text: str) -> str:
        parser = MarkdownIt(renderer_cls=RendererPlain)
        md_text = text
        plain_text = parser.render(md_text)
        return plain_text
    @staticmethod
    def remove_markdown_formatting_from_list(text_list: list[str]) -> list[str]:
        return [TextUtils.remove_markdown_formatting(text) for text in text_list]
    
    @staticmethod
    def camel_to_snake_case(text: str) -> str:
        """
        Convert camelCase or PascalCase to snake_case.
        
        Args:
            text: Text in camelCase or PascalCase format
            
        Returns:
            Text converted to snake_case
        """
        # Insert an underscore before any uppercase letter that follows a lowercase letter or digit
        # This handles cases like "camelCase" -> "camel_Case"
        s1 = re.sub('([a-z0-9])([A-Z])', r'\1_\2', text)
        
        # Insert an underscore before any uppercase letter that is followed by a lowercase letter
        # This handles cases like "XMLHttpRequest" -> "XML_Http_Request"
        s2 = re.sub('([A-Z])([A-Z][a-z])', r'\1_\2', s1)
        
        # Convert to lowercase
        return s2.lower()
    
    @staticmethod
    def translate(key: str, language_code: str = "en") -> str:
        """
        Get translated text for a given key and language code.
        
        Args:
            key: Translation key (can be nested with dots, e.g., 'course_planner.full_content')
            language_code: Language code (e.g., 'en', 'es', 'fr')
            
        Returns:
            Translated text or the key itself if translation not found
        """
        try:
            # Get the directory where this file is located
            current_dir = os.path.dirname(os.path.abspath(__file__))
            # Navigate to locales folder (one level up from utils)
            locales_dir = os.path.join(os.path.dirname(current_dir), "locales")
            locale_file = os.path.join(locales_dir, f"{language_code}.json")
            
            # Check if locale file exists
            if not os.path.exists(locale_file):
                # Fallback to English if requested language not found
                locale_file = os.path.join(locales_dir, "en.json")
                if not os.path.exists(locale_file):
                    return key  # Return key if no translation files found
            
            # Load translation file
            with open(locale_file, 'r', encoding='utf-8') as f:
                translations = json.load(f)
            
            # Navigate through nested keys
            keys = key.split('.')
            value = translations
            
            for k in keys:
                if isinstance(value, dict) and k in value:
                    value = value[k]
                else:
                    return key  # Return key if path not found
            
            return str(value) if value else key
            
        except Exception:
            # Return the key if any error occurs
            return key
    
    @staticmethod
    def normalize_text_for_comparison(text: str) -> str:
        """
        Normalize text for comparison while preserving locale integrity.
        
        Used for case-insensitive, locale-aware comparisons of questions, vocabulary terms, and other text.
        
        - Strips whitespace
        - Applies Unicode normalization (NFC form)
        - Lowercases using casefold() for locale-safe comparison
        
        Args:
            text: The text to normalize
            
        Returns:
            Normalized text safe for comparison
            
        Examples:
            >>> normalize_text_for_comparison("  Café  ")
            'café'
            >>> normalize_text_for_comparison("  Hello  ")
            'hello'
        """
        if not text:
            return ""
        
        # Strip whitespace
        text = text.strip()
        
        # Normalize to NFC (composed form)
        text = unicodedata.normalize('NFC', text)
        
        # Use casefold() for locale-aware lowercasing
        text = text.casefold()
        
        return text