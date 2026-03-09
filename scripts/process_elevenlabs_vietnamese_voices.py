#!/usr/bin/env python3
"""
Process ElevenLabs Vietnamese Voices Configuration

This script processes Vietnamese voices from the ElevenLabs API data and updates 
the voice_language_config_elevenlabs.json file to match the VBEE structure.

It creates Vietnamese voice entries with proper structure including elevenlabs_voice_id
for API calls and voice_id for internal use.

This script is specifically designed for Vietnamese voices only.
"""

import json
import sys
import glob
from collections import defaultdict
from datetime import datetime

def load_json_file(filepath):
    """Load JSON file safely"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"Error loading {filepath}: {e}")
        return None

def save_json_file(filepath, data):
    """Save JSON file with proper formatting"""
    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
        return True
    except Exception as e:
        print(f"Error saving {filepath}: {e}")
        return False

def find_latest_vietnamese_voice_file():
    """Find the latest Vietnamese voice data file"""
    pattern = 'scripts/voices/vi-*users-*.json'
    files = glob.glob(pattern)
    if not files:
        print(f"No Vietnamese voice files found matching pattern: {pattern}")
        return None
    
    # Sort by modification time and get the latest
    latest_file = max(files, key=lambda f: os.path.getmtime(f))
    print(f"Using latest Vietnamese voice file: {latest_file}")
    return latest_file

def determine_gender(voice):
    """Determine gender from voice data with multiple methods"""
    # Method 1: Check labels
    labels = voice.get('labels', {})
    if isinstance(labels, dict):
        gender = labels.get('gender', '').lower().strip()
        if gender in ['male', 'female']:
            return gender
    
    # Method 2: Check sharing info labels
    sharing = voice.get('sharing', {})
    if sharing:
        sharing_labels = sharing.get('labels', {})
        if isinstance(sharing_labels, dict):
            gender = sharing_labels.get('gender', '').lower().strip()
            if gender in ['male', 'female']:
                return gender
    
    # Method 3: Check name for gender indicators (Vietnamese specific)
    name = voice.get('name', '').lower()
    
    # Common Vietnamese male indicators
    male_indicators = ['anh', 'ông', 'thầy', 'bác', 'chú', 'male', 'nam']
    # Common Vietnamese female indicators  
    female_indicators = ['chị', 'cô', 'bà', 'female', 'nữ', 'em gái']
    
    for indicator in male_indicators:
        if indicator in name:
            return 'male'
    
    for indicator in female_indicators:
        if indicator in name:
            return 'female'
    
    # Default to male if no clear indication
    return 'male'

def extract_accent_region(voice):
    """Extract accent/region information from Vietnamese voice"""
    name = voice.get('name', '').lower()
    labels = voice.get('labels', {})
    
    # Check labels first
    if isinstance(labels, dict):
        accent = labels.get('accent', '').lower()
        if accent:
            if any(indicator in accent for indicator in ['north', 'hà nội', 'hanoi']):
                return 'northern'
            elif any(indicator in accent for indicator in ['south', 'sài gòn', 'saigon', 'hồ chí minh']):
                return 'southern'  
            elif any(indicator in accent for indicator in ['central', 'huế', 'hue', 'trung']):
                return 'central'
    
    # Check name for regional indicators
    if any(indicator in name for indicator in ['north', 'bắc', 'hà nội', 'hanoi']):
        return 'northern'
    elif any(indicator in name for indicator in ['south', 'nam', 'sài gòn', 'saigon', 'hồ chí minh']):
        return 'southern'
    elif any(indicator in name for indicator in ['central', 'trung', 'huế', 'hue']):
        return 'central'
    
    # Default to northern (most common)
    return 'northern'

def process_elevenlabs_vietnamese_voices():
    """
    Process ElevenLabs Vietnamese voices data and update configuration
    
    Creates Vietnamese voice entries similar to VBEE structure but with
    elevenlabs_voice_id for API calls
    """
    
    # Find the latest Vietnamese voices data file
    voices_file = find_latest_vietnamese_voice_file()
    if not voices_file:
        return False
    
    # Load the Vietnamese voices data
    voices_data = load_json_file(voices_file)
    if not voices_data:
        print("Failed to load Vietnamese voices data")
        return False
    
    # Load current ElevenLabs config
    current_config = load_json_file('apps/ai/constants/voice_language_config_elevenlabs.json')
    if not current_config:
        print("Failed to load current ElevenLabs config")
        return False
    
    print(f"Processing {len(voices_data)} Vietnamese voices...")
    
    # Group voices by region and gender
    grouped_voices = defaultdict(lambda: defaultdict(list))
    
    # Process each voice
    for voice in voices_data:
        if not isinstance(voice, dict):
            continue
            
        elevenlabs_voice_id = voice.get('voice_id')  # The actual ElevenLabs voice_id
        name = voice.get('name', '').strip()
        
        # Skip invalid entries
        if not elevenlabs_voice_id or not name:
            continue
            
        # Determine gender and region
        gender = determine_gender(voice)
        region = extract_accent_region(voice)
        
        # Get user count for sorting
        user_count = voice.get('_user_count', 0)
        
        # Create voice entry in VBEE-like format but with elevenlabs_voice_id
        voice_entry = {
            "elevenlabs_voice_id": elevenlabs_voice_id,  # Original ElevenLabs voice_id for API calls
            "name": name,
            "gender": gender,
            "voice": "neural",  # ElevenLabs voices are neural
            "language_code": "vi-VN",
            "provider": "elevenlabs"
        }
        
        # Add region/accent info
        if region:
            voice_entry["accent"] = region
            
        # Add user count for reference
        voice_entry["user_count"] = user_count
        
        # Group by region and gender
        region_key = f"vi-VN-{region}" if region != 'northern' else "vi-VN-north"
        grouped_voices[region_key][gender].append(voice_entry)
    
    print(f"Grouped Vietnamese voices into {len(grouped_voices)} regions")
    
    # Create the new configuration structure
    new_config = dict(current_config)  # Keep existing entries
    
    # Create unified "vi" section (contains ALL Vietnamese voices from all regions)
    vi_section = {
        "male": [],
        "female": []
    }
    
    # Counter for voice_id numbering in unified section
    voice_counters = {"male": 1, "female": 1}
    
    # Process each Vietnamese region
    for region_key in sorted(grouped_voices.keys()):
        region_voices = grouped_voices[region_key]
        
        # Create individual regional section (e.g., vi-VN-north, vi-VN-south, etc.)
        region_section = {
            "male": [],
            "female": []
        }
        
        # Counter for voice_id numbering in region section  
        region_counters = {"male": 1, "female": 1}
        
        for gender in ['male', 'female']:
            if gender in region_voices:
                # Sort voices by user count (descending) then by name
                voices = sorted(region_voices[gender], 
                              key=lambda x: (-x.get('user_count', 0), x.get('name', '')))
                
                # Limit to reasonable number of voices per gender per region
                max_voices_per_gender = 15
                voices = voices[:max_voices_per_gender]
                
                for voice in voices:
                    # For unified "vi" section (contains ALL Vietnamese voices)
                    vi_voice = dict(voice)
                    vi_voice["voice_id"] = f"{gender.upper()}_{voice_counters[gender]}"  # Sequential ID for internal use
                    vi_section[gender].append(vi_voice)
                    voice_counters[gender] += 1
                    
                    # For individual regional section (e.g., vi-VN-north, vi-VN-south)
                    region_voice = dict(voice)
                    region_voice["voice_id"] = f"{gender.upper()}_{region_counters[gender]}"  # Sequential ID for internal use
                    region_section[gender].append(region_voice)
                    region_counters[gender] += 1
        
        # Add regional section to config
        new_config[region_key] = region_section
        
        print(f"Added {region_key}: {len(region_section['male'])} male, {len(region_section['female'])} female")
    
    # Add unified "vi" section (contains ALL Vietnamese regional voices)
    new_config["vi"] = vi_section
    print(f"Added unified 'vi' section: {len(vi_section['male'])} male, {len(vi_section['female'])} female")
    
    # Save the updated configuration
    if save_json_file('apps/ai/constants/voice_language_config_elevenlabs.json', new_config):
        print("Successfully updated ElevenLabs Vietnamese voice configuration!")
        print("Structure created:")
        print("- Generic 'vi' section with ALL Vietnamese voices from all regions")
        print("- Individual regional sections (vi-VN-north, vi-VN-south, vi-VN-central)")
        print("- voice_id: Sequential numbering for internal use (MALE_1, FEMALE_1, etc.)")
        print("- elevenlabs_voice_id: Original ElevenLabs voice_id for API calls")
        print("- user_count: Number of users for reference")
        return True
    else:
        print("Failed to save updated configuration")
        return False

if __name__ == "__main__":
    import os  # Import here to avoid issues with the find_latest_vietnamese_voice_file function
    success = process_elevenlabs_vietnamese_voices()
    sys.exit(0 if success else 1) 