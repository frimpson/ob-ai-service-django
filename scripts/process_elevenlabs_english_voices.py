#!/usr/bin/env python3
"""
Process ElevenLabs English Voices Configuration

This script processes English voices from the ElevenLabs API data and updates 
the voice_language_config_elevenlabs.json file to match the GTTS structure.

It creates:
1. A generic "en" section containing ALL English voices from all regions
2. Individual regional sections (en-US, en-GB, en-AU, etc.) for each locale

This script is specifically designed for English voices only.
"""

import json
import sys
from collections import defaultdict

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

def process_elevenlabs_english_voices():
    """
    Process ElevenLabs English voices data and update configuration
    
    Creates both:
    - A generic "en" section with ALL English voices from all regions
    - Individual regional sections (en-US, en-GB, en-AU, etc.)
    """
    
    # Load the English voices data
    voices_data = load_json_file('scripts/voices/en-20250729.json')
    if not voices_data:
        print("Failed to load English voices data")
        return False
    
    # Load current ElevenLabs config
    current_config = load_json_file('apps/ai/constants/voice_language_config_elevenlabs.json')
    if not current_config:
        print("Failed to load current ElevenLabs config")
        return False
    
    print(f"Processing {len(voices_data)} English voices...")
    
    # Group voices by locale and gender
    grouped_voices = defaultdict(lambda: defaultdict(list))
    
    # Process each voice
    for voice in voices_data:
        if not isinstance(voice, dict):
            continue
            
        elevenlabs_voice_id = voice.get('voice_id')  # The actual ElevenLabs voice_id
        name = voice.get('name')
        gender = voice.get('gender', '').lower().strip()
        locale = voice.get('locale')
        accent = voice.get('accent')
        
        # Skip invalid entries
        if not elevenlabs_voice_id or not name or not gender or not locale:
            continue
            
        # Normalize gender
        if gender == '':
            gender = 'neutral'
        elif gender not in ['male', 'female', 'neutral']:
            continue
            
        # Only process English locales (this script is English-specific)
        if not locale.startswith('en-'):
            continue
            
        # Create voice entry in GTTS-like format
        voice_entry = {
            "elevenlabs_voice_id": elevenlabs_voice_id,  # Original ElevenLabs voice_id for API calls
            "name": name,
            "gender": gender,
            "provider": "ELEVENLABS"
        }
        
        # Add accent if available
        if accent:
            voice_entry["accent"] = accent
            
        # Add language_code (same as locale)
        voice_entry["language_code"] = locale
        
        # Group by locale and gender
        grouped_voices[locale][gender].append(voice_entry)
    
    print(f"Grouped voices into {len(grouped_voices)} English locales")
    
    # Create the new configuration structure
    new_config = dict(current_config)  # Keep existing non-English entries
    
    # Create unified "en" section (contains ALL English voices from all regions)
    en_section = {
        "male": [],
        "female": [],
        "neutral": []
    }
    
    # Counter for voice_id numbering in unified section
    voice_counters = {"male": 1, "female": 1, "neutral": 1}
    
    # Process each English locale
    for locale in sorted(grouped_voices.keys()):
        locale_voices = grouped_voices[locale]
        
        # Create individual regional section (e.g., en-US, en-GB, etc.)
        locale_section = {
            "male": [],
            "female": [],
            "neutral": []
        }
        
        # Counter for voice_id numbering in locale section  
        locale_counters = {"male": 1, "female": 1, "neutral": 1}
        
        for gender in ['male', 'female', 'neutral']:
            if gender in locale_voices:
                # Sort voices by name for consistency
                voices = sorted(locale_voices[gender], key=lambda x: x['name'])
                
                # Limit to reasonable number of voices per gender per locale
                max_voices_per_gender = 20
                voices = voices[:max_voices_per_gender]
                
                for voice in voices:
                    # For unified "en" section (contains ALL English voices)
                    en_voice = dict(voice)
                    en_voice["voice_id"] = f"{gender.upper()}_{voice_counters[gender]}"  # Sequential ID for internal use
                    en_section[gender].append(en_voice)
                    voice_counters[gender] += 1
                    
                    # For individual regional section (e.g., en-US, en-GB)
                    locale_voice = dict(voice)
                    locale_voice["voice_id"] = f"{gender.upper()}_{locale_counters[gender]}"  # Sequential ID for internal use
                    locale_section[gender].append(locale_voice)
                    locale_counters[gender] += 1
        
        # Add regional section to config
        new_config[locale] = locale_section
        
        print(f"Added {locale}: {len(locale_section['male'])} male, {len(locale_section['female'])} female, {len(locale_section['neutral'])} neutral")
    
    # Add unified "en" section (contains ALL English regional voices)
    new_config["en"] = en_section
    print(f"Added unified 'en' section: {len(en_section['male'])} male, {len(en_section['female'])} female, {len(en_section['neutral'])} neutral")
    
    # Save the updated configuration
    if save_json_file('apps/ai/constants/voice_language_config_elevenlabs.json', new_config):
        print("Successfully updated ElevenLabs English voice configuration!")
        print("Structure created:")
        print("- Generic 'en' section with ALL English voices from all regions")
        print("- Individual regional sections (en-US, en-GB, en-AU, etc.)")
        print("- voice_id: Sequential numbering for internal use (MALE_1, FEMALE_1, etc.)")
        print("- elevenlabs_voice_id: Original ElevenLabs voice_id for API calls")
        return True
    else:
        print("Failed to save updated configuration")
        return False

if __name__ == "__main__":
    success = process_elevenlabs_english_voices()
    sys.exit(0 if success else 1) 