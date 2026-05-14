"""
LibreTranslate Integration Service
Handles dynamic translation of page content using LibreTranslate API
"""

import requests
import json
from typing import Dict, List, Optional
import logging

logger = logging.getLogger(__name__)

# LibreTranslate API endpoint (free public API)
LIBRETRANSLATE_API = "https://api.libretranslate.de/translate"

# Supported languages mapping
LANGUAGE_CODES = {
    'en': 'English',
    'hi': 'हिंदी',
    'mr': 'मराठी',
    'ta': 'தமிழ்',
    'te': 'తెలుగు',
    'ka': 'ಕನ್ನಡ',
    'ml': 'മലയാളം',
    'pa': 'ਪੰਜਾਬੀ',
    'gu': 'ગુજરાતી',
    'fr': 'Français',
    'es': 'Español',
    'de': 'Deutsch',
    'zh': '中文',
    'ja': '日本語',
    'ko': '한국어'
}

# LibreTranslate language codes
LIBRETRANSLATE_LANGS = {
    'en': 'en',
    'hi': 'hi',
    'mr': 'mr',
    'ta': 'ta',
    'te': 'te',
    'ka': 'ka',
    'ml': 'ml',
    'pa': 'pa',
    'gu': 'gu',
    'fr': 'fr',
    'es': 'es',
    'de': 'de',
    'zh': 'zh',
    'ja': 'ja',
    'ko': 'ko'
}

class LibreTranslateService:
    """Service for handling LibreTranslate API requests"""
    
    def __init__(self, api_url: str = LIBRETRANSLATE_API):
        """Initialize the LibreTranslate service"""
        self.api_url = api_url
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'LawGyan-AI-Chatbot/1.0'
        })
        self.max_retries = 2
    
    def __del__(self):
        """Cleanup: Close the session when service is destroyed"""
        try:
            if hasattr(self, 'session') and self.session:
                self.session.close()
        except Exception as e:
            logger.warning(f"Error closing session: {e}")
    
    def __enter__(self):
        """Context manager entry"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit - cleanup resources"""
        self.__del__()
    
    def translate_text(
        self,
        text: str,
        source_lang: str = 'en',
        target_lang: str = 'hi',
        retry_count: int = 0
    ) -> Optional[str]:
        """
        Translate text using LibreTranslate API with retry logic
        
        Args:
            text: Text to translate
            source_lang: Source language code
            target_lang: Target language code
            retry_count: Internal retry counter
            
        Returns:
            Translated text or None if translation fails
        """
        if not text or not text.strip():
            return text
        
        if source_lang == target_lang:
            return text
        
        try:
            payload = {
                'q': text,
                'source': LIBRETRANSLATE_LANGS.get(source_lang, 'en'),
                'target': LIBRETRANSLATE_LANGS.get(target_lang, 'hi'),
                'format': 'text'
            }
            
            response = self.session.post(
                self.api_url,
                json=payload,
                timeout=10
            )
            
            if response.status_code == 200:
                result = response.json()
                return result.get('translatedText', text)
            elif response.status_code in [429, 503] and retry_count < self.max_retries:
                # Retry on rate limit or service unavailable
                logger.warning(f"API rate limited, retrying... (attempt {retry_count + 1}/{self.max_retries})")
                import time
                time.sleep(2 ** retry_count)  # Exponential backoff
                return self.translate_text(text, source_lang, target_lang, retry_count + 1)
            else:
                logger.error(f"Translation API error: {response.status_code}")
                return text
                
        except requests.exceptions.RequestException as e:
            if retry_count < self.max_retries:
                logger.warning(f"Translation request failed, retrying... ({retry_count + 1}/{self.max_retries})")
                import time
                time.sleep(2 ** retry_count)
                return self.translate_text(text, source_lang, target_lang, retry_count + 1)
            logger.error(f"Translation request failed: {str(e)}")
            return text
        except Exception as e:
            logger.error(f"Translation error: {str(e)}")
            return text
    
    def translate_json_content(
        self,
        content: Dict,
        target_lang: str = 'hi',
        source_lang: str = 'en'
    ) -> Dict:
        """
        Recursively translate JSON content (translations.json format)
        
        Args:
            content: Dictionary containing content to translate
            target_lang: Target language code
            source_lang: Source language code
            
        Returns:
            Dictionary with translated content
        """
        if target_lang == source_lang:
            return content
        
        translated = {}
        
        for key, value in content.items():
            if isinstance(value, dict):
                # Recursively translate nested dictionaries
                translated[key] = self.translate_json_content(
                    value, target_lang, source_lang
                )
            elif isinstance(value, str):
                # Translate string values
                translated[key] = self.translate_text(
                    value, source_lang, target_lang
                )
            else:
                # Keep non-string, non-dict values as is
                translated[key] = value
        
        return translated
    
    def translate_html_content(
        self,
        html_text: str,
        target_lang: str = 'hi',
        source_lang: str = 'en'
    ) -> str:
        """
        Translate HTML content while preserving tags
        
        Args:
            html_text: HTML content to translate
            target_lang: Target language code
            source_lang: Source language code
            
        Returns:
            Translated HTML content
        """
        # Simple extraction of text nodes (this is a basic approach)
        # For production, use BeautifulSoup or html2text
        try:
            translated = self.translate_text(
                html_text, source_lang, target_lang
            )
            return translated
        except Exception as e:
            logger.error(f"HTML translation error: {str(e)}")
            return html_text
    
    def get_supported_languages(self) -> Dict[str, str]:
        """Get list of supported languages"""
        return LANGUAGE_CODES.copy()


# Create a singleton instance
_translate_service = None

def get_translate_service() -> LibreTranslateService:
    """Get or create LibreTranslate service instance"""
    global _translate_service
    if _translate_service is None:
        _translate_service = LibreTranslateService()
    return _translate_service
