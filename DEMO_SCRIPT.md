# ProctorTrack Demo Script

## Demo Flow (2-3 minutes)

### 1. Introduction (30 seconds)
"Welcome to ProctorTrack - a comprehensive video proctoring system for online interviews that detects focus loss and unauthorized objects in real-time."

### 2. Starting an Interview (30 seconds)
- Navigate to homepage
- Enter candidate name: "John Doe"
- Select interview type: "Technical Interview"
- Click "Start Interview"
- Show camera permission request

### 3. Real-time Detection Demo (90 seconds)

#### Focus Detection:
- **Normal state**: Show candidate looking at screen
- **Face absence**: Move away from camera for 10+ seconds
- **Multiple faces**: Have someone else appear in frame
- **Focus loss**: Look away from screen for 5+ seconds

#### Object Detection:
- **Phone detection**: Hold up a mobile phone
- **Book detection**: Show a book or notebook
- **Other devices**: Show laptop, headphones, etc.

#### Real-time Alerts:
- Show alerts appearing in top-right corner
- Demonstrate alert dismissal
- Show event logging in alert panel

### 4. Reporting Features (30 seconds)
- End the interview session
- Navigate to Reports page
- Show session list with integrity scores
- Click "View Report" to show:
  - Candidate information
  - Final integrity score (e.g., 75/100)
  - Event breakdown
  - Risk level assessment

### 5. Key Features Highlight (30 seconds)
"ProctorTrack provides:
- ✅ Real-time focus detection (5-second threshold)
- ✅ Face absence monitoring (10-second threshold)
- ✅ Multiple face detection
- ✅ Object detection (phones, books, devices)
- ✅ Audio analysis for background voices
- ✅ Comprehensive reporting with integrity scoring
- ✅ Video recording capabilities
- ✅ Real-time alerts for interviewers"

## Demo Tips
1. Have good lighting for better face detection
2. Use a clean background
3. Have props ready (phone, book, etc.)
4. Practice the flow beforehand
5. Show both candidate and interviewer perspectives

## Sample Violations to Demonstrate
1. Look away for 6 seconds → "Focus loss extended" alert
2. Leave camera view for 12 seconds → "Face absent too long" alert
3. Have someone walk behind → "Multiple faces detected" alert
4. Hold up phone → "Unauthorized object: phone detected" alert
5. Show book → "Unauthorized object: book detected" alert

## Expected Results
- Integrity Score: ~70-80/100 (after demonstrations)
- Multiple event types logged
- Real-time alerts triggered
- Professional report generated