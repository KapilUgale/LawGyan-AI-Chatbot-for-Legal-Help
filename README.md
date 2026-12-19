
<!-- ========== ANIMATED HEADER ========== -->

<div align="center">

<img src="https://readme-typing-svg.demolab.com?font=Fira+Code&weight=700&size=32&pause=1000&color=36BCF7&center=true&vCenter=true&width=800&lines=Welcome+to+LawGyan+AI+%F0%9F%9A%80;Your+AI-Powered+Legal+Assistant;Making+Indian+Law+Accessible+to+Everyone" alt="Typing SVG" />

<br/>

<h3>⚖️ LawGyan AI – Intelligent Legal Assistance Platform</h3>

<p>
  <b>Understand the Law. Know Your Rights. Get Guidance.</b>
</p>

<img src="https://img.shields.io/badge/Python-3.8+-3776AB?style=for-the-badge&logo=python&logoColor=white"/>
<img src="https://img.shields.io/badge/Flask-2.3.2-black?style=for-the-badge&logo=flask"/>
<img src="https://img.shields.io/badge/Mistral_AI-Powered-FF7000?style=for-the-badge"/>
<img src="https://img.shields.io/badge/RAG-FAISS-00A67E?style=for-the-badge"/>

<br/><br/>

<a href="https://github.com/KapilUgale/Lawgyan-ai">
  <img src="https://img.shields.io/badge/GitHub-View_Repository-181717?style=for-the-badge&logo=github"/>
</a>

<br/><br/>

</div>

---

## 🌟 About LawGyan AI

**LawGyan AI** is an AI-powered legal assistance chatbot designed specifically for the Indian legal system. It combines **Mistral AI, Retrieval-Augmented Generation (RAG), and FAISS vector search** to deliver relevant, context-aware legal information.

The platform helps users understand Indian laws, explore legal references, analyze documents, and access legal guidance through a simple conversational interface.

<div align="center">

| 🧠 AI-Powered | 📚 Knowledge-Based | 🌍 Multilingual |
|:---:|:---:|:---:|
| Mistral AI | Indian Legal Documents | Indian Languages |

</div>

## ✨ Key Features

<table>
<tr>
<td width="50%">

### 🤖 AI Legal Assistant
- Intelligent legal conversations
- Mistral AI integration
- RAG-based grounded responses
- Context-aware answers

</td>
<td width="50%">

### 🎤 Voice Interaction
- Speech-to-Text conversion
- Text-to-Speech responses
- Audio processing with FFmpeg
- Hands-free interaction

</td>
</tr>
<tr>
<td width="50%">

### 🌍 Multilingual Support
- English and Indian languages
- Real-time language switching
- Session-based preferences
- Multilingual communication

</td>
<td width="50%">

### 📄 Document Analysis
- PDF, TXT and DOCX uploads
- Automatic text extraction
- Legal document analysis
- Legal template generation

</td>
</tr>
<tr>
<td width="50%">

### 📚 Legal Knowledge Base
- Indian Penal Code (IPC)
- Indian Constitution articles
- Landmark case law search
- Quick legal references

</td>
<td width="50%">

### 🔐 Secure Platform
- User authentication
- Password hashing
- Session management
- Secure file validation

</td>
</tr>
</table>

## 🧠 How It Works

<div align="center">

```mermaid
flowchart TD
    A(["👤 User"]) --> B["💬 Text / Voice Query"]
    B --> C["🎙️ Speech Recognition"]
    C --> D["🌐 Language Detection"]
    D --> E["🔎 Intent & Entity Recognition"]
    E --> F["📚 Legal Knowledge Retrieval"]
    F --> G["⚡ FAISS Vector Search"]
    G --> H["🤖 Mistral AI + RAG"]
    H --> I["📝 Contextual Legal Response"]
    I --> J["🔊 Text-to-Speech / Display"]
    J --> K(["✅ User Feedback"])

    style A fill:#2563eb,color:#fff
    style H fill:#7c3aed,color:#fff
    style K fill:#059669,color:#fff
```

</div>

### 🔍 RAG Architecture

1. **Query Processing** – Understands the user's legal question.
2. **Embedding Generation** – Sentence-Transformers converts text into 384-dimensional vectors.
3. **Similarity Search** – FAISS retrieves relevant legal document chunks.
4. **Response Generation** – Mistral AI generates an answer using retrieved context.
5. **Response Delivery** – Displays the response or converts it into speech.

## 📊 Project Highlights

<div align="center">

<img src="https://img.shields.io/badge/Legal_Document_Chunks-29-blueviolet?style=for-the-badge"/>
<img src="https://img.shields.io/badge/IPC_Sections-14-blue?style=for-the-badge"/>
<img src="https://img.shields.io/badge/Constitution_Articles-15-success?style=for-the-badge"/>
<img src="https://img.shields.io/badge/Embedding_Dimensions-384-orange?style=for-the-badge"/>

</div>

> **Note:** The 0.9999 value represents the reported retrieval/quality score in the project, not a verified 99.99% legal accuracy guarantee.

## 🛠️ Technology Stack

<div align="center">

### Backend & Programming
<img src="https://skillicons.dev/icons?i=python,flask,mysql,sqlite"/>

### AI & Machine Learning
<img src="https://img.shields.io/badge/Mistral_AI-FF7000?style=flat-square&logo=mistral&logoColor=white"/>
<img src="https://img.shields.io/badge/FAISS-Vector_Search-008080?style=flat-square"/>
<img src="https://img.shields.io/badge/Sentence--Transformers-Embeddings-FFCC00?style=flat-square&logoColor=black"/>

### Frontend & Tools
<img src="https://skillicons.dev/icons?i=html,css,javascript,git,github,vscode"/>

</div>

## 📂 Project Structure

```text
LawGyan-AI/
│
├── app.py                       # Main Flask application
├── config.py                    # Configuration settings
├── requirements.txt             # Python dependencies
│
├── AI-ML/
│   ├── legal_documents.py       # Legal document loader
│   ├── rag_system.py            # RAG and FAISS search
│   ├── mistral_rag_assistant.py # Mistral AI integration
│   └── rag_cache/               # Cached vector index
│
├── Features/
│   ├── voice.py                 # Speech and audio features
│   ├── language.py              # Language processing
│   ├── features.py              # Legal features and templates
│   └── database.py              # Database operations
│
├── Frontend/
│   ├── templates/                # HTML templates
│   └── static/                   # CSS and JavaScript
│
├── uploads/                      # Uploaded documents
├── legal_documents/              # Legal knowledge base
└── README.md
```

*Folder labels above group related modules conceptually; adjust them to match your actual repository paths.*

## ⚙️ Installation & Setup

### 1. Clone the Repository

```bash
git clone https://github.com/KapilUgale/Lawgyan-ai.git

cd Lawgyan-ai
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Create a `.env` file in the project root:

```env
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_password
DB_DB_NAME=lawgyan_db

MISTRAL_API_KEY=your_mistral_api_key
OPENAI_API_KEY=your_openai_api_key
```

### 4. Configure Database

Create the database and required user table in MySQL:

```sql
CREATE DATABASE user_management;
```

Ensure your database and table names match the application's configuration.

### 5. Run the Application

```bash
python app.py
```

<div align="center">

🚀 **Open your browser and visit:**

<a href="http://localhost:5000">
  http://localhost:5000
</a>

</div>

## 🚀 Quick Start

| Step | Action | Description |
|:---:|---|---|
| 01 | 👤 Register | Create your account |
| 02 | 💬 Chat | Ask Indian legal questions |
| 03 | 🎤 Voice | Ask questions using your microphone |
| 04 | 🌐 Language | Choose your preferred language |
| 05 | 📄 Upload | Upload legal documents for analysis |
| 06 | 🔎 Search | Explore IPC sections and Constitution articles |

## 🔗 API Endpoints

| Method | Endpoint | Functionality |
|---|---|---|
| POST | `/get-response` | AI legal responses |
| POST | `/new-chat` | Create chat session |
| GET | `/get-messages/<session_id>` | Retrieve chat history |
| POST | `/api/text-to-speech` | Text-to-Speech |
| POST | `/api/speech-to-text` | Speech-to-Text |
| POST | `/api/set-language` | Set language |
| GET | `/api/get-language` | Get language preference |
| POST | `/api/upload-file` | Upload documents |
| POST | `/api/analyze-document` | Analyze documents |
| POST | `/api/generate-template` | Generate legal templates |
| POST | `/api/quick-reference` | Search legal references |
| POST | `/api/search-case` | Search case law |

## 🔒 Security Features

- 🔐 Password hashing using Werkzeug.
- 🛡️ Session-based authentication.
- 📁 File type and size validation.
- 🔍 Input validation and sanitization.
- 🔑 API key management through environment variables.
- 🌐 HTTPS-ready application architecture.

## 🐛 Troubleshooting

| Problem | Possible Solution |
|---|---|
| Voice not working | Check microphone permissions |
| Language not changing | Clear browser cache |
| File upload failing | Check file type and 16 MB limit |
| Empty AI response | Verify Mistral/OpenAI API keys |
| Database error | Check MySQL service and credentials |

## 🌐 Browser Compatibility

| Browser | Support |
|---|---|
| Chrome | ✅ Full Support |
| Firefox | ✅ Full Support |
| Microsoft Edge | ✅ Full Support |
| Safari | ⚠️ Partial Support |

## 🔮 Future Enhancements

- [ ] Expand the Indian legal knowledge base.
- [ ] Improve legal document summarization.
- [ ] Add more Indian regional languages.
- [ ] Enhance legal case search capabilities.
- [ ] Improve response evaluation and citations.
- [ ] Deploy the platform to a cloud environment.

## 👨‍💻 Developer

<div align="center">

<img src="https://img.shields.io/badge/Developed_By-Kapil_Ugale-blueviolet?style=for-the-badge"/>

### **Kapil Ugale**

*Computer Engineering | Python Developer | AI/ML Enthusiast*

<a href="https://github.com/KapilUgale">
<img src="https://img.shields.io/badge/GitHub-KapilUgale-181717?style=for-the-badge&logo=github"/>
</a>

<a href="https://www.linkedin.com/in/kapil-ugale-73b0a532a/">
<img src="https://img.shields.io/badge/LinkedIn-Connect-0A66C2?style=for-the-badge&logo=linkedin"/>
</a>

</div>

---

<div align="center">

### ⚖️ LawGyan AI

**Making Legal Knowledge Accessible Through Artificial Intelligence.**

<br/>

<img src="https://img.shields.io/badge/Version-2.0-blue?style=flat-square"/>
<img src="https://img.shields.io/badge/Status-Active_Development-success?style=flat-square"/>
<img src="https://img.shields.io/badge/Year-2026-orange?style=flat-square"/>

<br/><br/>

⭐ **If you find this project interesting, consider giving it a star!**

<sub>© 2026 Kapil Ugale. All Rights Reserved.</sub>

</div>
