# ProctorTrack Demo Guide

## Demo Video Script (2-3 minutes)

### Introduction (30 seconds)
"Welcome to ProctorTrack, a comprehensive video proctoring system for online interviews. This system uses advanced computer vision to monitor candidate behavior and detect suspicious activities in real-time."

### Features Demonstration (90 seconds)

#### 1. Session Setup (15 seconds)
- Show the clean, professional landing page
- Enter candidate name and select interview type
- Start the interview session

#### 2. Real-time Monitoring (45 seconds)
- **Focus Detection**: 
  - Look away from camera to trigger "Looking away" alert
  - Cover face to demonstrate "No face detected"
  - Have multiple people in frame for "Multiple faces detected"

- **Object Detection**:
  - Show phone to trigger "Phone detected" alert
  - Hold up a book to demonstrate "Book detected"
  - Show other electronic devices

#### 3. Live Dashboard (15 seconds)
- Point out real-time statistics
- Show integrity score decreasing with violations
- Highlight alert panel with timestamped events

#### 4. Reporting System (15 seconds)
- End the interview session
- Navigate to comprehensive report
- Show detailed event log and final integrity score
- Demonstrate report download functionality

### Technical Highlights (30 seconds)
"Built with Next.js frontend and Python FastAPI backend, using MediaPipe for face detection and YOLO for object recognition. The system provides real-time processing with SQLite database for reliable event logging."

### Conclusion (30 seconds)
"ProctorTrack ensures interview integrity through automated monitoring, providing detailed reports and maintaining candidate privacy. Perfect for remote hiring processes."

## Demo Tips

1. **Lighting**: Ensure good lighting for better face detection
2. **Camera**: Use a stable camera position
3. **Objects**: Have test objects ready (phone, book, etc.)
4. **Multiple People**: Have someone available to demonstrate multiple face detection
5. **Network**: Ensure stable internet connection for smooth demo

## Key Points to Highlight

- ✅ Real-time detection and alerts
- ✅ Comprehensive reporting with integrity scoring
- ✅ Professional, clean interface
- ✅ Automated event logging with timestamps
- ✅ Easy setup and deployment
- ✅ Privacy-focused design
- ✅ Scalable architecture