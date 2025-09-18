try:
    import cv2
except ImportError:
    cv2 = None
import os
import time
from datetime import datetime
import threading
import queue

class VideoRecorder:
    def __init__(self, output_dir="recordings"):
        self.output_dir = output_dir
        self.recording = False
        self.video_writer = None
        self.frame_queue = queue.Queue()
        self.recording_thread = None
        
        # Create output directory if it doesn't exist
        os.makedirs(output_dir, exist_ok=True)
    
    def start_recording(self, session_id, fps=10, resolution=(640, 480)):
        """Start recording video for a session"""
        if self.recording or not cv2:
            return False
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{self.output_dir}/session_{session_id}_{timestamp}.mp4"
        
        # Initialize video writer
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        self.video_writer = cv2.VideoWriter(filename, fourcc, fps, resolution)
        
        if not self.video_writer.isOpened():
            print(f"Error: Could not open video writer for {filename}")
            return False
        
        self.recording = True
        self.recording_thread = threading.Thread(target=self._recording_worker)
        self.recording_thread.start()
        
        print(f"✅ Started recording: {filename}")
        return True
    
    def add_frame(self, frame):
        """Add a frame to the recording queue"""
        if self.recording and not self.frame_queue.full():
            try:
                # Resize frame if needed
                frame_resized = cv2.resize(frame, (640, 480))
                self.frame_queue.put(frame_resized, block=False)
            except queue.Full:
                pass  # Skip frame if queue is full
    
    def stop_recording(self):
        """Stop recording and save the video file"""
        if not self.recording:
            return
        
        self.recording = False
        
        # Wait for recording thread to finish
        if self.recording_thread:
            self.recording_thread.join(timeout=5)
        
        # Release video writer
        if self.video_writer:
            self.video_writer.release()
            self.video_writer = None
        
        print("✅ Recording stopped and saved")
    
    def _recording_worker(self):
        """Worker thread for writing frames to video file"""
        while self.recording or not self.frame_queue.empty():
            try:
                frame = self.frame_queue.get(timeout=1)
                if self.video_writer and self.video_writer.isOpened():
                    self.video_writer.write(frame)
                self.frame_queue.task_done()
            except queue.Empty:
                continue
            except Exception as e:
                print(f"Recording error: {e}")
                break
    
    def get_recording_info(self, session_id):
        """Get information about recordings for a session"""
        recordings = []
        for filename in os.listdir(self.output_dir):
            if filename.startswith(f"session_{session_id}") and filename.endswith(".mp4"):
                filepath = os.path.join(self.output_dir, filename)
                file_size = os.path.getsize(filepath)
                creation_time = os.path.getctime(filepath)
                
                recordings.append({
                    'filename': filename,
                    'filepath': filepath,
                    'size_mb': round(file_size / (1024 * 1024), 2),
                    'created_at': datetime.fromtimestamp(creation_time).isoformat()
                })
        
        return recordings