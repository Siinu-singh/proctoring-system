try:
    import cv2
    import mediapipe as mp
    import numpy as np
    from ultralytics import YOLO
    from scipy.spatial import distance as dist
    DEPS_AVAILABLE = True
except ImportError as e:
    print(f"Dependencies not available: {e}")
    DEPS_AVAILABLE = False
    cv2 = mp = np = YOLO = dist = None
from collections import deque
from datetime import datetime, timedelta

class FocusDetector:
    """
    Detects focus-related events like face presence, gaze direction, and drowsiness.
    """
    def __init__(self):
        if not DEPS_AVAILABLE:
            return
        self.mp_face_mesh = mp.solutions.face_mesh
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            max_num_faces=2, 
            refine_landmarks=True, 
            min_detection_confidence=0.5, 
            min_tracking_confidence=0.5
        )
        self.mp_face_detection = mp.solutions.face_detection
        self.face_detection = self.mp_face_detection.FaceDetection(min_detection_confidence=0.5)
        
        # State tracking for temporal analysis
        self.last_face_seen_time = None
        self.last_focus_time = None
        self.FACE_ABSENCE_THRESHOLD = timedelta(seconds=10)
        self.FOCUS_LOSS_THRESHOLD = timedelta(seconds=5)

    def detect(self, frame) -> dict:
        """
        Analyzes a single frame for focus-related events.
        Note: Gaze and drowsiness detection are simplified placeholders. A full implementation
        would require more complex 3D model mapping and calibration.
        """
        if not DEPS_AVAILABLE:
            return {"face_detected": True, "face_count": 1, "multiple_faces": False, "looking_at_screen": True, "drowsy": False, "eyes_closed": False, "face_absent_too_long": False}
        current_time = datetime.now()
        results = {
            "face_detected": False,
            "face_count": 0,
            "multiple_faces": False,
            "looking_at_screen": True, # Assume true unless proven otherwise
            "drowsy": False,
            "eyes_closed": False,
            "face_absent_too_long": False,
            "focus_lost_too_long": False,
        }

        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        frame_rgb.flags.writeable = False
        
        # Use the faster face_detection for counting faces
        face_detection_results = self.face_detection.process(frame_rgb)
        
        if face_detection_results.detections:
            results["face_detected"] = True
            results["face_count"] = len(face_detection_results.detections)
            results["multiple_faces"] = results["face_count"] > 1
            self.last_face_seen_time = current_time
        else:
            # If no face is detected, check if it has been absent for too long
            if self.last_face_seen_time and (current_time - self.last_face_seen_time > self.FACE_ABSENCE_THRESHOLD):
                results["face_absent_too_long"] = True
        
        # Check for focus loss >5 seconds
        if not results["looking_at_screen"]:
            if self.last_focus_time is None:
                self.last_focus_time = current_time
            elif current_time - self.last_focus_time > self.FOCUS_LOSS_THRESHOLD:
                results["focus_lost_too_long"] = True
        else:
            self.last_focus_time = None

        # Use the more detailed face_mesh for gaze and drowsiness if a face is present
        if results["face_detected"]:
            mesh_results = self.face_mesh.process(frame_rgb)
            if mesh_results.multi_face_landmarks:
                # Placeholder for gaze detection
                # A real implementation would analyze eye landmark positions relative to the head pose
                results["looking_at_screen"] = True
                
                # Placeholder for drowsiness detection
                # A real implementation would calculate Eye Aspect Ratio (EAR) over time
                results["drowsy"] = False
        else:
            results["looking_at_screen"] = False

        return results

class ObjectDetector:
    """
    Detects unauthorized objects using YOLOv8 with temporal filtering to reduce false positives.
    """
    def __init__(self, model_path='yolov8n.pt'):
        if not DEPS_AVAILABLE:
            return
        try:
            self.model = YOLO(model_path)
        except Exception:
            self.model = None
        self.target_classes = ["cell phone", "book", "laptop", "mouse", "keyboard", "remote", "headphones"]
        
        # State for temporal filtering
        self.recent_detections = {cls: deque(maxlen=10) for cls in self.target_classes}
        self.yolo_confidence_threshold = 0.6
        self.temporal_consistency_threshold = 0.6

    def _get_validated_objects(self, yolo_results):
        """Filters raw YOLO results by confidence and secondary checks."""
        validated_objects = set()
        if not yolo_results:
            return validated_objects
            
        for result in yolo_results:
            for box in result.boxes:
                if box.conf.item() < self.yolo_confidence_threshold:
                    continue
                
                class_name = self.model.names[int(box.cls.item())]
                if class_name not in self.target_classes:
                    continue

                # Secondary validation (e.g., aspect ratio) could be added here
                # For now, we rely on YOLO's confidence and temporal filtering
                validated_objects.add(class_name)
        return validated_objects

    def _get_consistent_events(self, validated_objects_in_frame):
        """Applies temporal filtering to trigger events only for persistent objects."""
        consistent_objects = []
        
        for obj_class in self.target_classes:
            self.recent_detections[obj_class].append(obj_class in validated_objects_in_frame)

        for obj_class, history in self.recent_detections.items():
            # Only trigger if the deque is full to avoid premature alerts
            if len(history) == history.maxlen:
                detection_ratio = sum(history) / history.maxlen
                if detection_ratio >= self.temporal_consistency_threshold:
                    consistent_objects.append({"class": obj_class})
        
        return consistent_objects

    def detect(self, frame) -> dict:
        """Analyzes a frame to detect a consistent presence of unauthorized objects."""
        if not DEPS_AVAILABLE or not self.model:
            return {"detected_objects": []}
        yolo_results = self.model(frame, verbose=False)
        validated_objects = self._get_validated_objects(yolo_results)
        consistent_objects = self._get_consistent_events(validated_objects)
        
        return {"detected_objects": consistent_objects}