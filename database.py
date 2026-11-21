import sqlite3
import os
import hashlib
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), 'neuroexplorer.db')

def get_db_connection():
    """Returns a robust SQLite connection with WAL mode and foreign keys enabled."""
    conn = sqlite3.connect(DB_PATH, timeout=10.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA foreign_keys=ON;")
    conn.execute("PRAGMA busy_timeout=5000;")
    return conn

# Alias for backwards compatibility
get_db = get_db_connection

def hash_password(password):
    return hashlib.sha256(password.encode('utf-8')).hexdigest()

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 1. Users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            age INTEGER NOT NULL,
            grade_level TEXT,
            school_name TEXT,
            parent_contact TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # 2. Assessments table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS assessments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            assessment_code TEXT UNIQUE NOT NULL,
            user_id INTEGER NOT NULL,
            memory_score INTEGER DEFAULT 0,
            memory_max INTEGER DEFAULT 25,
            attention_score INTEGER DEFAULT 0,
            attention_max INTEGER DEFAULT 25,
            perception_score INTEGER DEFAULT 0,
            perception_max INTEGER DEFAULT 25,
            logic_score INTEGER DEFAULT 0,
            logic_max INTEGER DEFAULT 25,
            overall_score INTEGER DEFAULT 0,
            session_duration_minutes INTEGER DEFAULT 11,
            assessment_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            report_generated_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            status TEXT DEFAULT 'completed',
            FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
        )
    ''')
    
    # 3. Test Details table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS test_details (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            assessment_id INTEGER NOT NULL,
            test_type TEXT NOT NULL,
            raw_score INTEGER,
            accuracy REAL,
            avg_speed_sec REAL,
            targets_hit INTEGER,
            distractions INTEGER,
            questions_completed INTEGER,
            total_questions INTEGER,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (assessment_id) REFERENCES assessments (id) ON DELETE CASCADE
        )
    ''')
    
    conn.commit()

    # Seed initial user if not present (as shown in PDF Fig 6.3 & Fig 6.8)
    cursor.execute('SELECT id FROM users WHERE email = ?', ('rutujwagh@gmail.com',))
    existing_user = cursor.fetchone()
    if not existing_user:
        cursor.execute('''
            INSERT INTO users (full_name, email, password_hash, age, grade_level, school_name, parent_contact, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            'rutuj kamlakar wagh',
            'rutujwagh@gmail.com',
            hash_password('password123'),
            8,
            '7th',
            'St. Xavier High School',
            '+91 9876543210',
            '2025-10-01 10:00:00'
        ))
        user_id = cursor.lastrowid

        cursor.execute('''
            INSERT INTO assessments (
                assessment_code, user_id, memory_score, memory_max,
                attention_score, attention_max, perception_score, perception_max,
                logic_score, logic_max, overall_score, session_duration_minutes,
                assessment_date, report_generated_date, status
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            'NE-000002',
            user_id,
            12, 25,
            22, 25,
            25, 25,
            22, 25,
            87,
            11,
            '2025-10-02 06:38:58',
            '2025-10-11 15:55:19',
            'completed'
        ))
        assessment_id = cursor.lastrowid

        # Seed detailed metrics for the 4 tests
        cursor.execute('''
            INSERT INTO test_details (assessment_id, test_type, raw_score, accuracy, avg_speed_sec, targets_hit, distractions, questions_completed, total_questions)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (assessment_id, 'memory', 12, 85.0, 1.4, 0, 0, 12, 15))

        cursor.execute('''
            INSERT INTO test_details (assessment_id, test_type, raw_score, accuracy, avg_speed_sec, targets_hit, distractions, questions_completed, total_questions)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (assessment_id, 'attention', 22, 100.0, 0.85, 24, 0, 3, 3))

        cursor.execute('''
            INSERT INTO test_details (assessment_id, test_type, raw_score, accuracy, avg_speed_sec, targets_hit, distractions, questions_completed, total_questions)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (assessment_id, 'perception', 25, 100.0, 1.1, 0, 0, 20, 20))

        cursor.execute('''
            INSERT INTO test_details (assessment_id, test_type, raw_score, accuracy, avg_speed_sec, targets_hit, distractions, questions_completed, total_questions)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (assessment_id, 'logic', 22, 92.0, 1.6, 0, 0, 18, 18))

        conn.commit()

    conn.close()

# Database Helper Functions
def get_user_by_email(email):
    conn = get_db_connection()
    user = conn.execute('SELECT * FROM users WHERE email = ?', (email,)).fetchone()
    conn.close()
    return user

def get_user_by_id(user_id):
    conn = get_db_connection()
    user = conn.execute('SELECT * FROM users WHERE id = ?', (user_id,)).fetchone()
    conn.close()
    return user

def create_user(full_name, email, password, age, grade_level=None, school_name=None, parent_contact=None):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO users (full_name, email, password_hash, age, grade_level, school_name, parent_contact)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (full_name, email, hash_password(password), int(age), grade_level, school_name, parent_contact))
    conn.commit()
    user_id = cursor.lastrowid
    conn.close()
    return user_id

def get_user_assessments(user_id):
    conn = get_db_connection()
    assessments = conn.execute('''
        SELECT * FROM assessments WHERE user_id = ? ORDER BY id DESC
    ''', (user_id,)).fetchall()
    conn.close()
    return assessments

def get_latest_assessment(user_id):
    conn = get_db_connection()
    assessment = conn.execute('''
        SELECT * FROM assessments WHERE user_id = ? ORDER BY id DESC LIMIT 1
    ''', (user_id,)).fetchone()
    conn.close()
    return assessment

def get_assessment_by_code(code):
    conn = get_db_connection()
    assessment = conn.execute('''
        SELECT * FROM assessments WHERE assessment_code = ?
    ''', (code,)).fetchone()
    conn.close()
    return assessment

if __name__ == '__main__':
    init_db()
    print("Database verified and initialized successfully.")
