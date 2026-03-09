import os
import django
import sys

# Add project root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "root.settings")
django.setup()


from apps.ai.services.groq_transcription_services import GroqTranscriptionServices
from apps.ai.api.dtos.transcribe_audio_dto import TranscribeAudioDto, TranscriptionModel
from apps.ai.services.openai_voice_services import OpenAIVoiceServices
from apps.ai.api.dtos.openai_generate_voice_dto import OpenAIGenerateVoiceDto, OpenAIVoiceOption, OpenAIVoiceModel, OpenAIVoiceResponseFormat

def test_transcription():
    audio_file_path = "scripts/test_audio.mp3"
    
    # 1. Generate Audio file if it doesn't exist or just always generate to be sure
    print("Generating test audio file using OpenAI...")
    try:
        tts_service = OpenAIVoiceServices()
        tts_dto = OpenAIGenerateVoiceDto(
            input="Hello, this is a test for Groq Speech to Text service.",
            option=OpenAIVoiceOption.ALLOY,
            model=OpenAIVoiceModel.TTS1,
            response_format=OpenAIVoiceResponseFormat.MP3,
            speed=1
        )
        audio_content = tts_service.generate_voice(tts_dto)
        
        with open(audio_file_path, "wb") as f:
            f.write(audio_content)
        print(f"Audio file generated at: {audio_file_path}")
        
    except Exception as e:
        print(f"Failed to generate audio: {e}")
        return

    # 2. Transcribe Audio
    print(f"Testing transcription with file: {audio_file_path}")
    
    stt_service = GroqTranscriptionServices()
    
    stt_dto = TranscribeAudioDto(
        file_path=audio_file_path,
        model=TranscriptionModel.WHISPER_LARGE_V3
    )

    try:
        result = stt_service.transcribe_audio(stt_dto)
        print("Transcription Result:")
        print(result)
    except Exception as e:
        print(f"Transcription failed: {e}")

if __name__ == "__main__":
    test_transcription()
