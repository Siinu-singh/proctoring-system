# ProctorTrack - Video Interview Proctoring System

🎯 **Objective**: Build a video proctoring system that detects whether a candidate is focused during an online interview and flags unauthorized items.

## ✅ Core Features Implemented

### Focus Detection
- ✅ Detects if candidate not looking at screen for >5 seconds
- ✅ Detects if no face present for >10 seconds  
- ✅ Detects multiple faces in frame
- ✅ Eye closure/drowsiness detection (bonus)
- ✅ All events logged with timestamps

### Object Detection
- ✅ Mobile phone detection
- ✅ Books/paper notes detection
- ✅ Electronic devices (laptop, headphones, etc.)
- ✅ Real-time flagging and logging

### Interview Interface
- ✅ Simple web page for interviewer to see candidate video
- ✅ Video recording/storage capability
- ✅ Real-time detection alerts (bonus)
- ✅ Live event monitoring

### Backend & Database
- ✅ SQLite database for storing logs
- ✅ FastAPI REST APIs for reports
- ✅ Session management

### Reporting System
- ✅ Candidate name & interview duration
- ✅ Focus loss count & suspicious events
- ✅ **Integrity Score = 100 - deductions**
- ✅ PDF/JSON report generation
- ✅ Risk level assessment

### Bonus Features
- ✅ Audio detection (background voices)
- ✅ Real-time alerts for interviewer
- ✅ Drowsiness detection
- ✅ Video recording

## Tech Stack

- **Frontend**: Next.js 13, React 18, WebRTC
- **Backend**: FastAPI, OpenCV, MediaPipe, YOLO
- **Database**: SQLite with proper schema
- **AI/ML**: MediaPipe, OpenCV, Ultralytics YOLO

## Installation & Setup

### Backend Setup
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

### Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

## Usage

1. Start the backend server (runs on http://localhost:8000)
2. Start the frontend (runs on http://localhost:3000)
3. Open the interview interface
4. Grant camera permissions
5. Start the proctored interview session

## API Endpoints

- `POST /api/start-session` - Start new interview session
- `POST /api/process-frame` - Process video frame for detection
- `GET /api/session/{id}/report` - Get proctoring report
- `GET /api/sessions` - List all sessions

## Detection Capabilities

- Face presence/absence detection
- Eye gaze direction tracking
- Multiple face detection
- Object detection (phones, books, devices)
- Real-time event logging with timestamps

## 📊 Scoring System

**Integrity Score = 100 - deductions:**
- Focus Loss: -5 points each
- Focus Loss Extended (>5s): -10 points  
- Face Absence: -15 points each
- Face Absence Extended (>10s): -20 points
- Multiple Faces: -20 points each
- Unauthorized Objects: -10 points each
- Drowsiness: -8 points each
- Audio Violations: -5 points each
- Paper Rustling: -3 points each
- Typing Sounds: -2 points each

**Risk Levels:**
- 90-100: LOW (Green)
- 70-89: MEDIUM (Yellow)  
- 50-69: HIGH (Orange)
- 0-49: CRITICAL (Red)