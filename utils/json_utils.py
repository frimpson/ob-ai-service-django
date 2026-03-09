import regex
import json
import re
import ast
import json_repair

from apps.ai.utils.debug_utils import DebugUtils
from apps.ai.utils.exception_utils import ExceptionUtils

class JsonUtils:
    
    @staticmethod
    def _extract_json_candidates(data: str) -> list:
        """
        Extract potential JSON objects/arrays from text using proper brace-matching.
        Handles nested structures correctly unlike non-greedy regex.
        
        Args:
            data: String containing potential JSON
            
        Returns:
            List of candidate JSON strings (longest first)
        """
        candidates = []
        i = 0
        
        while i < len(data):
            # Look for opening braces or brackets
            if data[i] in '{[':
                start_char = data[i]
                end_char = '}' if start_char == '{' else ']'
                brace_count = 1
                j = i + 1
                in_string = False
                escape_next = False
                
                # Match braces/brackets properly
                while j < len(data) and brace_count > 0:
                    char = data[j]
                    
                    # Handle escape sequences in strings
                    if escape_next:
                        escape_next = False
                        j += 1
                        continue
                    
                    if char == '\\':
                        escape_next = True
                        j += 1
                        continue
                    
                    # Track string boundaries
                    if char == '"' and not escape_next:
                        in_string = not in_string
                    
                    # Only count braces outside of strings
                    if not in_string:
                        if char in '{[':
                            brace_count += 1
                        elif char in '}]':
                            brace_count -= 1
                    
                    j += 1
                
                # If we found a complete structure, add it
                if brace_count == 0:
                    candidate = data[i:j]
                    candidates.append(candidate)
                    i = j
                else:
                    i += 1
            else:
                i += 1
        
        # Sort by length (longest first) to prioritize complete structures
        candidates.sort(key=len, reverse=True)
        return candidates
    
    @staticmethod
    def _fix_single_quoted_json(json_str: str) -> str:
        """
        Convert single-quoted JSON to double-quoted JSON.
        Handles nested quotes carefully.
        
        Args:
            json_str: JSON string with potentially single quotes
            
        Returns:
            Fixed JSON string with double quotes
        """
        # Replace single quotes with double quotes, but be careful with apostrophes
        fixed = re.sub(r"'([^']*)':", r'"\1":', json_str)  # Fix keys
        fixed = re.sub(r':\s*\'([^\']*)\'', r': "\1"', fixed)  # Fix string values
        return fixed
    
    @staticmethod
    def _escape_unescaped_newlines(json_str: str) -> str:
        """
        Escape unescaped newlines and other control characters in JSON strings.
        This handles JSON that contains literal newlines which are invalid.
        
        Args:
            json_str: JSON string potentially containing unescaped newlines
            
        Returns:
            JSON string with properly escaped newlines
        """
        result = []
        i = 0
        in_string = False
        escape_next = False
        
        while i < len(json_str):
            char = json_str[i]
            
            if escape_next:
                result.append(char)
                escape_next = False
                i += 1
                continue
            
            if char == '\\':
                result.append(char)
                escape_next = True
                i += 1
                continue
            
            if char == '"':
                in_string = not in_string
                result.append(char)
                i += 1
                continue
            
            # Inside strings, escape control characters
            if in_string:
                if char == '\n':
                    result.append('\\n')
                elif char == '\r':
                    result.append('\\r')
                elif char == '\t':
                    result.append('\\t')
                elif ord(char) < 32:  # Other control characters
                    result.append(f'\\u{ord(char):04x}')
                else:
                    result.append(char)
            else:
                result.append(char)
            
            i += 1
        
        return ''.join(result)
    
    @staticmethod
    def clean_return_ai_data(data):
        try:
            # Handle list and object with text attribute (common for AI responses)
            if isinstance(data, list):
                data = data[0]  # Take just the first item
            if hasattr(data, 'text'):
                data = data.text
                
            # Convert to string
            data = str(data)
            
            # Step 1: Remove markdown code block formatting
            # NOTE: Do NOT strip 'json' globally, as it can corrupt keys like 'jsonData'
            
            # Remove TextBlock formatting if present
            if "TextBlock(text='" in data:
                data = data.replace("TextBlock(text=\'", "").strip()
            if "', type='text'" in data:
                data = data.replace("\', type=\'text\'", "").strip()
            
            # Remove markdown formatting
            markdown_pattern = r'```([\s\S]*?)```'
            markdown_matches = re.findall(markdown_pattern, data)
            if markdown_matches:
                data = markdown_matches[0].strip()
                # If the captured content starts with a language label (e.g., 'json') remove just that label
                data = re.sub(r'^\s*json\s*', '', data)
            
            # Step 2: Try direct JSON parsing first
            try:
                return json.loads(data)
            except json.JSONDecodeError:
                pass  # Continue with other methods if direct parsing fails
            
            # Step 3: Handle single-quoted JSON (like your example)
            try:
                potential_dict = data
                
                # Remove outer quotes if they exist and aren't part of valid JSON
                if (potential_dict.startswith('"') and potential_dict.endswith('"')) or \
                (potential_dict.startswith("'") and potential_dict.endswith("'")):
                    potential_dict = potential_dict[1:-1]
                    
                # Parse as Python literal and then convert to JSON
                parsed = ast.literal_eval(potential_dict)
                return parsed
            except (SyntaxError, ValueError):
                pass
            
            # Step 4: Use proper brace-matching to find JSON objects (not non-greedy regex)
            json_candidates = JsonUtils._extract_json_candidates(data)
            
            for candidate in json_candidates:
                try:
                    # Try to parse each candidate
                    return json.loads(candidate)
                except json.JSONDecodeError as e:
                    # First, try escaping unescaped newlines
                    try:
                        escaped_candidate = JsonUtils._escape_unescaped_newlines(candidate)
                        return json.loads(escaped_candidate)
                    except json.JSONDecodeError:
                        pass
                    
                    # If that fails, try to convert single quotes to double quotes
                    try:
                        fixed_json = JsonUtils._fix_single_quoted_json(candidate)
                        return json.loads(fixed_json)
                    except json.JSONDecodeError:
                        pass
                    
                    # Try both fixes combined
                    try:
                        fixed_json = JsonUtils._fix_single_quoted_json(candidate)
                        escaped_json = JsonUtils._escape_unescaped_newlines(fixed_json)
                        return json.loads(escaped_json)
                    except json.JSONDecodeError:
                        continue  # Try the next candidate
            
            # Step 5: Use json_repair for malformed JSON the earlier steps can't handle
            # (e.g. unescaped double quotes inside string values, trailing commas, etc.)
            try:
                return json_repair.loads(data)
            except Exception:
                pass
            
            # Log failure if we couldn't parse any JSON
            raise ValueError("No valid JSON structure found in the response")
            
        except Exception as e:
            # Log the exception
            DebugUtils.logger.error(f"Error in clean_return_ai_data: {e}")
            DebugUtils.logger.error(f"Data: {data}")
            return None

    @staticmethod
    def replace_llm_response_keys(llm_response, key_map: list):
        """
        Replace keys in an LLM response. Used to swap custom schema keys back
        to their original names after an LLM call.

        Args:
            llm_response: The LLM response - dict, list, or string
            key_map: List of single-key dicts mapping old_key -> new_key
                     e.g. [{'pinyin_input': 'word'}, {'character_input': 'definition'}]

        Returns:
            The response with keys replaced, in the same type as the input
        """
        original_type = type(llm_response)

        if isinstance(llm_response, (dict, list)):
            as_string = json.dumps(llm_response, ensure_ascii=False)
        else:
            as_string = str(llm_response)

        for mapping in key_map:
            for old_key, new_key in mapping.items():
                as_string = as_string.replace(old_key, new_key)

        if original_type in (dict, list):
            try:
                return json.loads(as_string)
            except json.JSONDecodeError:
                return as_string

        return as_string