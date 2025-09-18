from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
try:
    import cv2
    import numpy as np
except ImportError:
    print("OpenCV/NumPy not available")
    cv2 = None
    np = None
import base64
from datetime import datetime
import sqlite3
import json
try:
    from models.detection import FocusDetector, ObjectDetector
    from models.database import init_db, create_session, log_event, get_session_report, get_all_sessions
    from models.audio_detector import AudioDetector
    from models.video_recorder import VideoRecorder
    from models.report_generator import ReportGenerator
    from models.integrity_calculator import IntegrityCalculator
except ImportError as e:
    print(f"Import error: {e}")
    class FocusDetector:
        def detect(self, frame): return {'face_detected': True, 'looking_at_screen': True, 'multiple_faces': False, 'face_count': 1}
    class ObjectDetector:
        def detect(self, frame): return {'detected_objects': []}
    class AudioDetector:
        def detect_audio_events(self, data): return []
    class VideoRecorder:
        def start_recording(self, id): return True
        def stop_recording(self): pass
        def get_recording_info(self, id): return []
    class ReportGenerator:
        def generate_comprehensive_report(self, id, fmt): return None
    def init_db(): pass
    def create_session(name, type): return "test-session"
    def log_event(id, type, desc, time): pass
    def get_session_report(id): return {'session_id': id, 'candidate_name': 'Test', 'interview_type': 'test', 'created_at': '2025-01-01', 'status': 'active', 'integrity_score': 100, 'event_summary': {}, 'total_events': 0, 'events': []}
    def get_all_sessions(): return []
from pydantic import BaseModel

app = FastAPI(title="ProctorTrack API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize detectors and services
focus_detector = FocusDetector()
object_detector = ObjectDetector()
audio_detector = AudioDetector()
video_recorder = VideoRecorder()
report_generator = ReportGenerator()
integrity_calculator = IntegrityCalculator()

# Initialize database
init_db()

class SessionStart(BaseModel):
    candidate_name: str
    interview_type: str

class FrameData(BaseModel):
    session_id: str
    frame_data: str
    timestamp: str

class AudioData(BaseModel):
    session_id: str
    audio_data: str
    timestamp: str

class ReportRequest(BaseModel):
    session_id: str
    format_type: str = "json"  # json, pdf, csv

def _log_focus_events(session_id: str, timestamp: str, focus_results: dict):
    """Helper function to log all focus-related events."""
    events = []
    if not focus_results['face_detected']:
        log_event(session_id, 'face_absence', 'No face detected', timestamp)
        events.append('No face detected')
    
    if focus_results.get('face_absent_too_long', False):
        log_event(session_id, 'face_absence_extended', 'Face absent for >10 seconds', timestamp)
        events.append('Face absent for >10 seconds')
    
    if focus_results['multiple_faces']:
        log_event(session_id, 'multiple_faces', f"{focus_results['face_count']} faces detected", timestamp)
        events.append(f"Multiple faces: {focus_results['face_count']}")
    
    if not focus_results['looking_at_screen']:
        log_event(session_id, 'focus_loss', 'Looking away from screen', timestamp)
        events.append('Looking away from screen')
    
    if focus_results.get('drowsy', False):
        log_event(session_id, 'drowsiness', 'Candidate appears drowsy', timestamp)
        events.append('Drowsiness detected')
    
    if focus_results.get('eyes_closed', False):
        log_event(session_id, 'eyes_closed', 'Eyes closed detected', timestamp)
        events.append('Eyes closed')
    
    if focus_results.get('focus_lost_too_long', False):
        log_event(session_id, 'focus_loss_extended', 'Looking away for >5 seconds', timestamp)
        events.append('Looking away for >5 seconds')
    
    return events

def _log_object_events(session_id: str, timestamp: str, object_results: dict):
    """Helper function to log all object detection events."""
    events = []
    for obj in object_results['detected_objects']:
        description = f"{obj['class']} detected"
        log_event(session_id, 'unauthorized_object', description, timestamp)
        events.append(f"Unauthorized object: {obj['class']}")
    return events

@app.post("/api/start-session")
async def start_session(session_data: SessionStart):
    session_id = create_session(session_data.candidate_name, session_data.interview_type)
    return {"session_id": session_id, "status": "started"}

@app.post("/api/process-frame")
async def process_frame(frame_data: FrameData):
    try:
        # Decode base64 image
        image_data = base64.b64decode(frame_data.frame_data.split(',')[1])
        nparr = np.frombuffer(image_data, np.uint8)
        frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        # Process frame for focus detection
        focus_results = focus_detector.detect(frame)
        
        # Process frame for object detection
        object_results = object_detector.detect(frame)
        
        # Log events using helper functions
        focus_events = _log_focus_events(frame_data.session_id, frame_data.timestamp, focus_results)
        object_events = _log_object_events(frame_data.session_id, frame_data.timestamp, object_results)
        
        events = focus_events + object_events
        
        return {
            "focus_results": focus_results,
            "object_results": object_results,
            "events": events,
            "timestamp": frame_data.timestamp,
            "detection_summary": {
                "face_detected": focus_results['face_detected'],
                "looking_at_screen": focus_results['looking_at_screen'],
                "objects_detected": len(object_results['detected_objects']),
                "drowsy": focus_results.get('drowsy', False),
                "multiple_faces": focus_results['multiple_faces']
            }
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/session/{session_id}/report")
async def get_report(session_id: str):
    report_data = get_session_report(session_id)
    if not report_data:
        raise HTTPException(status_code=404, detail="Session not found")
    
    # Calculate integrity score
    score, event_counts = integrity_calculator.calculate_score(report_data['events'])
    risk_level = integrity_calculator.get_risk_level(score)
    
    # Enhanced report
    report = {
        **report_data,
        'integrity_score': score,
        'event_summary': event_counts,
        'total_events': len(report_data['events']),
        'risk_level': risk_level
    }
    
    return report

@app.get("/api/sessions")
async def get_sessions():
    """Retrieves a list of all past sessions."""
    return get_all_sessions()

@app.post("/api/process-audio")
async def process_audio(audio_data: AudioData):
    """Process audio data for background voice detection"""
    try:
        audio_bytes = base64.b64decode(audio_data.audio_data)
        
        # Detect audio events
        audio_events = audio_detector.detect_audio_events(audio_bytes)
        
        # Log audio events
        for event in audio_events:
            log_event(
                audio_data.session_id, 
                event['type'], 
                event['description'], 
                audio_data.timestamp
            )
        
        return {
            "audio_events": audio_events,
            "timestamp": audio_data.timestamp
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/start-recording/{session_id}")
async def start_recording(session_id: str):
    """Start video recording for a session"""
    try:
        success = video_recorder.start_recording(session_id)
        return {"recording_started": success, "session_id": session_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/stop-recording")
async def stop_recording():
    """Stop video recording"""
    try:
        video_recorder.stop_recording()
        return {"recording_stopped": True}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/generate-report")
async def generate_comprehensive_report(report_request: ReportRequest):
    """Generate comprehensive report in specified format"""
    try:
        filename = report_generator.generate_comprehensive_report(
            report_request.session_id, 
            report_request.format_type
        )
        
        if filename:
            return {
                "report_generated": True,
                "filename": filename,
                "format": report_request.format_type
            }
        else:
            raise HTTPException(status_code=404, detail="Session not found or report generation failed")
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/session/{session_id}/recordings")
async def get_session_recordings(session_id: str):
    """Get recording information for a session"""
    try:
        recordings = video_recorder.get_recording_info(session_id)
        return {"recordings": recordings}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)