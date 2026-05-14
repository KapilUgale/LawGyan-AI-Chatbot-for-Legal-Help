import sys
try:
    sys.stdout.reconfigure(encoding="utf-8")
except:
    pass
import mysql.connector
from mysql.connector import Error

# Database configuration
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
    'database': 'user_management'
}

def init_database():
    """Initialize all required database tables"""
    try:
        conn = mysql.connector.connect(
            host=DB_CONFIG['host'],
            user=DB_CONFIG['user'],
            password=DB_CONFIG['password'],
            database=DB_CONFIG['database']
        )
        cursor = conn.cursor()
        
        # Create users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INT PRIMARY KEY AUTO_INCREMENT,
                full_name VARCHAR(255) NOT NULL,
                email VARCHAR(255) UNIQUE NOT NULL,
                username VARCHAR(255) UNIQUE NOT NULL,
                password VARCHAR(500) NOT NULL,
                is_active INT DEFAULT 1,
                preferred_language VARCHAR(10) DEFAULT 'en',
                last_login TIMESTAMP NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Add preferred_language column if it doesn't exist
        try:
            cursor.execute('''
                ALTER TABLE users ADD COLUMN preferred_language VARCHAR(10) DEFAULT 'en'
            ''')
        except mysql.connector.Error as e:
            if e.errno != 1060:  # 1060 = Duplicate column name
                print(f"Warning: Failed to add preferred_language column: {e}")
        
        # Create chat_sessions table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS chat_sessions (
                id INT PRIMARY KEY AUTO_INCREMENT,
                user_id INT NOT NULL,
                session_name VARCHAR(255),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        ''')
        
        # Create chat_messages table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS chat_messages (
                id INT PRIMARY KEY AUTO_INCREMENT,
                session_id INT NOT NULL,
                role VARCHAR(20),
                content LONGTEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (session_id) REFERENCES chat_sessions(id) ON DELETE CASCADE
            )
        ''')
        
        # Create shared_chats table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS shared_chats (
                id INT PRIMARY KEY AUTO_INCREMENT,
                session_id INT NOT NULL,
                shared_by_user_id INT NOT NULL,
                shared_with_user_id INT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (session_id) REFERENCES chat_sessions(id) ON DELETE CASCADE,
                FOREIGN KEY (shared_by_user_id) REFERENCES users(id) ON DELETE CASCADE,
                FOREIGN KEY (shared_with_user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        ''')
        
        # Create uploaded_files table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS uploaded_files (
                id INT PRIMARY KEY AUTO_INCREMENT,
                session_id INT NOT NULL,
                user_id INT NOT NULL,
                filename VARCHAR(255),
                file_path VARCHAR(500),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (session_id) REFERENCES chat_sessions(id) ON DELETE CASCADE,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        ''')
        
        conn.commit()
        cursor.close()
        conn.close()
        print("✅ Database tables initialized successfully!")
        return True
    except Error as e:
        print(f"❌ Database initialization error: {e}")
        return False

def get_db_connection():
    """Create and return a new database connection"""
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        return conn
    except Error as e:
        print(f"Connection error: {e}")
        return None

if __name__ == '__main__':
    init_database()
