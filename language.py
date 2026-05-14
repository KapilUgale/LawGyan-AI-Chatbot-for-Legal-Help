"""
Language Configuration Module for LawGyan AI
Manages multi-language support for the chatbot
"""

LANGUAGE_CODES = {
    'en': 'English',
    'hi': 'हिंदी',
    'mr': 'मराठी',
    'ta': 'தமிழ்',
    'te': 'తెలుగు',
    'ka': 'ಕನ್ನಡ',
    'ml': 'മലയാളം',
    'pa': 'ਪੰਜਾਬੀ',
    'gu': 'ગુજરાતી'
}

LANGUAGE_PROMPTS = {
    'en': {
        'welcome': 'Welcome to LawGyan AI! Ask your legal questions.',
        'listening': 'Listening...',
        'error': 'Sorry, I encountered an error. Please try again.',
        'typing': 'Typing...',
        'copy': 'Copy',
        'voice': 'Voice',
        'language': 'Language',
        'settings': 'Settings',
        'send': 'Send'
    },
    'hi': {
        'welcome': 'LawGyan AI में आपका स्वागत है! अपने कानूनी सवाल पूछें।',
        'listening': 'सुन रहा हूँ...',
        'error': 'क्षमा करें, एक त्रुटि हुई। कृपया पुनः प्रयास करें।',
        'typing': 'टाइपिंग...',
        'copy': 'कॉपी करें',
        'voice': 'आवाज',
        'language': 'भाषा',
        'settings': 'सेटिंग्स',
        'send': 'भेजें'
    },
    'mr': {
        'welcome': 'LawGyan AI मध्ये आपले स्वागत आहे! आपले कायदेशीर प्रश्न विचारा।',
        'listening': 'ऐकत आहे...',
        'error': 'क्षमस्व, एक त्रुटी आली. कृपया पुन्हा प्रयत्न करा.',
        'typing': 'टाइप करत आहे...',
        'copy': 'कॉपी करा',
        'voice': 'आवाज',
        'language': 'भाषा',
        'settings': 'सेटिंग्स',
        'send': 'पाठवा'
    },
    'ta': {
        'welcome': 'LawGyan AI க்கு வரவேற்கிறோம்! உங்கள் சட்டக் கேள்விகளைக் கேளுங்கள்.',
        'listening': 'கேட்டுக்கொண்டிருக்கிறேன்...',
        'error': 'மன்னிக்கவும், ஒரு பிழை ஏற்பட்டது. மீண்டும் முயற்சிக்கவும்.',
        'typing': 'தட்டச்சு செய்துகொண்டிருக்கிறேன்...',
        'copy': 'நகல் எடுக்கவும்',
        'voice': 'குரல்',
        'language': 'மொழி',
        'settings': 'அமைப்புகள்',
        'send': 'அனுப்பவும்'
    },
    'te': {
        'welcome': 'LawGyan AI కు స్వాగతం! మీ చట్ట ప్రశ్నలను అడగండి.',
        'listening': 'వింటున్నాను...',
        'error': 'క్షమించండి, ఒక లోపం ఏర్పడింది. మళ్లీ ప్రయత్నించండి.',
        'typing': 'టైप్ చేస్తున్నాను...',
        'copy': 'కాపీ చేయండి',
        'voice': 'వాయిస్',
        'language': 'భాష',
        'settings': 'సెట్టింగ్లు',
        'send': 'పంపించు'
    },
    'ka': {
        'welcome': 'LawGyan AI ಗೆ ಸುವಾಗತ! ನಿಮ್ಮ ಕಾನೂನು ಪ್ರಶ್ನೆಗಳನ್ನು ಕೇಳಿ.',
        'listening': 'ಆಲಿಸುತ್ತಿದೆ...',
        'error': 'ಕ್ಷಮಿಸಿ, ಒಂದು ದೋಷ ಸಂಭವಿಸಿದೆ. ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ.',
        'typing': 'ಟೈಪ್ ಮಾಡುತ್ತಿದೆ...',
        'copy': 'ನಕಲು ಮಾಡಿ',
        'voice': 'ವಾಯಿಸ್',
        'language': 'ಭಾಷೆ',
        'settings': 'ಸೆಟ್ಟಿಂಗ್‌ಗಳು',
        'send': 'ಕಳುಹಿಸಿ'
    },
    'ml': {
        'welcome': 'LawGyan AI-യിലേക്ക് സ്വാഗതം! നിങ്ങളുടെ നിയമ ചോദ്യങ്ങൾ ചോദിക്കുക.',
        'listening': 'കേൾക്കുന്നു...',
        'error': 'ക്ഷമിക്കുക, ഒരു പിശക് സംഭവിച്ചു. വീണ്ടും ശ്രമിക്കുക.',
        'typing': 'ടൈപ്പ് ചെയ്യുന്നു...',
        'copy': 'പകർത്തുക',
        'voice': 'ശബ്ദം',
        'language': 'ഭാഷ',
        'settings': 'ക്രമീകരണങ്ങൾ',
        'send': 'അയയ്ക്കുക'
    },
    'pa': {
        'welcome': 'LawGyan AI میں خوش آمدید! اپنے قانونی سوالات پوچھیں۔',
        'listening': 'سن رہے ہیں...',
        'error': 'معافی، ایک خرابی واقع ہوئی۔ براہ کرم دوبارہ کوشش کریں۔',
        'typing': 'ٹائپ کر رہے ہیں...',
        'copy': 'کاپی کریں',
        'voice': 'آواز',
        'language': 'زبان',
        'settings': 'ترتیبات',
        'send': 'بھیجیں'
    },
    'gu': {
        'welcome': 'LawGyan AI માં આપનું સ્વાગત છે! તમારા કાનૂની પ્રશ્નો પૂછો.',
        'listening': 'સાંભળી રહ્યો છું...',
        'error': 'માફ કરો, એક ભૂલ આવી. કૃપા કરીને ફરી પ્રયાસ કરો.',
        'typing': 'ટાઇપ કર્યા જતું છું...',
        'copy': 'કૉપી કરો',
        'voice': 'અવાજ',
        'language': 'ભાષા',
        'settings': 'સેટિંગ્સ',
        'send': 'મોકલો'
    }
}

def get_language_name(lang_code):
    """Get language name for a language code"""
    return LANGUAGE_CODES.get(lang_code, 'English')

def get_language_text(lang_code, key):
    """Get translated text for a key"""
    if lang_code in LANGUAGE_PROMPTS:
        return LANGUAGE_PROMPTS[lang_code].get(key, LANGUAGE_PROMPTS['en'].get(key, key))
    return LANGUAGE_PROMPTS['en'].get(key, key)

def get_all_languages():
    """Get all supported languages"""
    return LANGUAGE_CODES

def translate_response(text, target_language='en'):
    """
    Translate response to target language
    Uses translation service if available, otherwise returns original text
    """
    if target_language == 'en' or not text:
        return text
    
    try:
        from translate_service import get_translate_service, LANGUAGE_CODES
        
        # Check if target language is supported
        if target_language not in LANGUAGE_CODES:
            print(f"Language {target_language} not supported for translation")
            return text
        
        service = get_translate_service()
        if service:
            translated = service.translate_text(text, target_language)
            return translated if translated else text
    except ImportError:
        print("Translation service not available")
    except Exception as e:
        print(f"Translation error: {e}")
    
    return text
