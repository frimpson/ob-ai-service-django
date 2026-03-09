from typing import Optional
from pydantic import BaseModel, Field
from enum import Enum

class TranscriptionModel(Enum):
    WHISPER_LARGE_V3 = "whisper-large-v3"
    WHISPER_LARGE_V3_TURBO = "whisper-large-v3-turbo"

class TranscriptionResponseFormat(Enum):
    JSON = "json"
    TEXT = "text"
    VERBOSE_JSON = "verbose_json"

class TranscribeAudioDto(BaseModel):
    file_path: Optional[str] = Field(None, description="Absolute path to the audio file")
    file_content: Optional[bytes] = Field(None, description="Binary content of the audio file")
    model: TranscriptionModel = Field(TranscriptionModel.WHISPER_LARGE_V3, description="Model to use for transcription")
    prompt: Optional[str] = Field(None, description="Optional text to guide the model's style or continue a previous audio segment")
    response_format: TranscriptionResponseFormat = Field(TranscriptionResponseFormat.VERBOSE_JSON, description="Format of the transcript output")
    language: Optional[str] = Field(None, description="The language of the input audio. Supplying the input language in ISO-639-1 format will improve accuracy and latency.")
    temperature: Optional[float] = Field(None, description="The sampling temperature, between 0 and 1.")

