#!/usr/bin/env python3
"""
Process ElevenLabs Voice Configuration for Multiple Languages

This script processes voices from the ElevenLabs API data and updates 
the voice_language_config_elevenlabs.json file to match the VBEE structure.

It creates voice entries with proper structure including elevenlabs_voice_id
for API calls and voice_id for internal use.

For each region/gender combination, it selects only the voice with the highest user count.

Usage:
    python3 process_elevenlabs_voices.py <language_code>
    
Examples:
    python3 process_elevenlabs_voices.py vi
    python3 process_elevenlabs_voices.py ja
"""

import json
import sys
import glob
import argparse
from collections import defaultdict
from datetime import datetime

def load_json_file(filepath):
    """Load JSON file safely"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"Error: File {filepath} not found")
        return None
    except json.JSONDecodeError as e:
        print(f"Error: Invalid JSON in {filepath}: {e}")
        return None

def get_language_regions(language_code):
    """Get regional variants for different languages"""
    language_regions = {
        'vi': {
            'regions': ['north', 'south', 'central'],
            'region_patterns': {
                'north': ['hanoi', 'hà nội', 'north', 'northern', 'bắc'],
                'south': ['ho chi minh', 'saigon', 'sài gòn', 'south', 'southern', 'nam'],
                'central': ['hue', 'huế', 'central', 'trung']
            },
            'default_region': 'north'
        },
        'ja': {
            'regions': ['standard', 'kansai', 'tohoku'],
            'region_patterns': {
                'standard': ['tokyo', 'standard', 'eastern', 'kantō', 'kanto'],
                'kansai': ['osaka', 'kyoto', 'kansai', 'western', 'kansai-ben'],
                'tohoku': ['tohoku', 'northern', 'sendai']
            },
            'default_region': 'standard'
        },
        'ko': {
            'regions': ['seoul', 'busan', 'jeju'],
            'region_patterns': {
                'seoul': ['seoul', 'standard', 'gyeonggi'],
                'busan': ['busan', 'southern', 'gyeongsang'],
                'jeju': ['jeju', 'island']
            },
            'default_region': 'seoul'
        },
        'zh': {
            'regions': ['mandarin', 'cantonese', 'taiwanese'],
            'region_patterns': {
                'mandarin': ['beijing', 'mandarin', 'putonghua', 'northern'],
                'cantonese': ['hongkong', 'guangzhou', 'cantonese', 'yue'],
                'taiwanese': ['taiwan', 'taiwanese', 'hokkien']
            },
            'default_region': 'mandarin'
        }
    }
    
    return language_regions.get(language_code.lower(), {
        'regions': ['standard'],
        'region_patterns': {'standard': ['standard', 'default']},
        'default_region': 'standard'
    })

def detect_voice_region(voice, language_code):
    """Detect voice region based on name, description, and accent"""
    lang_config = get_language_regions(language_code)
    region_patterns = lang_config['region_patterns']
    default_region = lang_config['default_region']
    
    # Get text fields to analyze
    text_fields = [
        voice.get('name', '').lower(),
        voice.get('description', '').lower(),
        voice.get('accent', '').lower(),
    ]
    combined_text = ' '.join(text_fields)
    
    # Check for region patterns
    for region, patterns in region_patterns.items():
        for pattern in patterns:
            if pattern.lower() in combined_text:
                return region
    
    return default_region

def detect_voice_gender(voice):
    """Detect voice gender from various fields"""
    # Check explicit gender field first
    gender = voice.get('gender', '').lower()
    if gender in ['male', 'female']:
        return gender
    
    # Check name patterns and descriptions
    text_fields = [
        voice.get('name', '').lower(),
        voice.get('description', '').lower()
    ]
    combined_text = ' '.join(text_fields)
    
    # Male indicators
    male_patterns = ['male', 'man', 'mr', 'boy', 'masculine', 'deep', 'baritone', 'bass']
    female_patterns = ['female', 'woman', 'ms', 'girl', 'feminine', 'soprano', 'alto']
    
    male_score = sum(1 for pattern in male_patterns if pattern in combined_text)
    female_score = sum(1 for pattern in female_patterns if pattern in combined_text)
    
    if male_score > female_score:
        return 'male'
    elif female_score > male_score:
        return 'female'
    
    # Default to male if unclear (following pattern from Vietnamese data)
    return 'male'

def get_language_code_full(language_code):
    """Get full language code for the language_code field"""
    language_mapping = {
        'vi': 'vi-VN',
        'ja': 'ja-JP', 
        'ko': 'ko-KR',
        'zh': 'zh-CN',
        'es': 'es-ES',
        'fr': 'fr-FR',
        'de': 'de-DE',
        'it': 'it-IT',
        'pt': 'pt-BR',
        'ru': 'ru-RU',
        'nl': 'nl-NL',
        'tr': 'tr-TR',
        'pl': 'pl-PL',
        'ar': 'ar-SA',
        'hi': 'hi-IN',
        'he': 'he-IL',
        'el': 'el-GR',
        'th': 'th-TH',
        'id': 'id-ID',
        'ms': 'ms-MY',
        'tl': 'tl-PH',
        'en': 'en-US'
    }
    
    return language_mapping.get(language_code.lower(), language_code.upper())

def process_voices_for_language(language_code):
    """Process voices for a specific language, selecting only the highest user count voice per region/gender"""
    
    # Find the latest voice file for this language
    pattern = f"scripts/voices/{language_code}-all-*.json"
    voice_files = glob.glob(pattern)
    
    if not voice_files:
        print(f"No voice files found for language '{language_code}' matching pattern: {pattern}")
        return False
    
    # Get the most recent file
    latest_file = max(voice_files, key=lambda x: x.split('-')[-1])
    print(f"Using latest {language_code.upper()} voice file: {latest_file}")
    
    # Load voice data
    voices_data = load_json_file(latest_file)
    if not voices_data:
        return False
    
    print(f"Processing {len(voices_data)} {language_code.upper()} voices...")
    
    # Group voices by region and gender
    lang_config = get_language_regions(language_code)
    regions = lang_config['regions']
    
    grouped_voices = {}
    for region in regions:
        grouped_voices[f"{language_code.upper()}-{region}"] = {
            'male': [],
            'female': []
        }
    
    # Also create unified section
    grouped_voices[language_code] = {
        'male': [],
        'female': []
    }
    
    # Process each voice
    for voice in voices_data:
        region = detect_voice_region(voice, language_code)
        gender = detect_voice_gender(voice)
        user_count = voice.get('_user_count', 0)
        
        # Create voice entry in VBEE format
        voice_entry = {
            "elevenlabs_voice_id": voice.get('voice_id', ''),
            "name": voice.get('name', 'Unknown'),
            "gender": gender,
            "voice": "neural",
            "language_code": get_language_code_full(language_code),
            "provider": "elevenlabs",
            "accent": region,
            "user_count": user_count,
            "voice_id": ""  # Will be set later with sequential numbering
        }
        
        # Add to regional section
        regional_key = f"{language_code.upper()}-{region}"
        if regional_key in grouped_voices:
            grouped_voices[regional_key][gender].append(voice_entry)
        
        # Add to unified section
        grouped_voices[language_code][gender].append(voice_entry)
    
    # Sort voices by user count (descending) and select only the top voice per region/gender
    for section_key in grouped_voices:
        for gender in ['male', 'female']:
            if grouped_voices[section_key][gender]:
                # Sort by user count (highest first)
                grouped_voices[section_key][gender].sort(
                    key=lambda x: x['user_count'], 
                    reverse=True
                )
                # Keep only the voice with highest user count
                top_voice = grouped_voices[section_key][gender][0]
                grouped_voices[section_key][gender] = [top_voice]
                print(f"Selected top {gender} voice for {section_key}: {top_voice['name']} ({top_voice['user_count']} users)")
    
    # Assign sequential voice IDs
    for section_key in grouped_voices:
        for gender in ['male', 'female']:
            for i, voice in enumerate(grouped_voices[section_key][gender], 1):
                voice['voice_id'] = f"{gender.upper()}_{i}"
    
    # Load existing configuration  
    config_file = "apps/ai/constants/voice_language_config_elevenlabs.json"
    config_data = load_json_file(config_file)
    if config_data is None:
        config_data = {}
    
    # Update configuration with new voices
    for section_key, voices in grouped_voices.items():
        if any(voices['male']) or any(voices['female']):
            # Convert regional keys to proper format
            if section_key.startswith(language_code.upper() + '-'):
                region = section_key.split('-', 1)[1]
                config_key = f"{get_language_code_full(language_code).lower()}-{region}"
            else:
                config_key = section_key
            
            config_data[config_key] = voices
            
            male_count = len(voices['male'])
            female_count = len(voices['female']) 
            print(f"Added {config_key}: {male_count} male, {female_count} female")
    
    # Save updated configuration
    with open(config_file, 'w', encoding='utf-8') as f:
        json.dump(config_data, f, indent=4, ensure_ascii=False)
    
    print(f"Successfully updated ElevenLabs {language_code.upper()} voice configuration!")
    print("Structure created:")
    print(f"- Generic '{language_code}' section with TOP {language_code.upper()} voices from all regions (1 per gender)")
    print(f"- Individual regional sections ({', '.join([f'{get_language_code_full(language_code).lower()}-{r}' for r in regions])})")
    print("- Each region/gender combination has only the HIGHEST user count voice")
    print("- voice_id: Sequential numbering for internal use (MALE_1, FEMALE_1, etc.)")
    print("- elevenlabs_voice_id: Original ElevenLabs voice_id for API calls")
    print("- user_count: Number of users for reference")
    
    return True

def main():
    parser = argparse.ArgumentParser(description='Process ElevenLabs voices for multiple languages - selects highest user count voice per region/gender')
    parser.add_argument('language_code', help='Language code (e.g., vi, ja, ko, zh)')
    
    args = parser.parse_args()
    
    success = process_voices_for_language(args.language_code)
    
    if not success:
        sys.exit(1)

if __name__ == "__main__":
    main() 