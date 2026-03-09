import json
from typing import List, Dict, Any, Union
from apps.ai.utils.debug_utils import DebugUtils


class I18nChunkUtils:
    """Utility for splitting large i18n JSON files into manageable chunks for parallel processing."""
    
    MAX_LINES_PER_CHUNK = 250
    
    @staticmethod
    def split_i18n_json_into_chunks(i18n_data: Union[str, dict], max_lines: int = MAX_LINES_PER_CHUNK) -> List[Dict[str, Any]]:
        """
        Split a large i18n JSON into chunks for parallel LLM processing.
        
        Args:
            i18n_data: Either a JSON string or dict representing the i18n file
            max_lines: Maximum number of lines per chunk (default: 250)
            
        Returns:
            List of dicts with structure: {
                'index': int,
                'total': int,
                'json_chunk': dict or str (the actual chunk data),
                'line_range': (start_line, end_line)
            }
        """
        # Convert to dict if string
        if isinstance(i18n_data, str):
            try:
                i18n_dict = json.loads(i18n_data)
            except json.JSONDecodeError:
                DebugUtils.logger.warning("Failed to parse i18n_data as JSON, treating as single chunk")
                return [{
                    'index': 0,
                    'total': 1,
                    'json_chunk': i18n_data,
                    'line_range': (1, 1)
                }]
        else:
            i18n_dict = i18n_data
        
        # Convert to JSON string with proper formatting
        json_str = json.dumps(i18n_dict, ensure_ascii=False, indent=2)
        lines = json_str.split('\n')
        
        # If within max_lines, return as single chunk
        if len(lines) <= max_lines:
            return [{
                'index': 0,
                'total': 1,
                'json_chunk': i18n_dict,
                'line_range': (1, len(lines))
            }]
        
        # Split into chunks
        chunks = []
        current_chunk_lines = []
        current_start_line = 1
        chunk_index = 0
        
        for i, line in enumerate(lines):
            current_chunk_lines.append(line)
            
            # Check if we've reached max lines or if this is the last line
            if len(current_chunk_lines) >= max_lines or i == len(lines) - 1:
                chunk_str = '\n'.join(current_chunk_lines)
                
                try:
                    # Try to parse the chunk as JSON
                    chunk_dict = json.loads(chunk_str)
                except json.JSONDecodeError:
                    # If parsing fails, try adding closing braces
                    try:
                        chunk_dict = json.loads(chunk_str + '\n}')
                    except json.JSONDecodeError:
                        DebugUtils.logger.warning(f"Failed to parse chunk {chunk_index}, keeping as string")
                        chunk_dict = chunk_str
                
                current_end_line = current_start_line + len(current_chunk_lines) - 1
                chunks.append({
                    'index': chunk_index,
                    'total': -1,  # Will be updated later
                    'json_chunk': chunk_dict,
                    'line_range': (current_start_line, current_end_line)
                })
                
                current_start_line = current_end_line + 1
                current_chunk_lines = []
                chunk_index += 1
        
        # Update total count for all chunks
        total_chunks = len(chunks)
        for chunk in chunks:
            chunk['total'] = total_chunks
        
        DebugUtils.logger.info(f"Split i18n JSON into {total_chunks} chunks (max {max_lines} lines per chunk)")
        return chunks
    
    @staticmethod
    def merge_i18n_chunks(chunk_results: Dict[int, Any]) -> Dict[str, Any]:
        """
        Merge translated chunks back into a single i18n JSON.
        
        Args:
            chunk_results: Dict mapping chunk_index to translated chunk data
                          Expected format: {0: {...}, 1: {...}, ...}
        
        Returns:
            Merged dictionary containing all translated content
        """
        if not chunk_results:
            return {}
        
        # Sort by chunk index to ensure proper merge order
        sorted_indices = sorted(chunk_results.keys())
        
        merged = {}
        
        for index in sorted_indices:
            chunk_data = chunk_results[index]
            
            # Handle case where chunk_data might be a string (fallback)
            if isinstance(chunk_data, str):
                try:
                    chunk_dict = json.loads(chunk_data)
                except json.JSONDecodeError:
                    DebugUtils.logger.warning(f"Failed to parse chunk {index} as JSON")
                    continue
            elif isinstance(chunk_data, dict):
                chunk_dict = chunk_data
            else:
                DebugUtils.logger.warning(f"Unexpected chunk type for index {index}: {type(chunk_data)}")
                continue
            
            # Deep merge chunk into result
            # For i18n files, we typically want to merge dictionaries recursively
            merged = I18nChunkUtils._deep_merge_dicts(merged, chunk_dict)
        
        DebugUtils.logger.info(f"Merged {len(sorted_indices)} chunks into single i18n JSON")
        return merged
    
    @staticmethod
    def _deep_merge_dicts(base: dict, updates: dict) -> dict:
        """
        Recursively merge updates dict into base dict.
        
        Args:
            base: Base dictionary
            updates: Dictionary to merge into base
            
        Returns:
            Merged dictionary
        """
        result = base.copy()
        
        for key, value in updates.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                # Recursively merge nested dicts
                result[key] = I18nChunkUtils._deep_merge_dicts(result[key], value)
            else:
                # Overwrite or add new key
                result[key] = value
        
        return result
