import requests
import json
import time
import os

from apps.ai.utils.debug_utils import DebugUtils


class VbeeConnect:
    """
    A class for converting text to speech using the Vbee.vn Vietnamese TTS API.
    Retrieves API credentials from environment variables only.
    """
    
    @staticmethod
    def text_to_speech(text, voice_id="hn_female_ngochuyen_full_48k-fhg", speed=1.0,
                      audio_type="mp3", bitrate=128, timeout=120):
        
        """

            
        Returns:
            bytes: Binary audio data if successful, None otherwise
        """
        # Get credentials from environment variables
        api_key = os.getenv("VBEE_API_KEY")
        app_id = os.getenv("VBEE_APP_ID")
        api_url = os.getenv("VBEE_TTS_API_URL") or "https://vbee.vn/api/v1/tts"
        
        if not api_key:
            raise ValueError("API key is required. Set VBEE_API_KEY environment variable.")
        if not app_id:
            raise ValueError("App ID is required. Set VBEE_APP_ID environment variable.")
        
        # Get audio URL
        audio_url = VbeeConnect._get_audio_url(text, voice_id, speed, audio_type, bitrate, 
                                          timeout, api_key, app_id, api_url)
        
        if not audio_url:
            return None
            
        # Download and return the binary content
        return VbeeConnect._download_audio_content(audio_url)
    
    @staticmethod
    def _get_audio_url(text, voice_id, speed, audio_type, bitrate, timeout, api_key, app_id, api_url):
        """
        Get the URL for the generated audio
        """
        # Request headers
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        
        # Request payload
        payload = {
            "app_id": app_id,
            "response_type": "direct",  # Use direct for immediate response
            "callback_url": "https://immersio.io/callback123", #to receive the audio link, but for now, we will poll for completion
            "input_text": text,
            "voice_code": voice_id,
            "audio_type": audio_type,
            "speed_rate": str(speed),  # Documentation shows this as string
            "bitrate": bitrate
        }
        
        DebugUtils.logger.debug(f"VbeeConnect Requesting with payload: {payload}")
        
        # Send the TTS generation request
        try:
            response = requests.post(api_url, headers=headers, json=payload)
            
            if response.status_code != 200:
                return None
                
        except Exception as e:
            DebugUtils.logger.error(f"VbeeConnect Request exception: {str(e)}")
            return None
            
        # Parse the response
        result = response.json()
        
        # Check if API call was successful
        if result.get("status") != 1:
            return None
            
        # Handle immediate response or polling
        if "result" in result and "audio_link" in result["result"]:
            # If the audio_link is immediately available
            return result["result"]["audio_link"]
        elif "result" in result and result["result"].get("status") == "IN_PROGRESS":
            # Need to poll for completion
            request_id = result["result"].get("request_id")
            return VbeeConnect._poll_for_audio(request_id, headers, timeout, text)
        else:
            DebugUtils.logger.error("Unexpected response format")
            DebugUtils.logger.debug(result)
            return None
    
    @staticmethod
    def _poll_for_audio(request_id, headers, timeout, text):
        """
        Poll for audio completion
        """
        status_url = f"https://vbee.vn/api/v1/tts/{request_id}"
        delay = 5  # seconds between poll attempts
        max_attempts = timeout // delay
        
        for attempt in range(max_attempts):
            response = requests.get(status_url, headers=headers)
            
            if response.status_code != 200:
                time.sleep(delay)
                continue
                
            result = response.json()
            
            if result.get("status") != 1:
                DebugUtils.logger.error(f"API Error: {result.get('error_message', 'Unknown error')}")
                time.sleep(delay)
                continue
                
            # Check if processing is complete
            if "result" in result and result["result"].get("status") == "SUCCESS" and "audio_link" in result["result"]:
                return result["result"]["audio_link"]
                
            # Check if there was an error
            if "result" in result and result["result"].get("status") == "FAILURE":
                DebugUtils.logger.error(f"TTS generation failed!")
                return None
                
            # If still processing, wait and try again
            time.sleep(delay)
            
        return None
    
    @staticmethod
    def _download_audio_content(url):
        """
        Download the audio content as binary data
        
        Args:
            url (str): URL to the audio file
            
        Returns:
            bytes: Binary audio content if successful, None otherwise
        """
        try:
            response = requests.get(url)
            
            if response.status_code != 200:
                DebugUtils.logger.error(f"Error downloading audio: {response.status_code}")
                return None
                
            return response.content
            
        except Exception as e:
            DebugUtils.logger.error(f"Download exception: {str(e)}")
            return None


# Example usage
if __name__ == "__main__":
    # Using environment variables only
    audio_data = VbeeConnect.text_to_speech(
        text="Xin chào! Tôi rất vui được gặp bạn.",
        voice_id="sg_female_thaotrinh_full_48k-fhg"
    )
    
    if audio_data:
        # Save to file
        with open("output.mp3", "wb") as f:
            f.write(audio_data)
    else:
        print("Failed to generate audio")