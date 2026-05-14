#!/usr/bin/env python3
"""
LawGyan Database Setup Script
This script creates/initializes the user_management database with all required tables.
Usage: python setup_database.py
"""

import mysql.connector
from mysql.connector import Error
import sys
import argparse
from datetime import datetime

# Database Configuration
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
    'database': 'user_management'
}

# SQL Statements for creating tables
CREATE_TABLES_SQL = [
    # Users table
    """
    CREATE TABLE IF NOT EXISTS users (
        id INT PRIMARY KEY AUTO_INCREMENT,
        full_name VARCHAR(255) NOT NULL,
        email VARCHAR(255) UNIQUE NOT NULL,
        username VARCHAR(255) UNIQUE NOT NULL,
        password VARCHAR(500) NOT NULL,
        is_active INT DEFAULT 1,
        preferred_language VARCHAR(10) DEFAULT 'en',
        last_login TIMESTAMP NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        INDEX idx_email (email),
        INDEX idx_username (username),
        INDEX idx_created_at (created_at)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    
    # Chat Sessions table
    """
    CREATE TABLE IF NOT EXISTS chat_sessions (
        id INT PRIMARY KEY AUTO_INCREMENT,
        user_id INT NOT NULL,
        session_name VARCHAR(255),
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
        INDEX idx_user_id (user_id),
        INDEX idx_created_at (created_at)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    
    # Chat Messages table
    """
    CREATE TABLE IF NOT EXISTS chat_messages (
        id INT PRIMARY KEY AUTO_INCREMENT,
        session_id INT NOT NULL,
        role VARCHAR(20),
        content LONGTEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (session_id) REFERENCES chat_sessions(id) ON DELETE CASCADE,
        INDEX idx_session_id (session_id),
        INDEX idx_created_at (created_at)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    
    # Shared Chats table
    """
    CREATE TABLE IF NOT EXISTS shared_chats (
        id INT PRIMARY KEY AUTO_INCREMENT,
        session_id INT NOT NULL,
        shared_by_user_id INT NOT NULL,
        shared_with_user_id INT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (session_id) REFERENCES chat_sessions(id) ON DELETE CASCADE,
        FOREIGN KEY (shared_by_user_id) REFERENCES users(id) ON DELETE CASCADE,
        FOREIGN KEY (shared_with_user_id) REFERENCES users(id) ON DELETE CASCADE,
        INDEX idx_session_id (session_id),
        INDEX idx_shared_by (shared_by_user_id),
        INDEX idx_shared_with (shared_with_user_id)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    
    # Uploaded Files table
    """
    CREATE TABLE IF NOT EXISTS uploaded_files (
        id INT PRIMARY KEY AUTO_INCREMENT,
        session_id INT NOT NULL,
        user_id INT NOT NULL,
        filename VARCHAR(255),
        file_path VARCHAR(500),
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (session_id) REFERENCES chat_sessions(id) ON DELETE CASCADE,
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
        INDEX idx_session_id (session_id),
        INDEX idx_user_id (user_id),
        INDEX idx_created_at (created_at)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    
    # Chat History table
    """
    CREATE TABLE IF NOT EXISTS chat_history (
        id INT PRIMARY KEY AUTO_INCREMENT,
        user_id INT NOT NULL,
        query TEXT NOT NULL,
        response LONGTEXT NOT NULL,
        intent VARCHAR(50),
        language VARCHAR(10),
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        quality_score FLOAT,
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
        INDEX idx_user_id (user_id),
        INDEX idx_created_at (created_at)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    
    # Uploaded Documents table
    """
    CREATE TABLE IF NOT EXISTS uploaded_documents (
        id INT PRIMARY KEY AUTO_INCREMENT,
        user_id INT NOT NULL,
        file_name VARCHAR(255) NOT NULL,
        file_path VARCHAR(255) NOT NULL,
        file_type VARCHAR(20),
        file_size INT,
        analysis TEXT,
        uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
        INDEX idx_user_id (user_id),
        INDEX idx_uploaded_at (uploaded_at)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """
]

TABLE_NAMES = [
    'users',
    'chat_sessions',
    'chat_messages',
    'shared_chats',
    'uploaded_files',
    'chat_history',
    'uploaded_documents'
]


def print_header():
    """Print welcome header"""
    print("\n" + "="*60)
    print("  LawGyan AI Chatbot - Database Setup Script")
    print("="*60 + "\n")


def print_section(title):
    """Print section header"""
    print(f"\n📦 {title}")
    print("-" * 60)


def create_database(config):
    """Create the user_management database if it doesn't exist"""
    try:
        # Connect without specifying database (to create it)
        temp_config = config.copy()
        temp_config.pop('database', None)
        
        conn = mysql.connector.connect(**temp_config)
        cursor = conn.cursor()
        
        print_section("Creating Database")
        
        # Create database
        cursor.execute("CREATE DATABASE IF NOT EXISTS user_management")
        print("✅ Database 'user_management' created/verified")
        
        cursor.close()
        conn.close()
        return True
        
    except Error as e:
        print(f"❌ Error creating database: {e}")
        return False


def create_tables(config):
    """Create all required tables"""
    try:
        conn = mysql.connector.connect(**config)
        cursor = conn.cursor()
        
        print_section("Creating Tables")
        
        for i, sql in enumerate(CREATE_TABLES_SQL, 1):
            cursor.execute(sql)
            table_name = TABLE_NAMES[i-1]
            print(f"✅ Table {i}/7 - '{table_name}' created/verified")
        
        conn.commit()
        cursor.close()
        conn.close()
        
        print("\n✅ All tables created successfully!")
        return True
        
    except Error as e:
        print(f"❌ Error creating tables: {e}")
        return False


def verify_tables(config):
    """Verify all tables were created"""
    try:
        conn = mysql.connector.connect(**config)
        cursor = conn.cursor()
        
        print_section("Verifying Tables")
        
        # Get all tables
        cursor.execute("""
            SELECT TABLE_NAME 
            FROM INFORMATION_SCHEMA.TABLES 
            WHERE TABLE_SCHEMA = %s
            ORDER BY TABLE_NAME
        """, (config['database'],))
        
        tables = [row[0] for row in cursor.fetchall()]
        
        print("Tables in database:")
        for table in tables:
            if table in TABLE_NAMES:
                print(f"✅ {table}")
            else:
                print(f"⚠️  {table} (extra table)")
        
        # Get table structure
        print("\nTable Structure Summary:")
        for table in TABLE_NAMES:
            cursor.execute(f"DESC {table}")
            columns = cursor.fetchall()
            print(f"\n📋 {table.upper()} ({len(columns)} columns):")
            for col in columns:
                print(f"   - {col[0]}: {col[1]}")
        
        cursor.close()
        conn.close()
        
        return len(tables) >= len(TABLE_NAMES)
        
    except Error as e:
        print(f"❌ Error verifying tables: {e}")
        return False


def get_database_stats(config):
    """Display database statistics"""
    try:
        conn = mysql.connector.connect(**config)
        cursor = conn.cursor()
        
        print_section("Database Statistics")
        
        # Count rows in each table
        for table in TABLE_NAMES:
            cursor.execute(f"SELECT COUNT(*) FROM {table}")
            count = cursor.fetchone()[0]
            print(f"📊 {table}: {count} rows")
        
        # Get database size
        cursor.execute("""
            SELECT 
                ROUND(SUM(data_length + index_length) / 1024 / 1024, 2) as size_mb
            FROM information_schema.tables 
            WHERE table_schema = %s
        """, (config['database'],))
        
        size = cursor.fetchone()[0] or 0
        print(f"\n💾 Total Database Size: {size} MB")
        
        cursor.close()
        conn.close()
        
    except Error as e:
        print(f"⚠️  Could not retrieve statistics: {e}")


def clear_database(config, confirm=True):
    """Clear all data from tables (but keep structure)"""
    if confirm:
        response = input("\n⚠️  WARNING: This will DELETE all data in tables!\nContinue? (yes/no): ").strip().lower()
        if response != 'yes':
            print("❌ Operation cancelled")
            return False
    
    try:
        conn = mysql.connector.connect(**config)
        cursor = conn.cursor()
        
        print_section("Clearing Data")
        
        # Disable foreign key checks temporarily
        cursor.execute("SET FOREIGN_KEY_CHECKS = 0")
        
        for table in TABLE_NAMES:
            cursor.execute(f"TRUNCATE TABLE {table}")
            print(f"✅ Cleared {table}")
        
        # Re-enable foreign key checks
        cursor.execute("SET FOREIGN_KEY_CHECKS = 1")
        
        conn.commit()
        cursor.close()
        conn.close()
        
        print("✅ All data cleared successfully!")
        return True
        
    except Error as e:
        print(f"❌ Error clearing data: {e}")
        return False


def main():
    """Main execution function"""
    parser = argparse.ArgumentParser(
        description='LawGyan Database Setup Script',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python setup_database.py                    # Create database and tables
  python setup_database.py --verify           # Verify setup and show stats
  python setup_database.py --clear            # Clear all data
  python setup_database.py --host localhost   # Custom database host
  python setup_database.py --user myuser      # Custom database user
        """
    )
    
    parser.add_argument('--host', default='localhost', help='Database host (default: localhost)')
    parser.add_argument('--user', default='root', help='Database user (default: root)')
    parser.add_argument('--password', default='', help='Database password (default: empty)')
    parser.add_argument('--verify', action='store_true', help='Verify setup and show statistics')
    parser.add_argument('--clear', action='store_true', help='Clear all data from tables')
    parser.add_argument('--stats', action='store_true', help='Show database statistics only')
    
    args = parser.parse_args()
    
    # Update config with command line arguments
    config = DB_CONFIG.copy()
    config['host'] = args.host
    config['user'] = args.user
    config['password'] = args.password
    
    print_header()
    
    try:
        # Create database
        if not create_database(config):
            print("❌ Failed to create database")
            sys.exit(1)
        
        # Create tables
        if not create_tables(config):
            print("❌ Failed to create tables")
            sys.exit(1)
        
        # Verify
        if not verify_tables(config):
            print("⚠️  Some tables may not have been created correctly")
        
        # Show stats
        get_database_stats(config)
        
        # Handle additional options
        if args.verify:
            print("\n✅ Database setup verified successfully!")
        
        if args.clear:
            clear_database(config)
        
        if args.stats:
            get_database_stats(config)
        
        print("\n" + "="*60)
        print("✅ Setup completed successfully!")
        print("="*60 + "\n")
        
        print("Next steps:")
        print("1. Update config.py with your database credentials")
        print("2. Run your Flask application with: python app.py")
        print("3. Access the application at http://localhost:5000\n")
        
    except KeyboardInterrupt:
        print("\n\n❌ Setup cancelled by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
