import os
import requests
import json
import argparse
from datetime import datetime
from dotenv import load_dotenv

def get_language_search_terms(language_code):
    """
    Generate appropriate search terms based on language code
    """
    language_mapping = {
        'vi': ['vietnamese', 'vietnam', 'tiếng việt', 'việt nam'],
        'ja': ['japanese', 'japan', '日本語', 'nihongo', 'japón'],
        'ko': ['korean', 'korea', '한국어', 'hangul'],
        'zh': ['chinese', 'china', '中文', 'mandarin', 'cantonese'],
        'es': ['spanish', 'español', 'castellano'],
        'fr': ['french', 'français', 'francais'],
        'de': ['german', 'deutsch', 'alemán'],
        'it': ['italian', 'italiano'],
        'pt': ['portuguese', 'português', 'portugues'],
        'ru': ['russian', 'русский', 'ruso'],
        'nl': ['dutch', 'nederlands', 'holandés'],
        'tr': ['turkish', 'türkçe', 'turco'],
        'pl': ['polish', 'polski', 'polaco'],
        'ar': ['arabic', 'العربية', 'árabe'],
        'hi': ['hindi', 'हिन्दी', 'hindustani'],
        'he': ['hebrew', 'עברית', 'israeli', 'israel'],
        'el': ['greek', 'ελληνικά', 'ελληνική', 'griego'],
        'th': ['thai', 'ไทย', 'tailandés'],
        'id': ['indonesian', 'bahasa indonesia', 'indonesio'],
        'ms': ['malay', 'bahasa melayu', 'malayo'],
        'tl': ['filipino', 'tagalog', 'pilipino'],
        'en': ['english', 'inglés']
    }
    
    return language_mapping.get(language_code.lower(), [language_code])

def get_language_locale_variants(language_code):
    """
    Generate appropriate locale variants for API filtering
    """
    locale_mapping = {
        'vi': ['vi-VN', 'vi'],
        'ja': ['ja-JP', 'ja'],
        'ko': ['ko-KR', 'ko'],
        'zh': ['zh-CN', 'zh-TW', 'zh-HK', 'zh'],
        'es': ['es-ES', 'es-MX', 'es-AR', 'es'],
        'fr': ['fr-FR', 'fr-CA', 'fr'],
        'de': ['de-DE', 'de-AT', 'de'],
        'it': ['it-IT', 'it'],
        'pt': ['pt-BR', 'pt-PT', 'pt'],
        'ru': ['ru-RU', 'ru'],
        'nl': ['nl-NL', 'nl-BE', 'nl'],
        'tr': ['tr-TR', 'tr'],
        'pl': ['pl-PL', 'pl'],
        'ar': ['ar-SA', 'ar-EG', 'ar'],
        'hi': ['hi-IN', 'hi'],
        'he': ['he-IL', 'he'],
        'el': ['el-GR', 'el'],
        'th': ['th-TH', 'th'],
        'id': ['id-ID', 'id'],
        'ms': ['ms-MY', 'ms'],
        'tl': ['tl-PH', 'fil-PH', 'tl'],
        'en': ['en-US', 'en-GB', 'en-AU', 'en']
    }
    
    return locale_mapping.get(language_code.lower(), [language_code])

def fetch_voices_from_endpoint(url, headers, language_code, endpoint_name):
    """
    Fetch voices from a specific endpoint with proper pagination handling using correct API parameters
    """
    endpoint_voices = []
    page = 0  # Start from page 0 as per API docs
    page_token = None  # For /v1/voices pagination
    working_params = None  # Track which parameters work for this endpoint
    
    # Get language-specific search terms and locales
    search_terms = get_language_search_terms(language_code)
    locale_variants = get_language_locale_variants(language_code)
    primary_search_term = search_terms[0]  # Use the first (most common) term
    primary_locale = locale_variants[0]  # Use the first (most common) locale
    
    
    while True:
        # Define parameter sets based on endpoint and official API documentation
        if "/v1/voices" in url:
            # Main voice library - uses page_token for pagination
            if page == 0:
                # First page parameter sets to try
                param_sets = [
                    {
                        "page_size": 100,
                        "type": "community",  # Community voices (user-generated)
                        "search": primary_search_term  # Search for target language
                    },
                    {
                        "page_size": 100,
                        "type": "non-default",  # All non-default voices (personal + community)
                        "search": primary_search_term
                    },
                    {
                        "page_size": 100,
                        "category": "cloned",  # Cloned voices might have target language
                        "search": primary_search_term
                    },
                    {
                        "page_size": 100,
                        "search": primary_search_term  # Just search term
                    },
                    {
                        "page_size": 100  # No filters - get all voices
                    }
                ]
            else:
                # Subsequent pages - use page_token if we have one
                if page_token and working_params:
                    working_params["page_token"] = page_token
                    param_sets = [working_params]
                else:
                    # No page token available, can't continue
                    break
                    
        elif "/v1/shared-voices" in url:
            # Shared voices library - uses page number for pagination
            if page == 0:
                # First page parameter sets to try
                param_sets = [
                    {
                        "page_size": 100,
                        "language": language_code,  # Target language filter
                        "include_custom_rates": False,  # Exclude voices with custom rates (paid)
                        "page": page
                    },
                    {
                        "page_size": 100,
                        "locale": primary_locale,  # Target locale
                        "include_custom_rates": False,
                        "page": page
                    },
                    {
                        "page_size": 100,
                        "search": primary_search_term,  # Search for target language
                        "include_custom_rates": False,
                        "page": page
                    },
                    {
                        "page_size": 100,
                        "include_custom_rates": False,  # Just exclude paid voices
                        "page": page
                    }
                ]
            else:
                # Subsequent pages with working parameters
                if working_params:
                    working_params["page"] = page
                    param_sets = [working_params]
                else:
                    # Fallback parameters for subsequent pages
                    param_sets = [{
                        "page_size": 100,
                        "language": language_code,
                        "include_custom_rates": False,
                        "page": page
                    }]
        else:
            # Unknown endpoint - use generic parameters
            param_sets = [{"page_size": 100}]
        
        success = False
        current_page_voices = []
        
        for params in param_sets:
            try:
                response = requests.get(url, headers=headers, params=params)
                
                if response.status_code == 200:
                    data = response.json()
                    
                    # Remember working parameters for subsequent pages
                    if page == 0:
                        working_params = params.copy()
                    
                    # Extract voices and pagination info from different response formats
                    voices = []
                    pagination_info = {}
                    
                    if isinstance(data, list):
                        voices = data
                    elif isinstance(data, dict):
                        voices = data.get('voices', []) or data.get('results', []) or data.get('data', [])
                        
                        # Extract pagination information based on endpoint
                        if "/v1/voices" in url:
                            pagination_info = {
                                'has_more': data.get('has_more', False),
                                'next_page_token': data.get('next_page_token'),
                                'total_count': data.get('total_count'),
                                'current_page': page,
                                'per_page': len(voices)
                            }
                            # Store next page token for subsequent requests
                            page_token = data.get('next_page_token')
                        elif "/v1/shared-voices" in url:
                            pagination_info = {
                                'has_more': data.get('has_more', len(voices) >= params.get('page_size', 30)),
                                'total_count': data.get('total_count'),
                                'current_page': page,
                                'per_page': params.get('page_size', 30)
                            }
                    
                    if voices:
                        
                        # Sample first voice to understand structure (only on first page)
                        if page == 0 and len(voices) > 0:
                            sample = voices[0]
                            if 'labels' in sample and sample['labels']:
                                print(f"  Sample labels: {sample['labels']}")
                            if 'category' in sample:
                                print(f"  Sample category: {sample['category']}")
                            if 'language' in sample:
                                print(f"  Sample language: {sample['language']}")
                        
                        # CLIENT-SIDE FILTERING - filter by language and exclude paid voices (no user count filtering)
                        filtered_voices = []
                        for voice in voices:
                            # STRICT LANGUAGE MATCHING - Only check primary language field, ignore verified_languages
                            lang_match = False
                            
                            # Only check the primary language field directly
                            voice_language = voice.get('language', '').lower()
                            if voice_language == language_code.lower() or voice_language in [loc.lower() for loc in locale_variants]:
                                lang_match = True
                            
                            if not lang_match:
                                continue
                            
                            # Calculate user count from various fields
                            sharing_info = voice.get('sharing', {})
                            user_count = max(
                                voice.get('liked_by_count', 0),
                                voice.get('cloned_by_count', 0),
                                voice.get('usage_count', 0),
                                sharing_info.get('liked_by_count', 0),
                                sharing_info.get('cloned_by_count', 0),
                                sharing_info.get('usage_count', 0)
                            )
                            
                            # EXCLUDE PAID VOICES - filter out voices that cost extra
                            is_free = True
                            
                            # Check if voice has custom rates (already filtered server-side for shared-voices)
                            if voice.get('has_custom_rates', False):
                                print(f"    Excluding voice with custom rates: {voice.get('name', 'Unknown')}")
                                continue
                            
                            # Check if voice has a sharing rate (cost)
                            sharing_rate = sharing_info.get('rate', 0) if sharing_info else 0
                            if sharing_rate and sharing_rate > 0:
                                is_free = False
                                print(f"    Excluding paid voice: {voice.get('name', 'Unknown')} (rate: {sharing_rate})")
                                continue
                            
                            # Check available_for_tiers - if only for premium tiers, might be paid
                            available_tiers = voice.get('available_for_tiers', [])
                            if available_tiers and isinstance(available_tiers, list):
                                # If only available for creator/enterprise and not free users
                                if 'creator' in available_tiers or 'enterprise' in available_tiers:
                                    if sharing_info and not sharing_info.get('free_users_allowed', True):
                                        print(f"    Excluding premium-only voice: {voice.get('name', 'Unknown')}")
                                        continue
                            
                            # Add source information and user count for reporting
                            voice['_source'] = endpoint_name
                            voice['_user_count'] = user_count
                            filtered_voices.append(voice)
                            print(f"    ✓ Added voice: {voice.get('name', 'Unknown')} (users: {user_count}, free: {is_free})")
                        
                        current_page_voices = filtered_voices
                        endpoint_voices.extend(filtered_voices)
                        print(f"  → Added {len(filtered_voices)} matching {language_code.upper()} voices from page {page}")
                        success = True
                        
                        # Store pagination info for decision making
                        has_more_pages = False
                        
                        # Method 1: Check explicit pagination indicators
                        if pagination_info.get('has_more'):
                            has_more_pages = True
                        elif pagination_info.get('next_page_token'):
                            has_more_pages = True
                        # Method 2: If we got a full page of results, assume there might be more
                        elif len(voices) >= params.get('page_size', 30):
                            has_more_pages = True
                        # Method 3: If total_count is available, check if we've reached it
                        elif pagination_info.get('total_count'):
                            total_fetched = page * pagination_info.get('per_page', len(voices)) + len(voices)
                            if total_fetched < pagination_info['total_count']:
                                has_more_pages = True
                        
                        # Store pagination decision for the outer loop
                        success = {'continue_pagination': has_more_pages}
                        break
                        
                elif response.status_code == 404:
                    print(f"  ✗ 404 - Endpoint not found")
                    break
                else:
                    print(f"  ✗ Status {response.status_code}: {response.text[:200]}")
                    
            except requests.exceptions.RequestException as e:
                print(f"  ✗ Request error: {e}")
                continue
            except json.JSONDecodeError as e:
                print(f"  ✗ JSON decode error: {e}")
                continue
        
        # Handle pagination decision
        if not success:
            print(f"  No more results from {endpoint_name}")
            break
        elif isinstance(success, dict) and not success.get('continue_pagination', False):
            print(f"  End of pagination for {endpoint_name} (no more pages indicated)")
            break
        elif not current_page_voices and page > 0:  # No voices found on this page (but allow empty first page)
            print(f"  End of pagination for {endpoint_name} (empty page)")
            break
            
        page += 1
        if page > 50:  # Safety limit for large datasets
            print(f"  Hit pagination safety limit for {endpoint_name}")
            break
    
    print(f"=== Total from {endpoint_name}: {len(endpoint_voices)} voices ===")
    return endpoint_voices

def get_all_shared_voices_by_language(language_code: str):
    """
    Fetches all free voices for the specified language from both main library and community library from ElevenLabs,
    combining all results without user count filtering.
    Excludes voices that cost extra (paid voices).
    """
    dotenv_path = os.path.join(os.path.dirname(__file__), '..', '.env')
    load_dotenv(dotenv_path=dotenv_path)
    
    api_key = os.getenv("ELEVENLABS_API_KEY")
    if not api_key:
        print("Error: ELEVENLABS_API_KEY not found.")
        return

    headers = {"Accept": "application/json", "xi-api-key": api_key}
    
    print(f"🔍 Searching for '{language_code}' voices (all free voices)")
    print("=" * 80)
    
    all_voices = []
    
    # Define endpoints to search based on API documentation
    endpoints = [
        ("https://api.elevenlabs.io/v1/voices", "Main Voice Library"),
        ("https://api.elevenlabs.io/v1/shared-voices", "Community Voice Library")
    ]
    
    # Search each endpoint
    for url, name in endpoints:
        endpoint_voices = fetch_voices_from_endpoint(url, headers, language_code, name)
        all_voices.extend(endpoint_voices)
    
    if not all_voices:
        print(f"\n❌ No free {language_code.upper()} voices found")
        print("\nTroubleshooting suggestions:")
        print("1. Check if your API key has access to the voice library")
        print("2. Ensure the language is supported by ElevenLabs models")
        return

    # Remove duplicates and sort by user count
    unique_voices = {}
    for voice in all_voices:
        voice_id = voice.get('voice_id')
        if voice_id not in unique_voices or voice.get('_user_count', 0) > unique_voices[voice_id].get('_user_count', 0):
            unique_voices[voice_id] = voice
    
    all_voices = list(unique_voices.values())
    all_voices.sort(key=lambda x: x.get('_user_count', 0), reverse=True)
    
    if all_voices:
        print(f"\n✅ SUCCESS! Found {len(all_voices)} unique free {language_code.upper()} voices:")
        
        # Show top voices by user count
        print(f"\nTop voices by user count:")
        for i, voice in enumerate(all_voices[:5], 1):
            print(f"  {i}. {voice.get('name', 'Unknown')} - {voice.get('_user_count', 0)} users")
        
        # Group by source for reporting
        source_counts = {}
        for voice in all_voices:
            source = voice.get('_source', 'Unknown')
            source_counts[source] = source_counts.get(source, 0) + 1
        
        for source, count in source_counts.items():
            print(f"  📚 {source}: {count} voices")
    
    # Generate timestamp
    from datetime import datetime
    timestamp = datetime.now().strftime("%Y%m%d")
    output_filename = f"scripts/voices/{language_code}-all-{timestamp}.json"
    
    # Save to file
    with open(output_filename, 'w', encoding='utf-8') as f:
        json.dump(all_voices, f, indent=2, ensure_ascii=False)
    
    print(f"\n💾 Output saved to: {os.path.abspath(output_filename)}")
    
    # Show sample voices
    if all_voices:
        print(f"\n📋 Sample {language_code.upper()} voices found:")
        for source, count in source_counts.items():
            source_voices = [v for v in all_voices if v.get('_source') == source]
            if source_voices:
                sample_voice = source_voices[0]
                print(f"  {source}:")
                print(f"    Name: {sample_voice.get('name', 'Unknown')}")
                print(f"    Users: {sample_voice.get('_user_count', 0)}")
                print(f"    Voice ID: {sample_voice.get('voice_id', 'Unknown')}")
                if 'verified_languages' in sample_voice:
                    print(f"    Verified Languages: {sample_voice.get('verified_languages', [])}")
                if 'language' in sample_voice:
                    print(f"    Language: {sample_voice.get('language', 'Unknown')}")
    
    print("Done.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Fetch all free voices for a specific language from both main and community libraries.")
    parser.add_argument("language", help="The language code to filter voices by (e.g., 'vi', 'en').")
    args = parser.parse_args()
    
    get_all_shared_voices_by_language(args.language) 