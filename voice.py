"""
Voice Processing Module for LawGyan AI
Handles Speech-to-Text and Text-to-Speech functionality
"""

import speech_recognition as sr
from pydub import AudioSegment
from pydub.playback import play
import os
import json
from gtts import gTTS
import io

class VoiceProcessor:
    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.languages = {
            'en': 'en-US',
            'hi': 'hi-IN',
            'ta': 'ta-IN',
            'te': 'te-IN',
            'ka': 'ka-IN',
            'ml': 'ml-IN',
            'pa': 'pa-IN',
            'gu': 'gu-IN'
        }
        
    def speech_to_text(self, audio_file_path, language='en'):
        """
        Convert speech audio to text
        
        Args:
            audio_file_path (str): Path to audio file
            language (str): Language code (en, hi, ta, etc.)
            
        Returns:
            str: Recognized text
        """
        try:
            # Validate audio file exists and is readable
            if not os.path.exists(audio_file_path):
                return "Audio file not found."
            
            if not os.path.isfile(audio_file_path):
                return "Invalid audio file path."
            
            # Check file is not empty
            if os.path.getsize(audio_file_path) == 0:
                return "Audio file is empty."
            
            with sr.AudioFile(audio_file_path) as source:
                audio = self.recognizer.record(source)
            
            # Use Google Speech Recognition
            lang_code = self.languages.get(language, 'en-US')
            text = self.recognizer.recognize_google(audio, language=lang_code)
            return text
            
        except sr.UnknownValueError:
            return "Sorry, I could not understand the audio. Please speak clearly."
        except sr.RequestError as e:
            return f"Error connecting to speech recognition service: {str(e)}"
        except FileNotFoundError:
            return "Audio file not found."
        except Exception as e:
            return f"Error processing audio: {str(e)}"

    def text_to_speech(self, text, language='en', output_file=None):
        """
        Convert text to speech
        
        Args:
            text (str): Text to convert to speech
            language (str): Language code
            output_file (str): Optional output file path
            
        Returns:
            bytes or file path: Audio data
        """
        try:
            lang_code = language  # gTTS uses language codes like 'en', 'hi', 'ta'
            tts = gTTS(text=text, lang=lang_code, slow=False)
            
            if output_file:
                tts.save(output_file)
                return output_file
            else:
                # Return as BytesIO object
                audio_buffer = io.BytesIO()
                tts.write_to_fp(audio_buffer)
                audio_buffer.seek(0)
                return audio_buffer
                
        except Exception as e:
            return f"Error converting text to speech: {str(e)}"

    def get_supported_languages(self):
        """Get list of supported languages"""
        return {
            'en': 'English',
            'hi': 'Hindi',
            'ta': 'Tamil',
            'te': 'Telugu',
            'ka': 'Kannada',
            'ml': 'Malayalam',
            'pa': 'Punjabi',
            'gu': 'Gujarati'
        }

    def record_from_microphone(self, language='en', timeout=10):
        """
        Record speech from microphone and convert to text
        
        Args:
            language (str): Language code
            timeout (int): Recording timeout in seconds
            
        Returns:
            str: Recognized text
        """
        try:
            with sr.Microphone() as source:
                print("Listening...")
                audio = self.recognizer.listen(source, timeout=timeout)
            
            lang_code = self.languages.get(language, 'en-US')
            text = self.recognizer.recognize_google(audio, language=lang_code)
            return text
            
        except sr.UnknownValueError:
            return "Could not understand audio. Please try again."
        except sr.RequestError as e:
            return f"Microphone error: {str(e)}"
        except Exception as e:
            return f"Recording error: {str(e)}"


# Initialize voice processor
voice_processor = VoiceProcessor()
