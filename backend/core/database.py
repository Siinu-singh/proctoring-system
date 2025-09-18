import sqlite3
import uuid
from datetime import datetime
import json

def init_db():
    conn = sqlite3.connect('proctoring.db')
    cursor = conn.cursor()
    
    # Create sessions table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS sessions (
            id TEXT PRIMARY KEY,
            candidate_name TEXT NOT NULL,
            interview_type TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            status TEXT DEFAULT 'active'
        )
    ''')
    
    # Create events table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT NOT NULL,
            event_type TEXT NOT NULL,
            description TEXT,
            timestamp TIMESTAMP,
            severity INTEGER DEFAULT 1,
            FOREIGN KEY (session_id) REFERENCES sessions (id)
        )
    ''')
    
    conn.commit()
    conn.close()

def create_session(candidate_name, interview_type):
    session_id = str(uuid.uuid4())
    conn = sqlite3.connect('proctoring.db')
    cursor = conn.cursor()
    
    cursor.execute(
        "INSERT INTO sessions (id, candidate_name, interview_type) VALUES (?, ?, ?)",
        (session_id, candidate_name, interview_type)
    )
    
    conn.commit()
    conn.close()
    return session_id

def log_event(session_id, event_type, description, timestamp, severity=1):
    conn = sqlite3.connect('proctoring.db')
    cursor = conn.cursor()
    
    cursor.execute(
        "INSERT INTO events (session_id, event_type, description, timestamp, severity) VALUES (?, ?, ?, ?, ?)",
        (session_id, event_type, description, timestamp, severity)
    )
    
    conn.commit()
    conn.close()

def get_session_report(session_id):
    conn = sqlite3.connect('proctoring.db')
    cursor = conn.cursor()
    
    # Get session info
    cursor.execute("SELECT * FROM sessions WHERE id = ?", (session_id,))
    session = cursor.fetchone()
    
    if not session:
        conn.close()
        return {"error": "Session not found"}
    
    # Get all events
    cursor.execute("SELECT * FROM events WHERE session_id = ? ORDER BY timestamp", (session_id,))
    events = cursor.fetchall()
    
    conn.close()
    
    # Calculate integrity score
    integrity_score = 100
    event_counts = {
        'focus_loss': 0,
        'face_absence': 0,
        'multiple_faces': 0,
        'unauthorized_object': 0
    }
    
    for event in events:
        event_type = event[2]
        if event_type in event_counts:
            event_counts[event_type] += 1
    
    # Deduct points
    integrity_score -= event_counts['focus_loss'] * 5
    integrity_score -= event_counts['face_absence'] * 15
    integrity_score -= event_counts['multiple_faces'] * 20
    integrity_score -= event_counts['unauthorized_object'] * 10
    
    integrity_score = max(0, integrity_score)
    
    return {
        "session_id": session[0],
        "candidate_name": session[1],
        "interview_type": session[2],
        "created_at": session[3],
        "status": session[4],
        "integrity_score": integrity_score,
        "event_summary": event_counts,
        "total_events": len(events),
        "events": [
            {
                "id": event[0],
                "type": event[2],
                "description": event[3],
                "timestamp": event[4],
                "severity": event[5]
            }
            for event in events
        ]
    }