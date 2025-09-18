import sqlite3
import uuid
from datetime import datetime

DB_NAME = 'proctoring.db'

def get_db_connection():
    """Creates a database connection with a row factory for dict-like access."""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initializes the database and creates tables if they don't exist."""
    conn = get_db_connection()
    cursor = conn.cursor()
    # Create sessions table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS sessions (
            id TEXT PRIMARY KEY,
            candidate_name TEXT NOT NULL,
            interview_type TEXT,
            created_at TEXT NOT NULL,
            status TEXT DEFAULT 'started'
        )
    ''')
    # Create events table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT NOT NULL,
            event_type TEXT NOT NULL,
            description TEXT,
            timestamp TEXT NOT NULL,
            FOREIGN KEY (session_id) REFERENCES sessions (id)
        )
    ''')
    conn.commit()
    conn.close()

def create_session(candidate_name: str, interview_type: str) -> str:
    """Creates a new session and returns its ID."""
    session_id = str(uuid.uuid4())
    created_at = datetime.now().isoformat()
    conn = get_db_connection()
    conn.execute(
        "INSERT INTO sessions (id, candidate_name, interview_type, created_at) VALUES (?, ?, ?, ?)",
        (session_id, candidate_name, interview_type, created_at)
    )
    conn.commit()
    conn.close()
    return session_id

def log_event(session_id: str, event_type: str, description: str, timestamp: str):
    """Logs a detected event for a specific session."""
    conn = get_db_connection()
    conn.execute(
        "INSERT INTO events (session_id, event_type, description, timestamp) VALUES (?, ?, ?, ?)",
        (session_id, event_type, description, timestamp)
    )
    conn.commit()
    conn.close()

def get_all_sessions():
    """Retrieves all sessions from the database."""
    conn = get_db_connection()
    sessions = conn.execute("SELECT * FROM sessions ORDER BY created_at DESC").fetchall()
    conn.close()
    return [dict(session) for session in sessions]

def get_session_report(session_id: str):
    """Retrieves all data needed for a session report."""
    conn = get_db_connection()
    session_info = conn.execute("SELECT * FROM sessions WHERE id = ?", (session_id,)).fetchone()
    if not session_info:
        conn.close()
        return None

    events = conn.execute("SELECT * FROM events WHERE session_id = ? ORDER BY timestamp ASC", (session_id,)).fetchall()
    conn.close()
    
    return {
        "session_info": dict(session_info),
        "events": [dict(event) for event in events]
    }