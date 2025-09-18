from collections import deque

# This file provides illustrative code for the refined detection logic.
# This logic should be integrated into your primary detection pipeline (e.g., in `detection.py`).

# --- Configuration ---

# Store recent detections for temporal analysis.
# The key is the object class name, and the value is a deque of booleans.
# `maxlen` defines the number of recent frames to consider for an object.
RECENT_DETECTIONS = {
    "cell phone": deque(maxlen=10),  # Check over the last 10 frames (e.g., 5 seconds if processing at 2fps)
    "book": deque(maxlen=10),
    "headphones": deque(maxlen=15),  # Headphones might be partially obscured; a longer window helps.
    "laptop": deque(maxlen=10),
    "mouse": deque(maxlen=10),
    "keyboard": deque(maxlen=10),
}

# Minimum confidence score from the YOLOv8 model to consider a detection valid.
YOLO_CONFIDENCE_THRESHOLD = 0.6

# The ratio of frames in which an object must be detected to be considered a consistent presence.
# For example, 0.6 means the object must be present in 60% of the frames in the deque.
TEMPORAL_CONSISTENCY_THRESHOLD = 0.6


def get_validated_objects(yolo_results):
    """
    Filters YOLOv8 detection results based on confidence and secondary validation like aspect ratio.
    
    Args:
        yolo_results: The raw output from the YOLOv8 model.

    Returns:
        A set of validated object class names detected in the current frame.
    """
    validated_objects = set()
    for result in yolo_results:
        for box in result.boxes:
            # 1. Confidence Check
            if box.conf.item() < YOLO_CONFIDENCE_THRESHOLD:
                continue

            class_name = result.names[int(box.cls.item())]

            # 2. Secondary Validation (Example for phones and books)
            is_valid = False
            if class_name == 'cell phone':
                x1, y1, x2, y2 = box.xyxy[0]
                w, h = x2 - x1, y2 - y1
                aspect_ratio = max(w, h) / min(w, h) if min(w, h) > 0 else 0
                if 1.5 < aspect_ratio < 2.5:  # Typical phone aspect ratio
                    is_valid = True
            elif class_name == 'book':
                x1, y1, x2, y2 = box.xyxy[0]
                w, h = x2 - x1, y2 - y1
                aspect_ratio = max(w, h) / min(w, h) if min(w, h) > 0 else 0
                if 1.0 < aspect_ratio < 1.8:  # Books are often squarer
                    is_valid = True
            elif class_name in ['headphones', 'laptop', 'mouse', 'keyboard']:
                # For these objects, the YOLOv8 model is generally reliable enough.
                # The old "Hough Circles" for headphones was too brittle.
                is_valid = True

            if is_valid:
                validated_objects.add(class_name)
    
    return validated_objects


def get_consistent_events(validated_objects):
    """
    Applies temporal filtering to generate events only for consistently detected objects.
    This function should be called for every processed frame.

    Args:
        validated_objects: A set of object names validated for the current frame.

    Returns:
        A set of event strings for objects that are consistently present.
    """
    consistent_events = set()

    # 1. Update the history for all tracked objects
    for obj_class in RECENT_DETECTIONS.keys():
        RECENT_DETECTIONS[obj_class].append(obj_class in validated_objects)

    # 2. Check for temporal consistency
    for obj_class, history in RECENT_DETECTIONS.items():
        if len(history) == history.maxlen:  # Ensure the buffer is full
            detection_ratio = sum(history) / history.maxlen
            if detection_ratio >= TEMPORAL_CONSISTENCY_THRESHOLD:
                event_name = f"{obj_class.replace('_', ' ').title()} Detected"
                consistent_events.add(event_name)
            
    return consistent_events