#!/bin/bash

# A script to fetch ElevenLabs voices for a specific language.

# --- Configuration ---
# Path to the virtual environment activation script
VENV_PATH=".venv/bin/activate"
# Path to the Python script to execute
PYTHON_SCRIPT="scripts/get_elevenlabs_voices.py"

# --- Main Logic ---

# Check if language code argument is provided
if [ -z "$1" ]; then
  echo "Usage: $0 <language_code>"
  echo "e.g., $0 vi"
  exit 1
fi

LANGUAGE_CODE=$1

# Check if the virtual environment exists
if [ ! -f "$VENV_PATH" ]; then
    echo "Error: Virtual environment not found at $VENV_PATH"
    echo "Please ensure the virtual environment is set up correctly."
    exit 1
fi

# Activate the virtual environment
source "$VENV_PATH"

echo "Virtual environment activated."
echo "Fetching all free voices for language: '$LANGUAGE_CODE'..."

# Run the Python script with the language code only
python3 "$PYTHON_SCRIPT" "$LANGUAGE_CODE"

# Deactivate the virtual environment
deactivate

echo "Done." 