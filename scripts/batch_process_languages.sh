#!/bin/bash

# batch_process_languages.sh
# Script to batch process multiple languages for ElevenLabs voice configuration
# Usage: ./batch_process_languages.sh
# Languages are configured in the LANGUAGE_CODES array below

set -e  # Exit on any error

# LANGUAGE CONFIGURATION ARRAY
# Language codes to process - selects highest user count voice per region
LANGUAGE_CODES=("en" "zh" "vi" "fr" "es" "ja" "ko" "ar" "it" "id")
# Languages: English, Chinese, Vietnamese, French, Spanish, Japanese, Korean, Arabic, Italian, Indonesian
# Each language will get the voice with highest user count per region/gender

# Color codes for output formatting
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    local color=$1
    local message=$2
    echo -e "${color}${message}${NC}"
}

# Function to print usage
print_usage() {
    echo "Usage: $0"
    echo ""
    echo "This script processes all configured languages automatically."
    echo "Languages are configured in the LANGUAGE_CODES array within the script."
    echo ""
    echo "Currently configured languages:"
    for lang_code in "${LANGUAGE_CODES[@]}"; do
        local lang_name=$(get_language_name $lang_code)
        echo "  $lang_code - $lang_name (selects highest user count voice per region)"
    done
    echo ""
    echo "To modify languages, edit the LANGUAGE_CODES array in this script."
}



# Function to get language name for display
get_language_name() {
    local lang=$1
    case $lang in
        en) echo "English" ;;
        zh) echo "Chinese" ;;
        vi) echo "Vietnamese" ;;
        fr) echo "French" ;;
        es) echo "Spanish" ;;
        ja) echo "Japanese" ;;
        ko) echo "Korean" ;;
        ar) echo "Arabic" ;;
        it) echo "Italian" ;;
        id) echo "Indonesian" ;;
        pt) echo "Portuguese" ;;
        ru) echo "Russian" ;;
        nl) echo "Dutch" ;;
        tr) echo "Turkish" ;;
        pl) echo "Polish" ;;
        *) echo "Unknown ($lang)" ;;
    esac
}

# Function to process a single language
process_language() {
    local lang_code=$1
    local lang_name=$(get_language_name $lang_code)
    
    print_status $BLUE "📋 Processing $lang_name ($lang_code) - selecting highest user count voices"
    echo "========================================================================"
    
    # Step 1: Fetch voices
    print_status $YELLOW "🔍 Step 1/2: Fetching all free $lang_name voices..."
    if ./scripts/fetch_voices.sh "$lang_code"; then
        print_status $GREEN "✅ Successfully fetched $lang_name voices"
    else
        print_status $RED "❌ Failed to fetch $lang_name voices"
        return 1
    fi
    
    # Step 2: Process and add to configuration
    print_status $YELLOW "⚙️  Step 2/2: Processing and selecting top $lang_name voices for configuration..."
    if python3 scripts/process_elevenlabs_voices.py "$lang_code"; then
        print_status $GREEN "✅ Successfully processed and added top $lang_name voices to configuration"
    else
        print_status $RED "❌ Failed to process $lang_name voices"
        return 1
    fi
    
    print_status $GREEN "🎉 Completed processing $lang_name ($lang_code)"
    echo ""
}

# Main script execution
main() {
    print_status $BLUE "🚀 ElevenLabs Voice Configuration Batch Processor"
    echo "========================================================================"
    
    # Check if --help or -h argument is provided
    if [ $# -gt 0 ] && { [ "$1" = "--help" ] || [ "$1" = "-h" ]; }; then
        print_usage
        exit 0
    fi
    
    # Check if scripts exist
    if [ ! -f "scripts/fetch_voices.sh" ]; then
        print_status $RED "❌ Error: scripts/fetch_voices.sh not found"
        exit 1
    fi
    
    if [ ! -f "scripts/process_elevenlabs_voices.py" ]; then
        print_status $RED "❌ Error: scripts/process_elevenlabs_voices.py not found"
        exit 1
    fi
    
    # Make fetch script executable
    chmod +x scripts/fetch_voices.sh
    
    # Check if there are any languages configured
    if [ ${#LANGUAGE_CODES[@]} -eq 0 ]; then
        print_status $RED "❌ Error: No languages configured in LANGUAGE_CODES array"
        exit 1
    fi
    
    # Display processing plan
    print_status $YELLOW "📋 Processing Plan:"
    for i in "${!LANGUAGE_CODES[@]}"; do
        local lang_code=${LANGUAGE_CODES[$i]}
        local lang_name=$(get_language_name $lang_code)
        echo "  $((i+1)). $lang_name ($lang_code) - select highest user count voice per region/gender"
    done
    echo ""
    
    # Process each language
    local success_count=0
    local total_count=${#LANGUAGE_CODES[@]}
    
    for i in "${!LANGUAGE_CODES[@]}"; do
        local lang_code=${LANGUAGE_CODES[$i]}
        
        print_status $BLUE "Processing language $((i+1))/$total_count..."
        
        if process_language "$lang_code"; then
            ((success_count++))
        else
            print_status $RED "⚠️  Failed to process $lang_code, continuing with next language..."
        fi
        
        # Add separator between languages (except after last one)
        if [ $((i+1)) -lt $total_count ]; then
            echo ""
            echo "────────────────────────────────────────────────────────────────────────"
            echo ""
        fi
    done
    
    # Final summary
    echo ""
    echo "========================================================================"
    print_status $BLUE "📊 FINAL SUMMARY"
    echo "========================================================================"
    print_status $GREEN "✅ Successfully processed: $success_count/$total_count languages"
    
    if [ $success_count -lt $total_count ]; then
        local failed_count=$((total_count - success_count))
        print_status $YELLOW "⚠️  Failed to process: $failed_count languages"
    fi
    
    if [ $success_count -eq $total_count ]; then
        print_status $GREEN "🎉 All languages processed successfully!"
        print_status $BLUE "📝 ElevenLabs configuration has been updated in apps/ai/constants/voice_language_config_elevenlabs.json"
        print_status $BLUE "🎯 Each language now has the HIGHEST user count voice selected per region/gender combination"
    else
        print_status $YELLOW "⚠️  Some languages failed to process. Check the output above for details."
    fi
}

# Run main function with all arguments
main "$@" 