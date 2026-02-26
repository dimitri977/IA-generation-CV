"""
Speech-to-Text Service for voice input using Groq Whisper
"""
import os
import tempfile
from django.conf import settings

try:
    import speech_recognition as sr
    SR_AVAILABLE = True
except ImportError:
    SR_AVAILABLE = False

try:
    from groq import Groq
    GROQ_AVAILABLE = True
except ImportError:
    GROQ_AVAILABLE = False


class SpeechService:
    """Service for speech-to-text conversion using Groq"""
    
    def __init__(self):
        self.api_key = settings.GROQ_API_KEY
        self.whisper_model = settings.GROQ_MODEL_TRANSCRIPTION
        
        if SR_AVAILABLE:
            self.recognizer = sr.Recognizer()
        else:
            self.recognizer = None
        
        if GROQ_AVAILABLE and self.api_key:
            self.groq_client = Groq(api_key=self.api_key)
        else:
            self.groq_client = None
    
    def transcribe(self, audio_file, language='fr-FR'):
        """
        Transcribe audio file to text
        
        Args:
            audio_file: Audio file object
            language: Language code for recognition
        
        Returns:
            str: Transcribed text
        """
        if self.groq_client:
            try:
                return self._transcribe_groq_whisper(audio_file)
            except Exception as e:
                print(f"Groq Whisper Error: {e}")
        
        # Fallback to Google Speech Recognition
        if self.recognizer:
            try:
                return self._transcribe_google(audio_file, language)
            except Exception as e:
                print(f"Google SR Error: {e}")
        
        return "Transcription non disponible. Veuillez saisir votre texte manuellement."
    
    def _transcribe_groq_whisper(self, audio_file):
        """Transcribe using Groq Whisper API"""
        with tempfile.NamedTemporaryFile(suffix='.webm', delete=False) as tmp:
            for chunk in audio_file.chunks():
                tmp.write(chunk)
            tmp_path = tmp.name
        
        try:
            with open(tmp_path, 'rb') as audio:
                transcript = self.groq_client.audio.transcriptions.create(
                    model=self.whisper_model,
                    file=audio,
                    language="fr"
                )
            return transcript.text
        finally:
            os.unlink(tmp_path)
    
    def _transcribe_google(self, audio_file, language):
        """Transcribe using Google Speech Recognition"""
        with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as tmp:
            for chunk in audio_file.chunks():
                tmp.write(chunk)
            tmp_path = tmp.name
        
        try:
            with sr.AudioFile(tmp_path) as source:
                audio_data = self.recognizer.record(source)
            
            text = self.recognizer.recognize_google(audio_data, language=language)
            return text
        finally:
            os.unlink(tmp_path)
