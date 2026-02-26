"""
Translation Service for multi-language support using Groq
"""
import os
from django.conf import settings

try:
    from groq import Groq
    GROQ_AVAILABLE = True
except ImportError:
    GROQ_AVAILABLE = False

try:
    from googletrans import Translator
    GOOGLETRANS_AVAILABLE = True
except ImportError:
    GOOGLETRANS_AVAILABLE = False


class TranslationService:
    """Service for text translation and language detection"""
    
    LANGUAGE_MAP = {
        'fr': 'Français',
        'en': 'English',
        'es': 'Español',
        'de': 'Deutsch',
        'pt': 'Português',
        'it': 'Italian',
        'ar': 'العربية',
        'zh': 'Chinese',
        # Langues camerounaises (approximations)
        'ewondo': 'Ewondo',
        'duala': 'Douala',
        'fulfulde': 'Fulfulde',
        'bamileke': 'Bamiléké',
    }
    
    def __init__(self):
        self.api_key = settings.GROQ_API_KEY
        self.translation_model = settings.GROQ_MODEL_TRANSLATION
        
        if GROQ_AVAILABLE and self.api_key:
            self.groq_client = Groq(api_key=self.api_key)
        else:
            self.groq_client = None
        
        if GOOGLETRANS_AVAILABLE:
            self.google_translator = Translator()
        else:
            self.google_translator = None
    
    def detect_language(self, text):
        """
        Detect the language of the given text
        
        Args:
            text: Text to analyze
        
        Returns:
            str: Language code (e.g., 'fr', 'en')
        """
        if not text:
            return 'fr'
        
        # Try Groq first
        if self.groq_client:
            try:
                prompt = f"Detect the language of this text and respond with only the ISO 639-1 language code (e.g., 'fr', 'en'): {text[:200]}"
                response = self.groq_client.chat.completions.create(
                    model=self.translation_model,
                    messages=[{"role": "user", "content": prompt}],
                    temperature=0.1,
                    max_tokens=10
                )
                detected = response.choices[0].message.content.strip().lower()
                if detected in self.LANGUAGE_MAP:
                    return detected
            except Exception as e:
                print(f"Groq language detection error: {e}")
        
        # Fallback to Google Translate
        if self.google_translator:
            try:
                detection = self.google_translator.detect(text)
                return detection.lang if detection else 'fr'
            except Exception:
                pass
        
        return 'fr'
    
    def translate(self, text, target='fr', source='auto'):
        """
        Translate text to target language
        
        Args:
            text: Text to translate
            target: Target language code
            source: Source language code ('auto' for detection)
        
        Returns:
            str: Translated text
        """
        if not text:
            return text
        
        # Handle Cameroonian languages by falling back to French
        if target in ['ewondo', 'duala', 'fulfulde', 'bamileke']:
            target = 'fr'
        
        # Try Groq first
        if self.groq_client:
            try:
                target_lang = self.LANGUAGE_MAP.get(target, target)
                prompt = f"Translate the following text to {target_lang}. Return only the translation, no explanations:\n\n{text}"
                
                response = self.groq_client.chat.completions.create(
                    model=self.translation_model,
                    messages=[{"role": "user", "content": prompt}],
                    temperature=0.3,
                    max_tokens=500
                )
                return response.choices[0].message.content.strip()
            except Exception as e:
                print(f"Groq translation error: {e}")
        
        # Fallback to Google Translate
        if self.google_translator:
            try:
                result = self.google_translator.translate(text, dest=target, src=source)
                return result.text if result else text
            except Exception as e:
                print(f"Google Translation Error: {e}")
        
        return text
    
    def get_supported_languages(self):
        """Get list of supported languages"""
        return [
            {'code': 'fr', 'name': 'Français'},
            {'code': 'en', 'name': 'English'},
            {'code': 'es', 'name': 'Español'},
            {'code': 'de', 'name': 'Deutsch'},
            {'code': 'pt', 'name': 'Português'},
            {'code': 'ar', 'name': 'العربية'},
            {'code': 'ewondo', 'name': 'Ewondo'},
            {'code': 'duala', 'name': 'Douala'},
            {'code': 'fulfulde', 'name': 'Fulfulde'},
            {'code': 'bamileke', 'name': 'Bamiléké'},
        ]
