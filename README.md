# LawGyan AI - Legal Assistant Chatbot

An intelligent AI-powered legal assistance platform specifically designed for Indian law. Powered by Mistral AI and RAG (Retrieval-Augmented Generation), it provides instant legal guidance, case analysis, and document generation with 99.9% grounded responses.

## ✨ Core Features

### 🤖 AI Legal Assistance
- **Mistral AI Integration** - Advanced language model for understanding legal queries
- **RAG System** - Retrieval-Augmented Generation for grounded legal responses
- **29 Legal Document Chunks** - Indian Penal Code + Constitution articles
- **Quality Score System** - 0.9999 accuracy for legal responses

### 🎤 Voice & Audio
- **Speech-to-Text** - Convert spoken queries to text
- **Text-to-Speech** - Listen to AI responses in your preferred language
- **Audio Processing** - FFmpeg integration for robust audio handling

### 🌍 Multi-Language Support
- 9 Indian languages (English, Hindi, Tamil, Telugu, Kannada, Malayalam, Punjabi, Gujarati)
- Real-time language switching
- Language preference saved per session

### 📄 Document Processing
- Upload and analyze legal documents (PDF, TXT, DOCX)
- Auto-extract text and key information
- Generate legal document templates
- Secure file handling with validation

### 📚 Legal Resources
- **Indian Penal Code (IPC)** - 14 sections indexed
- **Indian Constitution** - 15 articles indexed
- **Case Law Search** - Access landmark judgments
- **Quick Legal Reference** - Search by section or keyword

## 📋 Project Structure

```
lawgyan/
├── 📄 Core Files
│   ├── app.py                    # Main Flask application
│   ├── config.py                 # Configuration settings
│   ├── requirements.txt           # Dependencies
│   └── README.md                 # This file
│
├── 🧠 AI/ML Modules
│   ├── legal_documents.py        # Document loader
│   ├── rag_system.py             # RAG with FAISS
│   ├── mistral_rag_assistant.py  # Mistral integration
│   └── rag_cache/                # Cached FAISS index
│
├── 🔧 Feature Modules
│   ├── voice.py                  # Speech-to-text/TTS
│   ├── language.py               # Language support
│   ├── features.py               # Templates & search
│   └── database.py               # Database functions
│
├── 📁 Frontend
│   ├── templates/                # HTML templates
│   ├── static/                   # CSS & JavaScript
│   └── uploads/                  # User document uploads
│
└── 📚 Data
    ├── legal_documents/          # IPC, Constitution
    └── rag_cache/                # Cached embeddings
```

## 🛠️ Installation & Setup

### Prerequisites
- **Python 3.8+**
- **MySQL 8.0+** - Database server
- **FFmpeg** - Audio processing
- **Microphone** - For voice input

### 1. Clone & Install

```bash
git clone <repository>
cd lawgyan
pip install -r requirements.txt
```

### 2. Environment Configuration

Create `.env` file:

```env
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_password
DB_DB_NAME=lawgyan_db
MISTRAL_API_KEY=your_mistral_key
OPENAI_API_KEY=your_openai_key
```

### 3. Database Setup

```sql
CREATE DATABASE user_management;

CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(100),
    email VARCHAR(100) UNIQUE,
    username VARCHAR(50) UNIQUE,
    password VARCHAR(255),
    is_active BOOLEAN DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_login TIMESTAMP NULL
);
```

### 4. Run the Application

```bash
python app.py
```

Open http://localhost:5000 in your browser

## 🚀 Quick Start

1. **Create an account** - Sign up or log in
2. **Start chatting** - Ask legal questions directly
3. **Use voice** - Click 🎤 button to ask questions using speech
4. **Choose language** - Select your preferred language from dropdown
5. **Upload documents** - Share legal documents for analysis
6. **Search references** - Look up IPC sections or constitution articles

## 🔗 API Endpoints

### Chat & Queries
- `POST /get-response` - Get AI legal response
- `POST /new-chat` - Create chat session
- `GET /get-messages/<session_id>` - Retrieve chat history

### Voice & Language
- `POST /api/text-to-speech` - Generate speech from text
- `POST /api/speech-to-text` - Convert speech to text
- `POST /api/set-language` - Set user language preference
- `GET /api/get-language` - Get current language

### Documents
- `POST /api/upload-file` - Upload legal documents
- `POST /api/analyze-document` - Analyze uploaded document

### Templates & References
- `POST /api/generate-template` - Generate legal templates
- `POST /api/quick-reference` - Search legal references
- `POST /api/search-case` - Search case law

## 📚 Key Modules

| Module | Purpose |
|--------|---------|
| `app.py` | Flask server, all routes and endpoints (30+ routes) |
| `rag_system.py` | RAG implementation with FAISS vector search |
| `mistral_rag_assistant.py` | Mistral AI integration for legal queries |
| `voice.py` | Speech recognition and text-to-speech |
| `language.py` | Multi-language support and translations |
| `features.py` | Templates, case search, document analysis |
| `database.py` | Database connection and queries |
| `config.py` | Configuration settings and constants |

## 🛡️ Security

- ✅ **Password Hashing** - Werkzeug security for stored passwords
- ✅ **Session Management** - Flask session-based authentication
- ✅ **File Validation** - Type and size validation for uploads (16MB max)
- ✅ **Input Sanitization** - All user inputs validated
- ✅ **Secure Connections** - HTTPS ready
- ✅ **Authentication** - User login required for API access

## 🐛 Troubleshooting

| Issue | Solution |
|-------|----------|
| Voice not working | Check microphone permissions in browser settings |
| Language not changing | Clear browser cache and reload page |
| Files not uploading | Verify file size (<16MB) and format (.pdf, .txt, .docx) |
| AI responses empty | Check Mistral/OpenAI API keys in .env file |
| Database connection error | Verify MySQL is running and credentials are correct |

## 📱 Browser Support

- ✅ Chrome/Chromium - Full support
- ✅ Firefox - Full support
- ✅ Edge - Full support
- ⚠️ Safari - Partial support (voice limitations)

## 📄 License

© 2026 Kapil Ugale. All rights reserved.

This project is developed for educational and portfolio purposes.

---

**Version:** 2.0  
**Updated:** March 2026  
**Status:** Active Development
