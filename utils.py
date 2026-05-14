"""
Utility Functions for LawGyan AI
Helper functions for common operations
"""

import os
import json
from datetime import datetime
from werkzeug.utils import secure_filename

def allowed_file(filename, allowed_extensions):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in allowed_extensions

def secure_save_file(file, upload_folder, allowed_extensions):
    """Securely save uploaded file"""
    if not file or not allowed_file(file.filename, allowed_extensions):
        return None, "Invalid file type"
    
    try:
        os.makedirs(upload_folder, exist_ok=True)
        filename = secure_filename(file.filename)
        # Add UUID to ensure unique filename (no collision risk)
        import uuid
        name, ext = os.path.splitext(filename)
        unique_filename = f"{name}_{uuid.uuid4()}{ext}"
        filepath = os.path.join(upload_folder, unique_filename)
        file.save(filepath)
        return filepath, None
    except Exception as e:
        return None, str(e)

def format_response(status, message=None, data=None):
    """Format API response"""
    response = {"status": status}
    if message:
        response["message"] = message
    if data:
        response.update(data)
    return response

def log_user_query(username, query, response, language='en'):
    """Log user queries for analytics"""
    log_entry = {
        'timestamp': datetime.now().isoformat(),
        'username': username,
        'language': language,
        'query': query,
        'response': response[:100] + '...' if len(response) > 100 else response
    }
    
    try:
        with open('query_log.json', 'a') as f:
            json.dump(log_entry, f)
            f.write('\n')
    except Exception as e:
        print(f"Error logging query: {str(e)}")

def extract_legal_references(text):
    """Extract legal references from text (IPC, CPC, etc.)"""
    references = {
        'ipc_sections': [],
        'cpc_sections': [],
        'crpc_sections': [],
        'articles': []
    }
    
    import re
    
    # Find IPC sections (e.g., "IPC 420", "Section 420 IPC")
    ipc_pattern = r'(?:IPC|Section)\s*(\d+)'
    references['ipc_sections'] = re.findall(ipc_pattern, text)
    
    # Find Article numbers (e.g., "Article 21")
    article_pattern = r'Article\s*(\d+)'
    references['articles'] = re.findall(article_pattern, text)
    
    return references

def calculate_session_time(session_start):
    """Calculate session duration"""
    elapsed = datetime.now() - session_start
    return elapsed.total_seconds()

class TextLimiter:
    """Limit text to specified length"""
    
    @staticmethod
    def truncate(text, max_length=500, suffix='...'):
        """Truncate text to maximum length"""
        if len(text) <= max_length:
            return text
        return text[:max_length - len(suffix)] + suffix
    
    @staticmethod
    def summarize_sentences(text, num_sentences=3):
        """Get first N sentences from text"""
        sentences = text.split('.')
        result = '.'.join(sentences[:num_sentences])
        return result + '.' if result else text

class LanguageHelper:
    """Helper functions for language detection and handling"""
    
    LANGUAGE_CODES = {
        'en': 'English',
        'hi': 'Hindi',
        'ta': 'Tamil',
        'te': 'Telugu',
        'ka': 'Kannada',
        'ml': 'Malayalam',
        'pa': 'Punjabi',
        'gu': 'Gujarati'
    }
    
    @staticmethod
    def get_language_name(code):
        """Get language name from code"""
        return LanguageHelper.LANGUAGE_CODES.get(code, 'Unknown')
    
    @staticmethod
    def detect_language_from_text(text):
        """Simple language detection based on character set"""
        # This is a basic implementation
        # For production, use a proper language detection library
        devanagari_chars = set('अ-ह')
        tamil_chars = set('அ-ஹ')
        telugu_chars = set('అ-హ')
        
        text_char_set = set(text)
        
        # Count characters from each script
        devanagari_count = len(text_char_set & devanagari_chars)
        tamil_count = len(text_char_set & tamil_chars)
        telugu_count = len(text_char_set & telugu_chars)
        
        if devanagari_count > tamil_count and devanagari_count > telugu_count:
            return 'hi'
        elif tamil_count > telugu_count:
            return 'ta'
        elif telugu_count > 0:
            return 'te'
        else:
            return 'en'

class ValidationHelper:
    """Helper functions for input validation"""
    
    @staticmethod
    def validate_email(email):
        """Validate email format"""
        import re
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None
    
    @staticmethod
    def validate_username(username):
        """Validate username format"""
        if len(username) < 3 or len(username) > 30:
            return False
        return username.isalnum() or '_' in username
    
    @staticmethod
    def validate_text_length(text, min_length=1, max_length=5000):
        """Validate text length"""
        return min_length <= len(text) <= max_length

class QueryAnalyzer:
    """Analyze and categorize legal queries"""
    
    QUERY_CATEGORIES = {
        'criminal': ['crime', 'criminal', 'ipc', 'arrest', 'bail', 'jail'],
        'civil': ['civil', 'lawsuit', 'contract', 'agreement', 'dispute'],
        'family': ['marriage', 'divorce', 'custody', 'will', 'inheritance'],
        'property': ['property', 'real estate', 'land', 'house', 'title'],
        'labor': ['labor', 'employment', 'wage', 'leave', 'dismissal'],
        'constitution': ['constitution', 'fundamental', 'rights', 'article'],
        'procedure': ['procedure', 'court', 'filing', 'petition', 'appeal']
    }
    
    @staticmethod
    def categorize_query(query):
        """Categorize a legal query"""
        query_lower = query.lower()
        
        for category, keywords in QueryAnalyzer.QUERY_CATEGORIES.items():
            for keyword in keywords:
                if keyword in query_lower:
                    return category
        
        return 'general'
    
    @staticmethod
    def extract_keywords(query):
        """Extract keywords from query"""
        import re
        # Remove common words
        common_words = {'what', 'how', 'when', 'where', 'why', 'is', 'are', 'can', 'the', 'a', 'an'}
        words = re.findall(r'\b\w+\b', query.lower())
        return [w for w in words if w not in common_words and len(w) > 2]

# Export all utilities
__all__ = [
    'allowed_file',
    'secure_save_file',
    'format_response',
    'log_user_query',
    'extract_legal_references',
    'calculate_session_time',
    'TextLimiter',
    'LanguageHelper',
    'ValidationHelper',
    'QueryAnalyzer'
]
