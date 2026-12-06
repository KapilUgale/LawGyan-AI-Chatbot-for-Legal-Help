import sys
try:
    sys.stdout.reconfigure(encoding="utf-8")
except:
    pass
# app.py
from flask import Flask, g, render_template, request, redirect, flash, session, url_for, jsonify, send_file, Response
import mysql.connector
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import uuid
import json
import sys

# ===== Mistral AI =====
from mistralai.client import Mistral
import os
from dotenv import load_dotenv

# ===== NEW MODULES =====
from voice import voice_processor
from language import LANGUAGE_CODES, get_language_text, get_language_name
from features import doc_processor, case_search, template_gen, quick_ref
from database import init_database, get_db_connection, DB_CONFIG
from faqs_data import get_all_faqs, search_faqs, get_faq_by_id, get_faqs_by_category, get_categories
from lawgyan_assistant import LawGyanAssistant, format_response_with_metadata
from translate_service import get_translate_service, LANGUAGE_CODES as TRANSLATE_LANG_CODES

# ===== RAG + MISTRAL AI =====
try:
    from legal_documents import initialize_legal_documents
    from rag_system import initialize_rag_system, RAGChain
    from mistral_rag_assistant import initialize_mistral_rag_pipeline
    RAG_MISTRAL_ENABLED = True
    print("✅ RAG + Mistral AI modules available")
except ImportError as e:
    print(f"⚠️  RAG/Mistral modules not fully available: {e}")
    RAG_MISTRAL_ENABLED = False

app = Flask(__name__)
# Get secret key from environment, generate fallback for development
app.secret_key = os.getenv('SECRET_KEY', uuid.uuid4().hex)

# Configure upload folder
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'pdf', 'txt', 'docx', 'jpg', 'png', 'jpeg'}
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# ===== LOAD ENV =====
load_dotenv()

# Validate required environment variables
required_vars = ['MISTRAL_API_KEY']
missing_vars = [var for var in required_vars if not os.getenv(var)]

if missing_vars:
    print(f"\n⚠️  WARNING: Missing environment variables: {', '.join(missing_vars)}")
    print("\n   Please create a .env file in the project root with:")
    print("   - Copy .env.example to .env")
    print("   - Add your MISTRAL_API_KEY")
    print("   - AI features will not work without proper credentials\n")

client = Mistral(api_key=os.getenv("MISTRAL_API_KEY"))

# ===== Initialize Database =====
init_database()

# ===== Initialize LawGyan Assistant =====
lawgyan_assistant = LawGyanAssistant()

@app.before_request
def before_request():
    g.db = get_db_connection()
    if g.db:
        g.cursor = g.db.cursor(dictionary=True)
    else:
        g.cursor = None

@app.teardown_request
def teardown_request(exception):
    db_conn = getattr(g, 'db', None)
    if db_conn is not None:
        db_conn.close()


# ===== Initialize RAG + Mistral AI =====
rag_pipeline = None
if RAG_MISTRAL_ENABLED:
    try:
        print("\n⏳ Initializing RAG + Mistral AI System...\n")
        
        # Load legal documents
        doc_loader = initialize_legal_documents()
        
        # Validate documents loaded
        if not doc_loader or not doc_loader.documents:
            print("❌ Failed to load legal documents. RAG system disabled.")
            raise Exception("No legal documents available for RAG")
        
        # Create documents list for RAG
        documents_list = []
        for doc in doc_loader.documents:
            if doc and hasattr(doc, 'name') and hasattr(doc, 'content'):
                documents_list.append((doc.name, doc.content))
        
        if not documents_list:
            print("❌ No valid documents found. RAG system disabled.")
            raise Exception("No valid legal documents for RAG")
        
        # Initialize RAG system
        rag_system = initialize_rag_system(documents_list)
        
        # Initialize Mistral RAG pipeline
        rag_pipeline = initialize_mistral_rag_pipeline(rag_system)
        
        if rag_pipeline:
            print("✅ RAG + Mistral AI System initialized successfully!\n")
        else:
            print("⚠️  Failed to initialize Mistral RAG pipeline\n")
    
    except Exception as e:
        print(f"⚠️  Error initializing RAG + Mistral: {e}\n")
        rag_pipeline = None

# ===== MySQL Connection =====
def get_cursor():
    """Get a fresh database cursor"""
    try:
        conn = get_db_connection()
        if conn:
            return conn, conn.cursor(dictionary=True)
        else:
            return None, None
    except Exception as e:
        print(f"Cursor error: {e}")
        return None, None

# Initial connection
db = get_db_connection()
if db is None:
    print("❌ CRITICAL: Failed to connect to database. Please check database configuration.")
    print("   Ensure MySQL is running and user_management database exists.")
    sys.exit(1)
cursor = db.cursor(dictionary=True)

# ===== FILE CONTENT EXTRACTION =====
def extract_file_content(file_path, filename):
    """Extract text content from uploaded files"""
    try:
        file_ext = filename.lower().split('.')[-1]
        content = ""
        
        if file_ext == 'txt':
            # Read plain text files
            try:
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
            except Exception as e:
                content = f"[Error reading TXT file: {str(e)}]"
        
        elif file_ext == 'pdf':
            # Extract text from PDF
            try:
                from PyPDF2 import PdfReader
                reader = PdfReader(file_path)
                for page in reader.pages:
                    extracted_text = page.extract_text()
                    if extracted_text:
                        content += extracted_text + "\n"
                if not content:
                    content = "[PDF file is empty or unreadable]"
            except ImportError:
                content = "[PDF library not available]"
            except Exception as e:
                content = f"[PDF extraction error: {str(e)}]"
        
        elif file_ext == 'docx':
            # Extract text from DOCX
            try:
                from docx import Document
                doc = Document(file_path)
                for para in doc.paragraphs:
                    if para.text:
                        content += para.text + "\n"
                if not content:
                    content = "[DOCX file is empty]"
            except ImportError:
                content = "[DOCX library not available]"
            except Exception as e:
                content = f"[DOCX extraction error: {str(e)}]"
        
        else:
            content = f"[Unsupported file type: {file_ext}]"
        
        return content if content else "[File appears to be empty]"
    
    except Exception as e:
        return f"[Error extracting content: {str(e)}]"

# ===== HOME PAGE =====
@app.route("/")
def home():
    user = session.get('user')
    if user:
        # If user is logged in, redirect to chatbot
        return redirect(url_for('chatbot'))
    else:
        # If user is not logged in, show landing page
        return render_template("landing.html")

# ===== SIGNUP =====
@app.route("/signup", methods=["POST"])
def signup():
    try:
        # Get and validate input
        full_name = request.form.get('fullname', '').strip()
        email = request.form.get('email', '').strip()
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        
        # Input validation
        if not all([full_name, email, username, password]):
            flash("All fields are required!", "error")
            return redirect("/")
        
        if len(username) < 3:
            flash("Username must be at least 3 characters!", "error")
            return redirect("/")
        
        if len(password) < 6:
            flash("Password must be at least 6 characters!", "error")
            return redirect("/")
        
        if '@' not in email:
            flash("Invalid email address!", "error")
            return redirect("/")

        g.cursor.execute("SELECT * FROM users WHERE username=%s OR email=%s", (username, email))
        existing_user = g.cursor.fetchone()

        if existing_user:
            flash("Username or email already exists!", "error")
            return redirect("/")

        hashed_password = generate_password_hash(password)

        g.cursor.execute(
            "INSERT INTO users (full_name, email, username, password, is_active) VALUES (%s,%s,%s,%s,%s)",
            (full_name, email, username, hashed_password, 1)
        )
        g.db.commit()

        flash("Signup successful! Please login.", "success")
        return redirect("/")
    
    except Exception as e:
        print(f"Signup error: {e}")
        flash("An error occurred during signup. Please try again.", "error")
        return redirect("/")

# ===== LOGIN =====
@app.route("/login", methods=["POST"])
def login():
    try:
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        
        # Input validation
        if not username or not password:
            flash("Username and password required!", "error")
            return redirect("/")

        g.cursor.execute("SELECT * FROM users WHERE username=%s AND is_active=1", (username,))
        user = g.cursor.fetchone()

        if user and check_password_hash(user['password'], password):
            g.cursor.execute("UPDATE users SET last_login=%s WHERE id=%s", (datetime.now(), user['id']))
            g.db.commit()

            session['user'] = user['username']
            flash(f"Welcome {user['full_name']}!", "success")
            return redirect(url_for('chatbot'))
        else:
            flash("Invalid username or password!", "error")
            return redirect("/")
    
    except Exception as e:
        print(f"Login error: {e}")
        flash("An error occurred during login. Please try again.", "error")
        return redirect("/")

# ===== FEATURES PAGE =====
@app.route("/features")
def features():
    return render_template("features.html")

# ===== HOW IT WORKS PAGE =====
@app.route("/how-it-works")
def how_it_works():
    return render_template("how-it-works.html")

# ===== FAQS PAGE =====
@app.route("/faqs")
def faqs():
    return render_template("faqs.html")

# ===== BLOG PAGE =====
@app.route("/blog")
def blog():
    return render_template("blog.html")

# ===== ABOUT PAGE =====
@app.route("/about")
def about():
    return render_template("about.html")

# ===== CHATBOT PAGE =====
@app.route("/chatbot")
def chatbot():
    if 'user' not in session:
        flash("Please login first!", "error")
        return redirect("/")
    return render_template("chatbot.html")

# ===== CHAT API (OpenAI) =====
@app.route("/chat", methods=["POST"])
def chat():
    if 'user' not in session:
        return jsonify({"reply": "Please login first."})

    try:
        request_data = request.json or {}
        user_message = request_data.get("message", "").strip()
        session_id = request_data.get("session_id")
        
        # Input validation
        if not user_message:
            return jsonify({"reply": "Please enter a message."}), 400
        
        if len(user_message) > 5000:
            return jsonify({"reply": "Message is too long. Please keep it under 5000 characters."}), 400

        # ===== SESSION MEMORY =====
        if "history" not in session:
            session["history"] = []

        session["history"].append({"role": "user", "content": user_message})
        
        # Save message to database if session_id provided
        if session_id:
            try:
                g.cursor.execute(
                    "INSERT INTO chat_messages (session_id, role, content) VALUES (%s, %s, %s)",
                    (session_id, "user", user_message)
                )
                g.db.commit()
            except Exception as db_err:
                print(f"Database error storing user message: {db_err}")

        response = client.chat.complete(
            model="mistral-small-latest",
            messages=[
                {"role": "system", "content": "You are a helpful legal assistant."},
                *session["history"]
            ]
        )

        reply = response.choices[0].message.content

        session["history"].append({"role": "assistant", "content": reply})
        
        # Save assistant response to database if session_id provided
        if session_id:
            try:
                g.cursor.execute(
                    "INSERT INTO chat_messages (session_id, role, content) VALUES (%s, %s, %s)",
                    (session_id, "assistant", reply)
                )
                g.db.commit()
            except Exception as db_err:
                print(f"Database error storing assistant message: {db_err}")

        return jsonify({"reply": reply})

    except Exception as e:
        error_msg = str(e)
        if "insufficient_quota" in error_msg or "429" in error_msg:
            return jsonify({"reply": "I'm sorry, but the Mistral API key provided in the .env file has run out of credits or hit its quota limit. Please update the API key to use this feature."})
        return jsonify({"reply": f"Error: {error_msg[:200]}"})

# ===== INTELLIGENT CHAT (LawGyan Assistant) =====
@app.route("/api/intelligent-chat", methods=["POST"])
def intelligent_chat():
    """Chat endpoint with intent classification and specialized responses"""
    if 'user' not in session:
        return jsonify({"status": "error", "reply": "Please login first."})
    
    try:
        user_message = request.json.get("message", "")
        session_id = request.json.get("session_id")
        language = session.get('language', 'en')
        
        if not user_message.strip():
            return jsonify({"status": "error", "reply": "Please enter a message."})
        
        # ===== SESSION MEMORY =====
        if "history" not in session:
            session["history"] = []
        
        session["history"].append({"role": "user", "content": user_message})
        
        # Save message to database if session_id provided
        if session_id:
            g.cursor.execute(
                "INSERT INTO chat_messages (session_id, role, content) VALUES (%s, %s, %s)",
                (session_id, "user", user_message)
            )
            g.db.commit()
        
        # ===== INTELLIGENT PROCESSING =====
        # Use LawGyan Assistant to process the query
        result = lawgyan_assistant.process_query(user_message, language=language)
        
        reply = result.get('response', 'Unable to process your request.')
        intent = result.get('intent', 'general_conversation')
        
        session["history"].append({"role": "assistant", "content": reply})
        
        # Save assistant response to database if session_id provided
        if session_id:
            g.cursor.execute(
                "INSERT INTO chat_messages (session_id, role, content) VALUES (%s, %s, %s)",
                (session_id, "assistant", reply)
            )
            g.db.commit()
        
        return jsonify({
            "status": "success",
            "reply": reply,
            "intent": intent,
            "intent_name": {
                'legal_question': 'Legal Question',
                'document_analysis': 'Document Analysis',
                'complaint_drafting': 'Complaint/FIR Drafting',
                'legal_process': 'Legal Process Guidance',
                'general_conversation': 'General Conversation'
            }.get(intent, 'General'),
            "confidence": result.get('confidence', 0)
        })
    
    except Exception as e:
        error_msg = str(e)
        if "insufficient_quota" in error_msg or "429" in error_msg:
            return jsonify({
                "status": "error",
                "reply": "I'm sorry, but the Mistral API key has run out of credits or hit its quota limit."
            })
        print(f"Intelligent chat error: {e}")
        return jsonify({"status": "error", "reply": "AI Error: " + error_msg})

# ===== INTENT DETECTION =====
@app.route("/api/detect-intent", methods=["POST"])
def detect_intent():
    """Detect the intent of a user message without generating a response"""
    if 'user' not in session:
        return jsonify({"status": "error", "message": "Please login first"})
    
    try:
        user_message = request.json.get("message", "")
        
        if not user_message.strip():
            return jsonify({"status": "error", "message": "Please provide a message"})
        
        # Classify the intent
        intent = lawgyan_assistant.classify_intent(user_message)
        
        intent_names = {
            'legal_question': 'Legal Question',
            'document_analysis': 'Document Analysis',
            'complaint_drafting': 'Complaint/FIR Drafting',
            'legal_process': 'Legal Process Guidance',
            'general_conversation': 'General Conversation'
        }
        
        return jsonify({
            "status": "success",
            "intent": intent.get('intent', 'general_conversation'),
            "intent_name": intent_names.get(intent.get('intent'), 'General'),
            "confidence": intent.get('confidence', 0),
            "reason": intent.get('reason', '')
        })
    
    except Exception as e:
        print(f"Intent detection error: {e}")
        return jsonify({
            "status": "error",
            "message": str(e)
        })

# ===== LOGOUT =====
@app.route("/logout")
def logout():
    session.pop('user', None)
    session.pop('history', None)  # clear chat memory
    session.pop('language', None)  # clear language preference
    session.pop('current_session_id', None)  # clear current session
    flash("Logged out successfully!", "success")
    return redirect("/")

# ===== HELPER FUNCTION =====
def get_user_id(username):
    g.cursor.execute("SELECT id FROM users WHERE username=%s", (username,))
    user = g.cursor.fetchone()
    return user['id'] if user else None

# ===== CHAT SESSION MANAGEMENT =====

# Get all chat sessions for user
@app.route("/api/sessions", methods=["GET"])
def get_sessions():
    if 'user' not in session:
        return jsonify({"status": "error", "message": "Please login first"})
    
    user_id = get_user_id(session['user'])
    
    g.cursor.execute("""
        SELECT id, session_name, created_at, updated_at 
        FROM chat_sessions 
        WHERE user_id=%s 
        ORDER BY updated_at DESC
    """, (user_id,))
    
    sessions = g.cursor.fetchall()
    return jsonify({"status": "success", "sessions": sessions})

# Create new chat session
@app.route("/api/sessions", methods=["POST"])
def create_session():
    if 'user' not in session:
        return jsonify({"status": "error", "message": "Please login first"})
    
    user_id = get_user_id(session['user'])
    session_name = request.json.get("session_name", f"Chat {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    
    g.cursor.execute(
        "INSERT INTO chat_sessions (user_id, session_name) VALUES (%s, %s)",
        (user_id, session_name)
    )
    g.db.commit()
    
    session_id = g.cursor.lastrowid
    session['current_session_id'] = session_id
    
    return jsonify({"status": "success", "session_id": session_id, "session_name": session_name})

# Load chat session messages
@app.route("/api/sessions/<int:session_id>", methods=["GET"])
def load_session(session_id):
    if 'user' not in session:
        return jsonify({"status": "error", "message": "Please login first"})
    
    user_id = get_user_id(session['user'])
    
    # Verify user owns this session or it's shared with them
    g.cursor.execute("""
        SELECT cs.session_name FROM chat_sessions cs
        WHERE cs.id=%s AND cs.user_id=%s
        UNION
        SELECT cs.session_name FROM chat_sessions cs
        JOIN shared_chats sc ON cs.id=sc.session_id
        WHERE cs.id=%s AND sc.shared_with_user_id=%s
    """, (session_id, user_id, session_id, user_id))
    
    session_data = g.cursor.fetchone()
    if not session_data:
        return jsonify({"status": "error", "message": "Session not found"})
    
    # Get messages
    g.cursor.execute("""
        SELECT role, content, created_at 
        FROM chat_messages 
        WHERE session_id=%s 
        ORDER BY created_at ASC
    """, (session_id,))
    
    messages = g.cursor.fetchall()
    session['current_session_id'] = session_id
    
    return jsonify({"status": "success", "messages": messages, "session_name": session_data['session_name']})

# Save message to session
@app.route("/api/sessions/<int:session_id>/message", methods=["POST"])
def save_message(session_id):
    if 'user' not in session:
        return jsonify({"status": "error", "message": "Please login first"})
    
    role = request.json.get("role", "user")
    content = request.json.get("content", "")
    
    g.cursor.execute(
        "INSERT INTO chat_messages (session_id, role, content) VALUES (%s, %s, %s)",
        (session_id, role, content)
    )
    g.db.commit()
    
    return jsonify({"status": "success", "message_id": g.cursor.lastrowid})

# Delete chat session
@app.route("/api/sessions/<int:session_id>", methods=["DELETE"])
def delete_session(session_id):
    if 'user' not in session:
        return jsonify({"status": "error", "message": "Please login first"})
    
    user_id = get_user_id(session['user'])
    
    g.cursor.execute("SELECT user_id FROM chat_sessions WHERE id=%s", (session_id,))
    session_data = g.cursor.fetchone()
    
    if not session_data or session_data['user_id'] != user_id:
        return jsonify({"status": "error", "message": "Unauthorized"})
    
    g.cursor.execute("DELETE FROM chat_sessions WHERE id=%s", (session_id,))
    g.db.commit()
    
    if session.get('current_session_id') == session_id:
        session.pop('current_session_id', None)
    
    return jsonify({"status": "success", "message": "Session deleted"})

# Rename chat session
@app.route("/api/sessions/<int:session_id>/rename", methods=["POST"])
def rename_session(session_id):
    if 'user' not in session:
        return jsonify({"status": "error", "message": "Please login first"})
    
    user_id = get_user_id(session['user'])
    new_name = request.json.get("session_name", "")
    
    g.cursor.execute("SELECT user_id FROM chat_sessions WHERE id=%s", (session_id,))
    session_data = g.cursor.fetchone()
    
    if not session_data or session_data['user_id'] != user_id:
        return jsonify({"status": "error", "message": "Unauthorized"})
    
    g.cursor.execute("UPDATE chat_sessions SET session_name=%s WHERE id=%s", (new_name, session_id))
    g.db.commit()
    
    return jsonify({"status": "success", "message": "Session renamed"})

# Share chat with other user
@app.route("/api/sessions/<int:session_id>/share", methods=["POST"])
def share_session(session_id):
    if 'user' not in session:
        return jsonify({"status": "error", "message": "Please login first"})
    
    user_id = get_user_id(session['user'])
    shared_with_username = request.json.get("username", "")
    
    # Verify user owns this session
    g.cursor.execute("SELECT user_id FROM chat_sessions WHERE id=%s", (session_id,))
    session_data = g.cursor.fetchone()
    
    if not session_data or session_data['user_id'] != user_id:
        return jsonify({"status": "error", "message": "Unauthorized"})
    
    # Get recipient user ID
    shared_with_user_id = get_user_id(shared_with_username)
    if not shared_with_user_id:
        return jsonify({"status": "error", "message": "User not found"})
    
    # Check if already shared
    g.cursor.execute("""
        SELECT id FROM shared_chats 
        WHERE session_id=%s AND shared_with_user_id=%s
    """, (session_id, shared_with_user_id))
    
    if g.cursor.fetchone():
        return jsonify({"status": "error", "message": "Already shared with this user"})
    
    g.cursor.execute("""
        INSERT INTO shared_chats (session_id, shared_by_user_id, shared_with_user_id)
        VALUES (%s, %s, %s)
    """, (session_id, user_id, shared_with_user_id))
    g.db.commit()
    
    return jsonify({"status": "success", "message": f"Chat shared with {shared_with_username}"})

# Get shared chats
@app.route("/api/shared-chats", methods=["GET"])
def get_shared_chats():
    if 'user' not in session:
        return jsonify({"status": "error", "message": "Please login first"})
    
    user_id = get_user_id(session['user'])
    
    g.cursor.execute("""
        SELECT cs.id, cs.session_name, u.username as shared_by, sc.created_at
        FROM shared_chats sc
        JOIN chat_sessions cs ON sc.session_id=cs.id
        JOIN users u ON sc.shared_by_user_id=u.id
        WHERE sc.shared_with_user_id=%s
        ORDER BY sc.created_at DESC
    """, (user_id,))
    
    shared_chats = g.cursor.fetchall()
    return jsonify({"status": "success", "shared_chats": shared_chats})

# ===== FILE UPLOAD =====

# Upload file to session
@app.route("/api/upload-file", methods=["POST"])
def upload_file():
    """Upload and store file with proper error handling"""
    try:
        if 'user' not in session:
            return jsonify({"status": "error", "message": "Please login first"}), 401
        
        user_id = get_user_id(session['user'])
        session_id = request.form.get("session_id")
        
        # Validate session_id
        if not session_id:
            return jsonify({"status": "error", "message": "session_id is required"}), 400
        
        # Check if file exists in request
        if 'file' not in request.files:
            return jsonify({"status": "error", "message": "No file provided"}), 400
        
        uploaded_file = request.files['file']
        
        # Validate filename
        if uploaded_file.filename == '':
            return jsonify({"status": "error", "message": "No file selected"}), 400
        
        # Validate file extension
        if not allowed_file(uploaded_file.filename):
            return jsonify({
                "status": "error", 
                "message": f"File type not allowed. Allowed: {', '.join(ALLOWED_EXTENSIONS)}"
            }), 400
        
        # Create uploads directory if it doesn't exist
        os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
        
        # Save file with timestamp
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        from werkzeug.utils import secure_filename
        safe_name = secure_filename(uploaded_file.filename)
        safe_filename = f"{timestamp}_{safe_name}"
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], safe_filename)
        
        # Save file to disk
        uploaded_file.save(file_path)
        
        # Verify file was saved
        if not os.path.exists(file_path):
            return jsonify({"status": "error", "message": "Failed to save file to disk"}), 500
        
        print(f"✅ File saved: {file_path}")
        
        # Extract file content
        content = extract_file_content(file_path, uploaded_file.filename)
        
        # Limit content preview to first 500 characters
        content_preview = content[:500] + ('...' if len(content) > 500 else '')
        
        # Get fresh database connection
        db_conn = get_db_connection()
        if db_conn is None:
            return jsonify({"status": "error", "message": "Database connection failed"}), 500
        
        db_cursor = db_conn.cursor(dictionary=True)
        
        try:
            # Save to database
            db_cursor.execute("""
                INSERT INTO uploaded_files (session_id, user_id, filename, file_path)
                VALUES (%s, %s, %s, %s)
            """, (session_id, user_id, uploaded_file.filename, file_path))
            db_conn.commit()
            file_id = db_cursor.lastrowid
            
            print(f"✅ File record saved: ID={file_id}")
            
            return jsonify({
                "status": "success",
                "message": "File uploaded successfully",
                "filename": uploaded_file.filename,
                "file_id": file_id,
                "file_path": file_path,
                "content": content_preview
            }), 200
        finally:
            db_cursor.close()
            if db_conn:
                db_conn.close()
    
    except Exception as e:
        print(f"❌ File upload error: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            "status": "error", 
            "message": f"Upload failed: {str(e)}"
        }), 500

# Get session files
@app.route("/api/sessions/<int:session_id>/files", methods=["GET"])
def get_session_files(session_id):
    if 'user' not in session:
        return jsonify({"status": "error", "message": "Please login first"})
    
    g.cursor.execute("""
        SELECT id, filename, created_at 
        FROM uploaded_files 
        WHERE session_id=%s 
        ORDER BY created_at DESC
    """, (session_id,))
    
    files = g.cursor.fetchall()
    return jsonify({"status": "success", "files": files})

# ===== VOICE & LANGUAGE FEATURES =====

# Get supported languages
@app.route("/api/languages", methods=["GET"])
def get_languages():
    return jsonify({"languages": LANGUAGE_CODES})

# Translate text to target language
@app.route("/api/translate-response", methods=["POST"])
def translate_response():
    if 'user' not in session:
        return jsonify({"status": "error", "message": "Please login first"})
    
    try:
        text = request.json.get("text", "")
        target_language = request.json.get("language", "en")
        
        # If target language is English, return as is
        if target_language == "en":
            return jsonify({"status": "success", "translated_text": text})
        
        # Use OpenAI to translate the response
        translation_prompt = f"""Translate the following legal text to {get_language_name(target_language)}. 
        Keep the legal terms accurate and maintain the original meaning.
        Only provide the translated text, no additional commentary.
        
        Text to translate:
        {text}"""
        
        response = client.chat.complete(
            model="mistral-small-latest",
            messages=[
                {"role": "user", "content": translation_prompt}
            ],
            temperature=0.3,
            max_tokens=2000
        )
        
        translated_text = response.choices[0].message.content.strip()
        return jsonify({"status": "success", "translated_text": translated_text})
    
    except Exception as e:
        print(f"Translation error: {e}")
        return jsonify({"status": "error", "message": str(e)})

# Text-to-Speech API
@app.route("/api/text-to-speech", methods=["POST"])
def text_to_speech_api():
    if 'user' not in session:
        return jsonify({"status": "error", "message": "Please login first"})
    
    text = request.json.get("text", "")
    language = session.get('language', 'en')
    
    try:
        output_file = os.path.join(app.config['UPLOAD_FOLDER'], f"speech_{datetime.now().timestamp()}.mp3")
        voice_processor.text_to_speech(text, language, output_file)
        
        # Return the audio file
        try:
            return send_file(
                output_file,
                mimetype="audio/mpeg",
                as_attachment=True,
                download_name="response.mp3"
            )
        except TypeError:
            # Fallback for older Flask versions
            return send_file(
                output_file,
                mimetype="audio/mpeg",
                as_attachment=True,
                attachment_filename="response.mp3"
            )
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)})

# Speech-to-Text API
@app.route("/api/speech-to-text", methods=["POST"])
def speech_to_text_api():
    if 'user' not in session:
        return jsonify({"status": "error", "message": "Please login first"})
    
    if 'audio' not in request.files:
        return jsonify({"status": "error", "message": "No audio file provided"})
    
    audio_file = request.files['audio']
    language = session.get('language', 'en')
    
    try:
        # Save uploaded audio
        audio_path = os.path.join(app.config['UPLOAD_FOLDER'], f"audio_{datetime.now().timestamp()}.wav")
        audio_file.save(audio_path)
        
        # Convert speech to text
        text = voice_processor.speech_to_text(audio_path, language)
        
        return jsonify({"status": "success", "text": text})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)})

# ===== DOCUMENT PROCESSING =====

# Upload and analyze document
@app.route("/api/upload-document", methods=["POST"])
def upload_document():
    if 'user' not in session:
        return jsonify({"status": "error", "message": "Please login first"})
    
    if 'document' not in request.files:
        return jsonify({"status": "error", "message": "No document provided"})
    
    doc_file = request.files['document']
    
    try:
        # Save document
        doc_path = os.path.join(app.config['UPLOAD_FOLDER'], doc_file.filename)
        doc_file.save(doc_path)
        
        # Extract text
        text = doc_processor.extract_text(doc_path)
        
        # Generate summary
        summary = doc_processor.summarize_document(text)
        
        return jsonify({
            "status": "success",
            "filename": doc_file.filename,
            "text_preview": text[:500],
            "summary": summary
        })
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)})

# ===== CASE LAW SEARCH =====

# Search case law
@app.route("/api/search-case", methods=["POST"])
def search_case():
    if 'user' not in session:
        return jsonify({"status": "error", "message": "Please login first"})
    
    search_query = request.json.get("query", "")
    search_type = request.json.get("type", "name")  # name or subject
    
    try:
        if search_type == "name":
            result = case_search.search_by_name(search_query)
            if result:
                return jsonify({"status": "success", "results": [result]})
        elif search_type == "subject":
            results = case_search.search_by_subject(search_query)
            if results:
                return jsonify({"status": "success", "results": results})
        
        return jsonify({"status": "no_results", "message": "No cases found matching your query"})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)})

# Get all landmark cases
@app.route("/api/landmark-cases", methods=["GET"])
def get_landmark_cases():
    if 'user' not in session:
        return jsonify({"status": "error", "message": "Please login first"})
    
    cases = case_search.get_all_cases()
    return jsonify({"status": "success", "cases": cases})

# ===== LEGAL TEMPLATES =====

# Get available templates
@app.route("/api/templates", methods=["GET"])
def get_templates():
    if 'user' not in session:
        return jsonify({"status": "error", "message": "Please login first"})
    
    templates = template_gen.get_available_templates()
    return jsonify({"status": "success", "templates": templates})

# Generate template
@app.route("/api/generate-template", methods=["POST"])
def generate_template():
    if 'user' not in session:
        return jsonify({"status": "error", "message": "Please login first"})
    
    template_type = request.json.get("type", "")
    values = request.json.get("values", {})
    
    try:
        template = template_gen.generate_template(template_type, **values)
        return jsonify({"status": "success", "template": template})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)})

# ===== QUICK REFERENCE =====

# Search legal references
@app.route("/api/quick-reference", methods=["POST"])
def quick_reference():
    if 'user' not in session:
        return jsonify({"status": "error", "message": "Please login first"})
    
    query = request.json.get("query", "")
    
    try:
        results = quick_ref.search_reference(query)
        if results:
            return jsonify({"status": "success", "results": results})
        return jsonify({"status": "no_results", "message": "No references found"})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)})

# Get specific section details
@app.route("/api/section-details", methods=["POST"])
def section_details():
    if 'user' not in session:
        return jsonify({"status": "error", "message": "Please login first"})
    
    act = request.json.get("act", "")
    section = request.json.get("section", "")
    
    try:
        details = quick_ref.get_section_details(act, section)
        return jsonify({"status": "success", "details": details})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)})

# ===== FAQS =====

# Get all FAQs
@app.route("/api/faqs", methods=["GET"])
def get_faqs():
    if 'user' not in session:
        return jsonify({"status": "error", "message": "Please login first"})
    
    try:
        faqs = get_all_faqs()
        return jsonify({"status": "success", "faqs": faqs})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)})

# Search FAQs
@app.route("/api/faqs/search", methods=["POST"])
def search_faqs_api():
    if 'user' not in session:
        return jsonify({"status": "error", "message": "Please login first"})
    
    query = request.json.get("query", "")
    
    try:
        results = search_faqs(query)
        if results:
            return jsonify({"status": "success", "faqs": results})
        return jsonify({"status": "no_results", "message": "No FAQs found"})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)})

# Get FAQs by category
@app.route("/api/faqs/category/<category>", methods=["GET"])
def get_faqs_by_cat(category):
    if 'user' not in session:
        return jsonify({"status": "error", "message": "Please login first"})
    
    try:
        faqs = get_faqs_by_category(category)
        if faqs:
            return jsonify({"status": "success", "faqs": faqs})
        return jsonify({"status": "no_results", "message": "No FAQs found for this category"})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)})

# Get all FAQ categories
@app.route("/api/faqs/categories", methods=["GET"])
def get_faq_categories():
    if 'user' not in session:
        return jsonify({"status": "error", "message": "Please login first"})
    
    try:
        categories = get_categories()
        return jsonify({"status": "success", "categories": categories})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)})

# Get single FAQ
@app.route("/api/faqs/<int:faq_id>", methods=["GET"])
def get_single_faq(faq_id):
    if 'user' not in session:
        return jsonify({"status": "error", "message": "Please login first"})
    
    try:
        faq = get_faq_by_id(faq_id)
        if faq:
            return jsonify({"status": "success", "faq": faq})
        return jsonify({"status": "error", "message": "FAQ not found"})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)})

# ===== NOTES DOWNLOAD =====
# Generate PDF from notes
@app.route("/api/generate-pdf", methods=["POST"])
def generate_pdf():
    if 'user' not in session:
        return jsonify({"status": "error", "message": "Please login first"}), 401
    
    try:
        from reportlab.lib.pagesizes import letter, A4
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import inch
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
        from reportlab.lib.enums import TA_LEFT, TA_CENTER
        from io import BytesIO
        from datetime import datetime
        
        data = request.json
        content = data.get('content', '')
        filename = data.get('filename', 'notes.pdf')
        
        if not content.strip():
            return jsonify({"status": "error", "message": "Content is empty"}), 400
        
        # Create PDF in memory
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter,
                                rightMargin=0.75*inch,
                                leftMargin=0.75*inch,
                                topMargin=0.75*inch,
                                bottomMargin=0.75*inch)
        
        # Container for PDF elements
        elements = []
        
        # Define styles
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor='#FFD700',
            spaceAfter=30,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        )
        
        content_style = ParagraphStyle(
            'CustomBody',
            parent=styles['BodyText'],
            fontSize=11,
            leading=14,
            alignment=TA_LEFT,
            spaceAfter=12,
            fontName='Helvetica'
        )
        
        meta_style = ParagraphStyle(
            'Meta',
            parent=styles['Normal'],
            fontSize=9,
            textColor='#666666',
            alignment=TA_CENTER,
            spaceAfter=20
        )
        
        # Add title
        elements.append(Paragraph("LawGyan AI - Notes", title_style))
        
        # Add metadata
        elements.append(Paragraph(f"Generated on: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}", meta_style))
        elements.append(Spacer(1, 0.2*inch))
        
        # Add content - split by paragraphs
        for paragraph in content.split('\n'):
            if paragraph.strip():
                elements.append(Paragraph(paragraph, content_style))
            else:
                elements.append(Spacer(1, 0.1*inch))
        
        # Build PDF
        doc.build(elements)
        
        # Get PDF data
        buffer.seek(0)
        
        return send_file(
            buffer,
            mimetype='application/pdf',
            as_attachment=True,
            download_name=filename
        )
    
    except Exception as e:
        print(f"PDF generation error: {e}")
        return jsonify({"status": "error", "message": str(e)}), 500

# ===== GENERATE WORD DOCUMENT =====
@app.route("/api/generate-word", methods=["POST"])
def generate_word():
    if 'user' not in session:
        return jsonify({"status": "error", "message": "Please login first"}), 401
    
    try:
        from docx import Document
        from docx.shared import Pt, RGBColor, Inches
        from docx.enum.text import WD_ALIGN_PARAGRAPH
        from io import BytesIO
        
        data = request.json
        content = data.get('content', '')
        filename = data.get('filename', 'notes.docx')
        
        if not content.strip():
            return jsonify({"status": "error", "message": "Content is empty"}), 400
        
        # Create Word document
        doc = Document()
        
        # Add title
        title = doc.add_paragraph()
        title_run = title.add_run("LawGyan AI - Notes")
        title_run.font.size = Pt(24)
        title_run.font.bold = True
        title_run.font.color.rgb = RGBColor(255, 215, 0)  # Gold color
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        # Add metadata
        meta = doc.add_paragraph()
        meta_run = meta.add_run(f"Generated on: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}")
        meta_run.font.size = Pt(9)
        meta_run.font.italic = True
        meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        doc.add_paragraph()  # Add spacing
        
        # Add content - split by paragraphs
        for paragraph in content.split('\n'):
            if paragraph.strip():
                p = doc.add_paragraph(paragraph)
                p_format = p.paragraph_format
                p_format.space_after = Pt(6)
            else:
                doc.add_paragraph()
        
        # Save to BytesIO
        buffer = BytesIO()
        doc.save(buffer)
        buffer.seek(0)
        
        return send_file(
            buffer,
            mimetype='application/vnd.openxmlformats-officedocument.wordprocessingml.document',
            as_attachment=True,
            download_name=filename
        )
    
    except Exception as e:
        print(f"Word generation error: {e}")
        return jsonify({"status": "error", "message": str(e)}), 500

# ===== LIST UPLOADED FILES =====
@app.route("/api/list-uploaded-files", methods=["GET"])
def list_uploaded_files():
    if 'user' not in session:
        return jsonify({"status": "error", "message": "Please login first"}), 401
    
    try:
        user_id = get_user_id(session['user'])
        session_id = request.args.get('session_id')
        
        if session_id:
            # Get files for specific session
            g.cursor.execute("""
                SELECT id, filename, file_path, upload_date 
                FROM uploaded_files 
                WHERE user_id=%s AND session_id=%s 
                ORDER BY upload_date DESC
            """, (user_id, session_id))
        else:
            # Get all files for user
            g.cursor.execute("""
                SELECT id, filename, file_path, upload_date, session_id 
                FROM uploaded_files 
                WHERE user_id=%s 
                ORDER BY upload_date DESC
            """, (user_id,))
        
        files = g.cursor.fetchall()
        
        return jsonify({
            "status": "success",
            "files": files,
            "count": len(files) if files else 0
        })
    
    except Exception as e:
        print(f"List files error: {e}")
        return jsonify({"status": "error", "message": str(e)}), 500

# ===== DOWNLOAD UPLOADED FILE =====
@app.route("/api/download-file/<int:file_id>", methods=["GET"])
def download_file(file_id):
    if 'user' not in session:
        return jsonify({"status": "error", "message": "Please login first"}), 401
    
    try:
        user_id = get_user_id(session['user'])
        
        # Verify file belongs to user
        g.cursor.execute("""
            SELECT filename, file_path 
            FROM uploaded_files 
            WHERE id=%s AND user_id=%s
        """, (file_id, user_id))
        
        file_data = g.cursor.fetchone()
        
        if not file_data:
            return jsonify({"status": "error", "message": "File not found"}), 404
        
        file_path = file_data['file_path']
        filename = file_data['filename']
        
        if not os.path.exists(file_path):
            return jsonify({"status": "error", "message": "File not found on disk"}), 404
        
        try:
            return send_file(
                file_path,
                as_attachment=True,
                download_name=filename
            )
        except TypeError:
            # Fallback for older Flask versions
            return send_file(
                file_path,
                as_attachment=True,
                attachment_filename=filename
            )
    
    except Exception as e:
        print(f"Download error: {e}")
        return jsonify({"status": "error", "message": str(e)}), 500

# ===== DELETE UPLOADED FILE =====
@app.route("/api/delete-file/<int:file_id>", methods=["POST"])
def delete_file(file_id):
    if 'user' not in session:
        return jsonify({"status": "error", "message": "Please login first"}), 401
    
    try:
        user_id = get_user_id(session['user'])
        
        # Verify file belongs to user
        g.cursor.execute("""
            SELECT file_path 
            FROM uploaded_files 
            WHERE id=%s AND user_id=%s
        """, (file_id, user_id))
        
        file_data = g.cursor.fetchone()
        
        if not file_data:
            return jsonify({"status": "error", "message": "File not found"}), 404
        
        file_path = file_data['file_path']
        
        # Delete from database
        g.cursor.execute("DELETE FROM uploaded_files WHERE id=%s", (file_id,))
        g.db.commit()
        
        # Delete from disk
        if os.path.exists(file_path):
            os.remove(file_path)
        
        return jsonify({"status": "success", "message": "File deleted successfully"})
    
    except Exception as e:
        print(f"Delete error: {e}")
        return jsonify({"status": "error", "message": str(e)}), 500

# ===== TRANSLATION ENDPOINTS (LibreTranslate Integration) =====
@app.route("/api/translate", methods=["POST"])
def translate_content():
    """Translate text or content using LibreTranslate"""
    try:
        data = request.json
        text = data.get('text', '')
        target_lang = data.get('target_lang', 'en')
        source_lang = data.get('source_lang', 'en')
        
        if not text.strip():
            return jsonify({"status": "error", "message": "No text to translate"}), 400
        
        translate_service = get_translate_service()
        translated_text = translate_service.translate_text(
            text, source_lang, target_lang
        )
        
        return jsonify({
            "status": "success",
            "original": text,
            "translated": translated_text,
            "source_lang": source_lang,
            "target_lang": target_lang
        })
    
    except Exception as e:
        print(f"Translation error: {e}")
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route("/api/translate-json", methods=["POST"])
def translate_json():
    """Translate entire JSON content (for UI strings)"""
    try:
        data = request.json
        content = data.get('content', {})
        target_lang = data.get('target_lang', 'en')
        source_lang = data.get('source_lang', 'en')
        
        if not content:
            return jsonify({"status": "error", "message": "No content to translate"}), 400
        
        translate_service = get_translate_service()
        translated_content = translate_service.translate_json_content(
            content, target_lang, source_lang
        )
        
        return jsonify({
            "status": "success",
            "translated_content": translated_content,
            "source_lang": source_lang,
            "target_lang": target_lang
        })
    
    except Exception as e:
        print(f"JSON translation error: {e}")
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route("/api/supported-languages", methods=["GET"])
def supported_languages():
    """Get list of supported languages"""
    try:
        translate_service = get_translate_service()
        languages = translate_service.get_supported_languages()
        
        return jsonify({
            "status": "success",
            "languages": languages
        })
    
    except Exception as e:
        print(f"Get languages error: {e}")
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route("/api/set-language", methods=["POST"])
def set_language():
    """Set user's preferred language"""
    try:
        data = request.json
        language = data.get('language', 'en')
        
        # Store language preference in session
        session['preferred_language'] = language
        
        # If user is logged in, also store in database
        if 'user' in session:
            user_id = get_user_id(session['user'])
            g.cursor.execute(
                "UPDATE users SET preferred_language=%s WHERE id=%s",
                (language, user_id)
            )
            g.db.commit()
        
        return jsonify({
            "status": "success",
            "message": f"Language set to {language}",
            "language": language
        })
    
    except Exception as e:
        print(f"Set language error: {e}")
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route("/api/get-language", methods=["GET"])
def get_language():
    """Get user's preferred language"""
    try:
        # First check session
        preferred_lang = session.get('preferred_language', 'en')
        
        # If user is logged in, check database
        if 'user' in session:
            user_id = get_user_id(session['user'])
            g.cursor.execute(
                "SELECT preferred_language FROM users WHERE id=%s",
                (user_id,)
            )
            result = g.cursor.fetchone()
            if result and result.get('preferred_language'):
                preferred_lang = result['preferred_language']
        
        return jsonify({
            "status": "success",
            "language": preferred_lang
        })
    
    except Exception as e:
        print(f"Get language error: {e}")
        return jsonify({"status": "error", "message": str(e)}), 500

# ===== RAG + MISTRAL AI ENDPOINTS =====

@app.route("/api/rag-query", methods=["POST"])
def rag_query():
    """Query using RAG + Mistral AI for legal questions"""
    if 'user' not in session:
        return jsonify({"status": "error", "message": "Please login first"}), 401
    
    if not rag_pipeline:
        return jsonify({
            "status": "error",
            "message": "RAG system not initialized. Please ensure MISTRAL_API_KEY is set in .env"
        }), 503
    
    try:
        question = request.json.get('question', '').strip()
        session_id = request.json.get('session_id')
        top_k = request.json.get('top_k', 5)
        temperature = request.json.get('temperature', 0.2)
        
        if not question:
            return jsonify({"status": "error", "message": "Question cannot be empty"}), 400
        
        # Save user question to database if session_id provided
        if session_id:
            g.cursor.execute(
                "INSERT INTO chat_messages (session_id, role, content) VALUES (%s, %s, %s)",
                (session_id, "user", question)
            )
            g.db.commit()
        
        # Get RAG answer with sources
        print(f"\n📝 Processing RAG query: {question[:60]}...\n")
        result = rag_pipeline.answer_question(question, top_k=top_k, temperature=temperature)
        
        # Save assistant response to database if session_id provided
        if session_id:
            g.cursor.execute(
                "INSERT INTO chat_messages (session_id, role, content) VALUES (%s, %s, %s)",
                (session_id, "assistant", result['response'])
            )
            g.db.commit()
        
        return jsonify({
            "status": "success",
            "question": result['question'],
            "response": result['response'],
            "sources": result.get('sources', []),
            "references": result.get('references', []),
            "quality_score": result.get('quality_score', 0.0),
            "model": "Mistral AI + RAG",
            "retrieved_documents": len(result.get('sources', []))
        })
    
    except Exception as e:
        print(f"❌ RAG query error: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({
            "status": "error",
            "message": f"RAG query failed: {str(e)}"
        }), 500

@app.route("/api/rag-status", methods=["GET"])
def rag_status():
    """Check RAG + Mistral AI system status"""
    try:
        return jsonify({
            "status": "success",
            "rag_enabled": RAG_MISTRAL_ENABLED,
            "rag_initialized": rag_pipeline is not None,
            "system_status": "ready" if rag_pipeline else "not initialized",
            "model": "Mistral AI",
            "retrieval_db": "FAISS",
            "embedding_model": "sentence-transformers/all-MiniLM-L6-v2",
            "chunk_size": 500,
            "top_k_default": 5,
            "temperature_default": 0.2,
            "details": {
                "rag_modules_available": RAG_MISTRAL_ENABLED,
                "rag_pipeline_created": rag_pipeline is not None,
                "system_ready_for_queries": rag_pipeline is not None
            }
        })
    
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500

@app.route("/api/rag-configure", methods=["POST"])
def rag_configure():
    """Reconfigure RAG system (reload documents, rebuild index)"""
    if 'user' not in session:
        return jsonify({"status": "error", "message": "Please login first"}), 401
    
    if not RAG_MISTRAL_ENABLED:
        return jsonify({
            "status": "error",
            "message": "RAG system dependencies not available"
        }), 503
    
    try:
        global rag_pipeline
        
        print("\n⏳ Reconfiguring RAG + Mistral AI System...\n")
        
        # Reload documents
        doc_loader = initialize_legal_documents()
        documents_list = [(doc.name, doc.content) for doc in doc_loader.documents]
        
        # Rebuild RAG system
        rag_system = initialize_rag_system(documents_list)
        
        # Reinitialize Mistral pipeline
        rag_pipeline = initialize_mistral_rag_pipeline(rag_system)
        
        if rag_pipeline:
            print("✅ RAG + Mistral AI System reconfigured successfully!\n")
            return jsonify({
                "status": "success",
                "message": "RAG system reconfigured successfully",
                "documents_loaded": len(documents_list),
                "system_ready": True
            })
        else:
            print("❌ Failed to reconfigure Mistral RAG pipeline\n")
            return jsonify({
                "status": "error",
                "message": "Failed to reinitialize Mistral RAG pipeline"
            }), 500
    
    except Exception as e:
        print(f"❌ Error reconfiguring RAG + Mistral: {e}\n")
        import traceback
        traceback.print_exc()
        return jsonify({
            "status": "error",
            "message": f"Configuration failed: {str(e)}"
        }), 500

@app.route("/api/rag-stream", methods=["POST"])
def rag_stream():
    """Stream RAG query response for real-time display"""
    if 'user' not in session:
        return jsonify({"status": "error", "message": "Please login first"}), 401
    
    if not rag_pipeline:
        return jsonify({
            "status": "error",
            "message": "RAG system not initialized"
        }), 503
    
    try:
        question = request.json.get('question', '').strip()
        temperature = request.json.get('temperature', 0.2)
        
        if not question:
            return jsonify({"status": "error", "message": "Question cannot be empty"}), 400
        
        def generate():
            """Generate streaming response"""
            try:
                # Get retrieved documents first
                context = rag_pipeline.rag_system.retrieve_context(question, top_k=5)
                
                # retrieve_context returns string, extract sources from retrieve() for metadata
                sources_list = []
                if rag_pipeline.rag_system.retrieve:
                    retrieve_results = rag_pipeline.rag_system.retrieve(question, top_k=5)
                    sources_list = [r.get('source', 'Unknown') for r in retrieve_results]
                
                yield f"data: {json.dumps({'type': 'sources_count', 'count': len(sources_list)})}\n\n"
                
                # Stream the response from Mistral
                for chunk in rag_pipeline.mistral_assistant.stream_response(question, context, temperature=temperature):
                    yield f"data: {json.dumps({'type': 'chunk', 'content': chunk})}\n\n"
                
                # Send final metadata
                yield f"data: {json.dumps({'type': 'complete', 'sources': sources_list})}\n\n"
            
            except Exception as e:
                print(f"Stream generation error: {e}")
                yield f"data: {json.dumps({'type': 'error', 'message': str(e)})}\n\n"
        
        return Response(generate(), mimetype='text/event-stream')
    
    except Exception as e:
        print(f"Stream endpoint error: {e}")
        return jsonify({"status": "error", "message": str(e)}), 500

# ===== RAG TEST ENDPOINT (No Login Required) =====
@app.route("/api/test-rag", methods=["POST"])
def test_rag():
    """Test RAG + Mistral without authentication (for testing)"""
    if not rag_pipeline:
        return jsonify({
            "status": "error",
            "message": "RAG system not initialized"
        }), 503
    
    try:
        question = request.json.get('question', '').strip()
        
        if not question:
            return jsonify({"status": "error", "message": "Question cannot be empty"}), 400
        
        print(f"\n🧪 TEST QUERY: {question}\n")
        result = rag_pipeline.answer_question(question, top_k=5, temperature=0.2)
        
        return jsonify({
            "status": "success",
            "question": result['question'],
            "response": result['response'],
            "sources": result.get('sources', []),
            "references": result.get('references', []),
            "quality_score": result.get('quality_score', 0.0),
            "model": "Mistral AI + RAG",
            "retrieved_documents": len(result.get('sources', []))
        })
    
    except Exception as e:
        print(f"❌ Test RAG error: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({
            "status": "error",
            "message": f"Test failed: {str(e)}"
        }), 500

# ===== RUN =====
if __name__ == "__main__":
    app.run(debug=True)
