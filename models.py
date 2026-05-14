"""
SQLAlchemy Models for LawGyan AI Chatbot
This file contains all database models compatible with Flask-SQLAlchemy db.create_all()
"""

from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

# Initialize SQLAlchemy
db = SQLAlchemy()


class User(db.Model):
    """User model for authentication and user management"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(255), nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    username = db.Column(db.String(255), unique=True, nullable=False, index=True)
    password = db.Column(db.String(500), nullable=False)
    is_active = db.Column(db.Integer, default=1)
    preferred_language = db.Column(db.String(10), default='en')
    last_login = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    
    # Relationships
    chat_sessions = db.relationship('ChatSession', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    chat_history = db.relationship('ChatHistory', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    uploaded_documents = db.relationship('UploadedDocument', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    uploaded_files = db.relationship('UploadedFile', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    shared_by = db.relationship('SharedChat', foreign_keys='SharedChat.shared_by_user_id', 
                                backref='shared_by_user', lazy='dynamic', cascade='all, delete-orphan')
    shared_with = db.relationship('SharedChat', foreign_keys='SharedChat.shared_with_user_id',
                                  backref='shared_with_user', lazy='dynamic', cascade='all, delete-orphan')
    
    def set_password(self, password):
        """Hash and set password"""
        self.password = generate_password_hash(password)
    
    def check_password(self, password):
        """Check if provided password matches hash"""
        return check_password_hash(self.password, password)
    
    def __repr__(self):
        return f'<User {self.username}>'


class ChatSession(db.Model):
    """Chat session model for grouping chat messages"""
    __tablename__ = 'chat_sessions'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
    session_name = db.Column(db.String(255))
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    chat_messages = db.relationship('ChatMessage', backref='session', lazy='dynamic', cascade='all, delete-orphan')
    shared_chats = db.relationship('SharedChat', backref='session', lazy='dynamic', cascade='all, delete-orphan')
    uploaded_files = db.relationship('UploadedFile', backref='session', lazy='dynamic', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<ChatSession {self.id} - {self.session_name}>'


class ChatMessage(db.Model):
    """Individual chat message model"""
    __tablename__ = 'chat_messages'
    
    id = db.Column(db.Integer, primary_key=True)
    session_id = db.Column(db.Integer, db.ForeignKey('chat_sessions.id', ondelete='CASCADE'), 
                          nullable=False, index=True)
    role = db.Column(db.String(20))  # 'user' or 'assistant'
    content = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    
    def __repr__(self):
        return f'<ChatMessage {self.id} - {self.role}>'


class SharedChat(db.Model):
    """Model for sharing chat sessions between users"""
    __tablename__ = 'shared_chats'
    
    id = db.Column(db.Integer, primary_key=True)
    session_id = db.Column(db.Integer, db.ForeignKey('chat_sessions.id', ondelete='CASCADE'), 
                          nullable=False, index=True)
    shared_by_user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), 
                                 nullable=False, index=True)
    shared_with_user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), 
                                   nullable=False, index=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<SharedChat {self.id}>'


class UploadedFile(db.Model):
    """Model for files uploaded in chat sessions"""
    __tablename__ = 'uploaded_files'
    
    id = db.Column(db.Integer, primary_key=True)
    session_id = db.Column(db.Integer, db.ForeignKey('chat_sessions.id', ondelete='CASCADE'), 
                          nullable=False, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), 
                       nullable=False, index=True)
    filename = db.Column(db.String(255))
    file_path = db.Column(db.String(500))
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    
    def __repr__(self):
        return f'<UploadedFile {self.id} - {self.filename}>'


class ChatHistory(db.Model):
    """Chat history model for tracking all user interactions"""
    __tablename__ = 'chat_history'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), 
                       nullable=False, index=True)
    query = db.Column(db.Text, nullable=False)
    response = db.Column(db.Text)
    intent = db.Column(db.String(50))
    language = db.Column(db.String(10), default='en')
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    quality_score = db.Column(db.Float)
    
    def __repr__(self):
        return f'<ChatHistory {self.id}>'


class UploadedDocument(db.Model):
    """Model for documents uploaded by users"""
    __tablename__ = 'uploaded_documents'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), 
                       nullable=False, index=True)
    file_name = db.Column(db.String(255), nullable=False)
    file_path = db.Column(db.String(255), nullable=False)
    file_type = db.Column(db.String(20))
    file_size = db.Column(db.Integer)
    analysis = db.Column(db.Text)
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    
    def __repr__(self):
        return f'<UploadedDocument {self.id} - {self.file_name}>'
