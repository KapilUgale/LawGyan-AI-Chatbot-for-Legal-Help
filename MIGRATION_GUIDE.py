"""
Migration Guide: Converting app.py from raw MySQL to Flask-SQLAlchemy

This file shows examples of how to use the models.py with your Flask app.
You can either:
1. Keep using raw MySQL (current approach) - No changes needed
2. Gradually migrate to SQLAlchemy models for better ORM support
3. Use both approaches side by side
"""

# ============================================================
# OPTION 1: QUICK START - Initialize Flask-SQLAlchemy
# ============================================================

from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from models import db, User, ChatSession, ChatMessage, SharedChat, UploadedFile, ChatHistory, UploadedDocument
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

# Configure database
app.config['SQLALCHEMY_DATABASE_URI'] = (
    f"mysql+pymysql://{os.getenv('DB_USER', 'root')}:"
    f"{os.getenv('DB_PASSWORD', '')}@"
    f"{os.getenv('DB_HOST', 'localhost')}/"
    f"{os.getenv('DB_NAME', 'user_management')}"
)
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize database
db.init_app(app)

# Create tables
with app.app_context():
    db.create_all()
    print("✅ All tables created/verified")


# ============================================================
# OPTION 2: EXAMPLE USAGE PATTERNS
# ============================================================

# Example 1: Create a new user
def create_user_example():
    """Create a new user"""
    with app.app_context():
        new_user = User(
            full_name='John Doe',
            email='john@example.com',
            username='johndoe',
            preferred_language='en'
        )
        new_user.set_password('secure_password')
        
        db.session.add(new_user)
        db.session.commit()
        
        print(f"✅ User created: {new_user.username}")
        return new_user.id


# Example 2: Query a user
def query_user_example():
    """Find a user by email"""
    with app.app_context():
        user = User.query.filter_by(email='john@example.com').first()
        
        if user:
            print(f"✅ Found user: {user.username}")
            return user
        else:
            print("❌ User not found")
            return None


# Example 3: Create a chat session
def create_session_example():
    """Create a new chat session for a user"""
    with app.app_context():
        user = User.query.filter_by(username='johndoe').first()
        
        if user:
            session = ChatSession(
                user_id=user.id,
                session_name='Legal Consultation #1'
            )
            db.session.add(session)
            db.session.commit()
            
            print(f"✅ Session created: {session.id}")
            return session.id
        
        return None


# Example 4: Add a chat message
def add_message_example():
    """Add a message to a session"""
    with app.app_context():
        session = ChatSession.query.first()
        
        if session:
            message = ChatMessage(
                session_id=session.id,
                role='user',
                content='What are my rights as a tenant?'
            )
            db.session.add(message)
            db.session.commit()
            
            print(f"✅ Message added: {message.id}")
            return message.id
        
        return None


# Example 5: Get user's chat history
def get_user_history_example():
    """Retrieve all chat history for a user"""
    with app.app_context():
        user = User.query.filter_by(username='johndoe').first()
        
        if user:
            history = ChatHistory.query.filter_by(user_id=user.id).all()
            print(f"✅ Found {len(history)} history records")
            
            for record in history:
                print(f"  - Query: {record.query[:50]}...")
            
            return history
        
        return []


# Example 6: Share a chat session
def share_session_example():
    """Share a chat session between two users"""
    with app.app_context():
        user1 = User.query.filter_by(username='johndoe').first()
        user2 = User.query.filter_by(username='janedoe').first()
        session = ChatSession.query.first()
        
        if user1 and user2 and session:
            shared_chat = SharedChat(
                session_id=session.id,
                shared_by_user_id=user1.id,
                shared_with_user_id=user2.id
            )
            db.session.add(shared_chat)
            db.session.commit()
            
            print(f"✅ Session shared: user1 -> user2")
            return shared_chat.id
        
        return None


# Example 7: Upload a file
def upload_file_example():
    """Record an uploaded file"""
    with app.app_context():
        session = ChatSession.query.first()
        user = User.query.filter_by(username='johndoe').first()
        
        if session and user:
            file = UploadedFile(
                session_id=session.id,
                user_id=user.id,
                filename='legal_document.pdf',
                file_path='uploads/legal_document.pdf'
            )
            db.session.add(file)
            db.session.commit()
            
            print(f"✅ File recorded: {file.filename}")
            return file.id
        
        return None


# ============================================================
# OPTION 3: CONVERTING EXISTING app.py FUNCTIONS
# ============================================================

# OLD WAY (with raw MySQL):
"""
# In your current app.py
conn, cursor = get_cursor()
cursor.execute(
    "INSERT INTO users (full_name, email, username, password, is_active) 
     VALUES (%s,%s,%s,%s,%s)",
    (full_name, email, username, password_hash, 1)
)
conn.commit()
"""

# NEW WAY (with SQLAlchemy):
"""
new_user = User(
    full_name=full_name,
    email=email,
    username=username,
    is_active=1
)
new_user.set_password(raw_password)  # Automatic hashing
db.session.add(new_user)
db.session.commit()
"""


# ============================================================
# OPTION 4: HYBRID APPROACH - BOTH RAW MYSQL AND SQLAlchemy
# ============================================================

# You can use both simultaneously:

def hybrid_example():
    """Example of using both approaches"""
    
    with app.app_context():
        # SQLAlchemy approach
        user = User.query.filter_by(email='john@example.com').first()
        
        if user:
            # Raw MySQL for complex queries
            from database import get_db_connection
            conn = get_db_connection()
            cursor = conn.cursor(dictionary=True)
            
            cursor.execute(
                "SELECT * FROM chat_messages WHERE session_id = %s LIMIT 10",
                (1,)
            )
            messages = cursor.fetchall()
            
            print(f"✅ Found {len(messages)} messages")
            
            cursor.close()
            conn.close()


# ============================================================
# OPTION 5: COMMON QUERIES WITH SQLAlchemy
# ============================================================

class QueryExamples:
    """Common query patterns"""
    
    @staticmethod
    def find_user_by_email(email):
        """Find user by email"""
        return User.query.filter_by(email=email).first()
    
    @staticmethod
    def get_user_sessions(user_id):
        """Get all sessions for a user"""
        return ChatSession.query.filter_by(user_id=user_id).all()
    
    @staticmethod
    def get_session_messages(session_id):
        """Get all messages in a session"""
        return ChatMessage.query.filter_by(session_id=session_id).order_by(
            ChatMessage.created_at
        ).all()
    
    @staticmethod
    def get_users_who_shared_session(session_id):
        """Get all users who shared a particular session"""
        shared = SharedChat.query.filter_by(session_id=session_id).all()
        return [User.query.get(s.shared_with_user_id) for s in shared]
    
    @staticmethod
    def get_user_chat_history(user_id, limit=50):
        """Get chat history for a user with limit"""
        return ChatHistory.query.filter_by(user_id=user_id)\
            .order_by(ChatHistory.created_at.desc())\
            .limit(limit)\
            .all()
    
    @staticmethod
    def get_recent_sessions(user_id, limit=10):
        """Get recent chat sessions"""
        return ChatSession.query.filter_by(user_id=user_id)\
            .order_by(ChatSession.updated_at.desc())\
            .limit(limit)\
            .all()
    
    @staticmethod
    def count_user_messages(user_id):
        """Count total messages for a user"""
        sessions = ChatSession.query.filter_by(user_id=user_id).all()
        total = 0
        for session in sessions:
            total += ChatMessage.query.filter_by(session_id=session.id).count()
        return total
    
    @staticmethod
    def delete_user_cascade(user_id):
        """Delete user and all related data (CASCADE)"""
        user = User.query.get(user_id)
        if user:
            db.session.delete(user)
            db.session.commit()
            return True
        return False


# ============================================================
# OPTION 6: FLASK ROUTES WITH SQLAlchemy
# ============================================================

# Example route using SQLAlchemy
@app.route('/register', methods=['POST'])
def register():
    """Register a new user"""
    from flask import request, jsonify
    
    data = request.get_json()
    
    # Check if user already exists
    if User.query.filter_by(email=data['email']).first():
        return jsonify({'error': 'Email already registered'}), 400
    
    # Create new user
    user = User(
        full_name=data['full_name'],
        email=data['email'],
        username=data['username'],
        preferred_language=data.get('language', 'en')
    )
    user.set_password(data['password'])
    
    db.session.add(user)
    db.session.commit()
    
    return jsonify({
        'message': 'User registered successfully',
        'user_id': user.id
    }), 201


@app.route('/login', methods=['POST'])
def login():
    """Login user"""
    from flask import request, jsonify, session
    
    data = request.get_json()
    user = User.query.filter_by(email=data['email']).first()
    
    if not user or not user.check_password(data['password']):
        return jsonify({'error': 'Invalid credentials'}), 401
    
    # Update last login
    user.last_login = db.func.now()
    db.session.commit()
    
    # Set session
    session['user_id'] = user.id
    
    return jsonify({
        'message': 'Login successful',
        'user_id': user.id,
        'username': user.username
    }), 200


@app.route('/chat/new', methods=['POST'])
def new_chat_session():
    """Create new chat session"""
    from flask import request, jsonify, session
    
    user_id = session.get('user_id')
    data = request.get_json()
    
    if not user_id:
        return jsonify({'error': 'Not authenticated'}), 401
    
    new_session = ChatSession(
        user_id=user_id,
        session_name=data.get('session_name', 'New Chat')
    )
    
    db.session.add(new_session)
    db.session.commit()
    
    return jsonify({
        'session_id': new_session.id,
        'created_at': new_session.created_at.isoformat()
    }), 201


# ============================================================
# MIGRATION INSTRUCTIONS
# ============================================================

"""
TO MIGRATE FROM RAW MYSQL TO SQLAlchemy:

1. Replace imports:
   OLD: from database import get_db_connection
   NEW: from models import db, User, ChatSession, ...

2. Replace connection code:
   OLD: conn, cursor = get_cursor()
   NEW: (no needed - db.session handles it)

3. Replace INSERT statements:
   OLD: cursor.execute("INSERT INTO users ...")
   NEW: db.session.add(user_object)
        db.session.commit()

4. Replace SELECT statements:
   OLD: cursor.execute("SELECT * FROM users WHERE ...")
   NEW: User.query.filter_by(...).first()

5. Replace DELETE statements:
   OLD: cursor.execute("DELETE FROM ...")
   NEW: db.session.delete(object)
        db.session.commit()

6. Add this after app initialization:
   with app.app_context():
       db.create_all()

BENEFITS:
✅ Automatic SQL injection prevention
✅ Automatic password hashing (with models)
✅ Relationships management
✅ Query helpers (first, all, count, filter, etc)
✅ Cascade delete support
✅ Easier testing
"""

if __name__ == '__main__':
    with app.app_context():
        # Create all tables
        db.create_all()
        print("✅ Database initialized")
        
        # Optional: Run examples
        # create_user_example()
        # query_user_example()
        # create_session_example()
    
    app.run(debug=True)
