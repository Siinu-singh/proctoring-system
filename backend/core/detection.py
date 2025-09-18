import cv2
import numpy as np
import time
import math
from datetime import datetime

try:
    import mediapipe as mp
    MEDIAPIPE_AVAILABLE = True
except ImportError:
    MEDIAPIPE_AVAILABLE = False
    print("⚠️  MediaPipe not available - using OpenCV face detection")

try:
    from ultralytics import YOLO
    YOLO_AVAILABLE = True
except ImportError:
    YOLO_AVAILABLE = False
    print("⚠️  YOLO not available - using enhanced object detection")

class FocusDetector:
    def __init__(self):
        if MEDIAPIPE_AVAILABLE:
            self.mp_face_detection = mp.solutions.face_detection
            self.mp_face_mesh = mp.solutions.face_mesh
            self.face_detection = self.mp_face_detection.FaceDetection(model_selection=0, min_detection_confidence=0.5)
            self.face_mesh = self.mp_face_mesh.FaceMesh(max_num_faces=5, refine_landmarks=True, min_detection_confidence=0.5)
            self.use_mediapipe = True
        else:
            # Fallback to OpenCV Haar Cascades
            self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
            self.eye_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_eye.xml')
            self.use_mediapipe = False
        
        # Tracking variables for time-based detection
        self.last_face_time = time.time()
        self.last_focus_time = time.time()
        self.eye_closed_start = None
        self.drowsiness_threshold = 2.0  # seconds
        
    def detect(self, frame):
        if self.use_mediapipe:
            return self._detect_with_mediapipe(frame)
        else:
            return self._detect_with_opencv(frame)
    
    def _detect_with_mediapipe(self, frame):
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.face_detection.process(rgb_frame)
        mesh_results = self.face_mesh.process(rgb_frame)
        
        face_detected = False
        face_count = 0
        looking_at_screen = True
        current_time = time.time()
        
        if results.detections:
            # Filter out low confidence detections and merge nearby faces
            valid_faces = []
            for detection in results.detections:
                if detection.score[0] > 0.8:  # Higher confidence threshold
                    bbox = detection.location_data.relative_bounding_box
                    # Check if this face is too close to existing faces (merge duplicates)
                    is_duplicate = False
                    for existing_face in valid_faces:
                        existing_bbox = existing_face.location_data.relative_bounding_box
                        # Calculate overlap
                        overlap_x = max(0, min(bbox.xmin + bbox.width, existing_bbox.xmin + existing_bbox.width) - max(bbox.xmin, existing_bbox.xmin))
                        overlap_y = max(0, min(bbox.ymin + bbox.height, existing_bbox.ymin + existing_bbox.height) - max(bbox.ymin, existing_bbox.ymin))
                        overlap_area = overlap_x * overlap_y
                        bbox_area = bbox.width * bbox.height
                        if overlap_area > 0.3 * bbox_area:  # 30% overlap threshold
                            is_duplicate = True
                            break
                    if not is_duplicate:
                        valid_faces.append(detection)
            
            face_detected = len(valid_faces) > 0
            face_count = len(valid_faces)
            self.last_face_time = current_time
        
        # Eye gaze detection using face mesh
        if mesh_results.multi_face_landmarks:
            for face_landmarks in mesh_results.multi_face_landmarks:
                # Get eye landmarks
                left_eye = [face_landmarks.landmark[33], face_landmarks.landmark[133]]
                right_eye = [face_landmarks.landmark[362], face_landmarks.landmark[263]]
                
                # Simple gaze estimation based on eye position
                left_eye_center = np.mean([[p.x, p.y] for p in left_eye], axis=0)
                right_eye_center = np.mean([[p.x, p.y] for p in right_eye], axis=0)
                
                # Check if looking away (simplified logic)
                if abs(left_eye_center[0] - 0.5) > 0.15 or abs(right_eye_center[0] - 0.5) > 0.15:
                    looking_at_screen = False
        
        # Check for face absence >10 seconds
        face_absent_too_long = (current_time - self.last_face_time) > 10.0 if not face_detected else False
        
        return {
            'face_detected': face_detected,
            'face_count': face_count,
            'multiple_faces': face_count > 1,
            'looking_at_screen': looking_at_screen,
            'face_absent_too_long': face_absent_too_long,
            'confidence': 0.9 if face_detected else 0.0
        }
    
    def _detect_with_opencv(self, frame):
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = self.face_cascade.detectMultiScale(gray, 1.3, 5)  # More strict parameters
        current_time = time.time()
        
        # Filter out small faces and merge nearby detections
        valid_faces = []
        for (x, y, w, h) in faces:
            if w > 80 and h > 80:  # Minimum face size
                # Check for overlapping faces
                is_duplicate = False
                for (vx, vy, vw, vh) in valid_faces:
                    overlap_x = max(0, min(x + w, vx + vw) - max(x, vx))
                    overlap_y = max(0, min(y + h, vy + vh) - max(y, vy))
                    overlap_area = overlap_x * overlap_y
                    face_area = w * h
                    if overlap_area > 0.3 * face_area:
                        is_duplicate = True
                        break
                if not is_duplicate:
                    valid_faces.append((x, y, w, h))
        
        face_detected = len(valid_faces) > 0
        face_count = len(valid_faces)
        looking_at_screen = True
        
        if face_detected:
            self.last_face_time = current_time
        
        face_absent_too_long = (current_time - self.last_face_time) > 10.0 if not face_detected else False
        
        return {
            'face_detected': face_detected,
            'face_count': face_count,
            'multiple_faces': face_count > 1,
            'looking_at_screen': looking_at_screen,
            'face_absent_too_long': face_absent_too_long,
            'confidence': 0.7 if face_detected else 0.0
        }

class ObjectDetector:
    def __init__(self):
        self.model = None
        if YOLO_AVAILABLE:
            try:
                self.model = YOLO('yolov8n.pt')
                print("✅ YOLO model loaded successfully")
            except Exception as e:
                print(f"⚠️  YOLO model failed to load: {e}")
                self.model = None
        
        # Enhanced suspicious objects detection with COCO class names
        self.suspicious_classes = {
            'cell phone': 'phone',
            'book': 'book', 
            'laptop': 'laptop',
            'tv': 'monitor',
            'keyboard': 'keyboard',
            'mouse': 'mouse',
            'remote': 'remote',
            'bottle': 'bottle',
            'cup': 'cup',
            'bowl': 'container',
            'banana': 'food_item',
            'apple': 'food_item',
            'sandwich': 'food_item',
            'orange': 'food_item',
            'broccoli': 'food_item',
            'carrot': 'food_item',
            'hot dog': 'food_item',
            'pizza': 'food_item',
            'donut': 'food_item',
            'cake': 'food_item'
        }
        
        # Detection confidence thresholds for different objects
        self.confidence_thresholds = {
            'phone': 0.3,
            'book': 0.4,
            'laptop': 0.5,
            'monitor': 0.6,
            'keyboard': 0.4,
            'mouse': 0.3,
            'remote': 0.4,
            'bottle': 0.5,
            'cup': 0.4
        }
    
    def detect(self, frame):
        detected_objects = []
        
        # Primary YOLO detection
        if self.model is not None:
            detected_objects.extend(self._yolo_detection(frame))
        
        # Enhanced detection methods
        detected_objects.extend(self._enhanced_detection(frame))
        
        return {'detected_objects': detected_objects}
    
    def _yolo_detection(self, frame):
        detected_objects = []
        try:
            results = self.model(frame, verbose=False)
            for result in results:
                boxes = result.boxes
                if boxes is not None:
                    for box in boxes:
                        class_id = int(box.cls[0])
                        class_name = self.model.names[class_id]
                        confidence = float(box.conf[0])
                        
                        if class_name in self.suspicious_classes:
                            obj_class = self.suspicious_classes[class_name]
                            threshold = self.confidence_thresholds.get(obj_class, 0.4)
                            
                            if confidence > threshold:
                                x1, y1, x2, y2 = box.xyxy[0].tolist()
                                # Filter out very small detections
                                width = x2 - x1
                                height = y2 - y1
                                if width > 30 and height > 30:  # Minimum size filter
                                    detected_objects.append({
                                        'class': obj_class,
                                        'confidence': confidence,
                                        'bbox': [x1, y1, x2, y2],
                                        'method': 'YOLO',
                                        'original_class': class_name
                                    })
        except Exception as e:
            print(f"YOLO detection error: {e}")
        return detected_objects
    
    def _enhanced_detection(self, frame):
        detected_objects = []
        
        # Improved phone detection using multiple methods
        phone_objects = self._detect_phones_advanced(frame)
        detected_objects.extend(phone_objects)
        
        # Improved book/paper detection
        book_objects = self._detect_books_advanced(frame)
        detected_objects.extend(book_objects)
        
        # Headphones detection using circular patterns
        headphone_objects = self._detect_headphones(frame)
        detected_objects.extend(headphone_objects)
        
        return detected_objects
    
    def _detect_phones_advanced(self, frame):
        detected_objects = []
        
        # Method 1: Dark rectangular objects
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        
        # Multiple color ranges for phones
        color_ranges = [
            ([0, 0, 0], [180, 255, 50]),      # Very dark (black phones)
            ([0, 0, 50], [180, 30, 120]),     # Dark gray
            ([100, 50, 50], [130, 255, 255]), # Blue phones
            ([0, 50, 50], [10, 255, 255]),    # Red phones
        ]
        
        for lower, upper in color_ranges:
            mask = cv2.inRange(hsv, np.array(lower), np.array(upper))
            contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            for contour in contours:
                area = cv2.contourArea(contour)
                if 2000 < area < 20000:  # Phone-sized area
                    x, y, w, h = cv2.boundingRect(contour)
                    aspect_ratio = w / h
                    
                    # Phone-like aspect ratio (more lenient)
                    if 0.3 < aspect_ratio < 0.8:
                        # Additional validation: check for rectangular shape
                        hull = cv2.convexHull(contour)
                        hull_area = cv2.contourArea(hull)
                        solidity = area / hull_area if hull_area > 0 else 0
                        
                        if solidity > 0.7:  # Rectangular-ish shape
                            detected_objects.append({
                                'class': 'phone',
                                'confidence': min(0.7, solidity),
                                'bbox': [x, y, x+w, y+h],
                                'method': 'Color_Analysis'
                            })
        
        return detected_objects
    
    def _detect_books_advanced(self, frame):
        detected_objects = []
        
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Method 1: Edge detection for rectangular objects
        edges = cv2.Canny(gray, 30, 100)
        
        # Morphological operations to connect edges
        kernel = np.ones((3,3), np.uint8)
        edges = cv2.morphologyEx(edges, cv2.MORPH_CLOSE, kernel)
        
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        for contour in contours:
            area = cv2.contourArea(contour)
            if 8000 < area < 80000:  # Book-sized area
                x, y, w, h = cv2.boundingRect(contour)
                aspect_ratio = w / h
                
                # Book-like aspect ratio
                if 1.0 < aspect_ratio < 3.0:
                    # Check for rectangular shape
                    approx = cv2.approxPolyDP(contour, 0.02 * cv2.arcLength(contour, True), True)
                    if len(approx) >= 4:  # Roughly rectangular
                        detected_objects.append({
                            'class': 'book',
                            'confidence': 0.6,
                            'bbox': [x, y, x+w, y+h],
                            'method': 'Edge_Detection'
                        })
        
        return detected_objects
    
    def _detect_headphones(self, frame):
        detected_objects = []
        
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Detect circular patterns (headphone cups)
        circles = cv2.HoughCircles(
            gray, cv2.HOUGH_GRADIENT, 1, 50,
            param1=50, param2=30, minRadius=15, maxRadius=80
        )
        
        if circles is not None:
            circles = np.round(circles[0, :]).astype("int")
            
            # Group nearby circles (headphones have two cups)
            circle_groups = []
            for (x, y, r) in circles:
                added_to_group = False
                for group in circle_groups:
                    for (gx, gy, gr) in group:
                        distance = np.sqrt((x - gx)**2 + (y - gy)**2)
                        if distance < 150:  # Reasonable distance for headphone cups
                            group.append((x, y, r))
                            added_to_group = True
                            break
                    if added_to_group:
                        break
                
                if not added_to_group:
                    circle_groups.append([(x, y, r)])
            
            # Check for groups with 2 circles (typical headphones)
            for group in circle_groups:
                if len(group) >= 2:
                    # Calculate bounding box for the group
                    xs = [x for x, y, r in group]
                    ys = [y for x, y, r in group]
                    rs = [r for x, y, r in group]
                    
                    min_x = min(xs) - max(rs)
                    max_x = max(xs) + max(rs)
                    min_y = min(ys) - max(rs)
                    max_y = max(ys) + max(rs)
                    
                    detected_objects.append({
                        'class': 'headphones',
                        'confidence': 0.5,
                        'bbox': [min_x, min_y, max_x, max_y],
                        'method': 'Circle_Detection'
                    })
        
        return detected_objects