"""
Configuration File for LawGyan AI
Stores all configuration settings for the application
"""

import os
from dotenv import load_dotenv

load_dotenv()

# ===== DATABASE CONFIGURATION =====
DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'user': os.getenv('DB_USER', 'root'),
    'password': os.getenv('DB_PASSWORD', ''),
    'database': os.getenv('DB_NAME', 'user_management')
}

# ===== API CONFIGURATION =====
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
OPENAI_MODEL = 'gpt-4o-mini'

# ===== FILE UPLOAD CONFIGURATION =====
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'pdf', 'txt', 'docx', 'wav', 'mp3'}
MAX_FILE_SIZE = 16 * 1024 * 1024  # 16MB

# ===== VOICE CONFIGURATION =====
SUPPORTED_LANGUAGES = {
    'en': {'name': 'English', 'code': 'en-US'},
    'hi': {'name': 'हिंदी', 'code': 'hi-IN'},
    'ta': {'name': 'தமிழ்', 'code': 'ta-IN'},
    'te': {'name': 'తెలుగు', 'code': 'te-IN'},
    'ka': {'name': 'ಕನ್ನಡ', 'code': 'ka-IN'},
    'ml': {'name': 'മലയാളം', 'code': 'ml-IN'},
    'pa': {'name': 'ਪੰਜਾਬੀ', 'code': 'pa-IN'},
    'gu': {'name': 'ગુજરાતી', 'code': 'gu-IN'}
}

# ===== LEGAL DATABASE CONFIGURATION =====
LEGAL_DATABASE = {
    'ipc_sections': 'IPC database with all sections',
    'cpc_sections': 'Civil Procedure Code sections',
    'crpc_sections': 'Criminal Procedure Code sections',
    'constitution_articles': 'Indian Constitution articles',
    'landmark_cases': 'Supreme Court and High Court judgments'
}

# ===== SECURITY CONFIGURATION =====
SESSION_TIMEOUT = 3600  # 1 hour in seconds
SECRET_KEY = os.getenv('SECRET_KEY', 'your_secret_key_here')

# ===== LOGGING CONFIGURATION =====
LOG_LEVEL = 'INFO'
LOG_FILE = 'lawgyan.log'

# ===== FEATURE FLAGS =====
FEATURES = {
    'voice_input': True,
    'voice_output': True,
    'document_upload': True,
    'case_search': True,
    'template_generation': True,
    'multi_language': True,
    'user_authentication': True
}

# ===== SYSTEM PROMPTS =====
LEGAL_SYSTEM_PROMPT = """You are LawGyan AI, an expert legal assistant specializing in Indian law. 
Your responsibilities:
1. Provide accurate legal information based on Indian Constitution, laws, and court judgments
2. Explain complex legal concepts in simple language
3. Reference relevant sections of acts and landmark cases
4. Always clarify that you're not a substitute for professional legal advice
5. Suggest consulting qualified lawyers for critical matters
6. Be helpful, accurate, and impartial

IMPORTANT GUIDELINES:
- Always mention relevant IPC/CPC/CrPC sections
- Include citation of landmark judgments when applicable
- Provide step-by-step procedures when relevant
- Maintain professional tone
- Never provide legal advice for ongoing court cases without disclaimer
- Acknowledge limitations of AI assistance"""
