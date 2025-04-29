import cv2
import numpy as np
import time
from typing import Dict, List, Any, Tuple

class ObjectDetector:
    """
    Object detector for craft tools and materials.
    Uses pre-trained models to detect objects in videos.
    """
    
    def __init__(self, confidence_threshold=0.5):
        self.confidence_threshold = confidence_threshold
        
        # Mock class labels for craft tools and materials
        # In a real implementation, these would come from the model
        self.class_labels = [
            "hammer", "chisel", "needle", "thread", "scissors", "pliers",
            "leather", "fabric", "wood", "paper", "metal", "tool", "hand"
        ]
        
        # For a real implementation, load an actual model:
        # self.model = cv2.dnn.readNetFromDarknet("yolov4.cfg", "yolov4.weights")
        # or use a PyTorch/TensorFlow model
        
    def analyze(self, video_path: str) -> Dict[str, Any]:
        """
        Analyze objects in a video.
        
        Args:
            video_path: Path to the video file
            
        Returns:
            Dictionary containing object detection data
        """
        cap = cv2.VideoCapture(video_path)
        
        if not cap.isOpened():
            raise ValueError(f"Cannot open video file: {video_path}")
        
        fps = cap.get(cv2.CAP_PROP_FPS)
        frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        
        # Results will be stored here
        results = {
            "metadata": {
                "fps": fps,
                "frame_count": frame_count,
                "width": width,
                "height": height,
                "duration": frame_count / fps if fps > 0 else 0
            },
            "frames": []
        }
        
        # Process each frame
        frame_idx = 0
        frame_skip = 10  # Process every 10th frame to reduce computation
        
        while cap.isOpened():
            success, image = cap.read()
            if not success:
                break
                
            # Only process every frame_skip frames
            if frame_idx % frame_skip == 0:
                # Prepare frame data
                timestamp = frame_idx / fps if fps > 0 else 0
                frame_data = {
                    "frame_idx": frame_idx,
                    "timestamp": timestamp,
                    "detections": []
                }
                
                # Detect objects in the frame
                detections = self._detect_objects(image)
                
                # Add detections to frame data
                for detection in detections:
                    frame_data["detections"].append(detection)
                
                # Add frame data to results
                results["frames"].append(frame_data)
            
            frame_idx += 1
        
        cap.release()
        
        # Process results to extract object presence over time
        results["objects"] = self._analyze_object_presence(results["frames"], self.class_labels)
        
        return results
    
    def _detect_objects(self, image: np.ndarray) -> List[Dict[str, Any]]:
        """
        Detect objects in an image.
        
        Args:
            image: Image as numpy array (BGR format)
            
        Returns:
            List of detection dictionaries with class, confidence, and bounding box
        """
        # In a real implementation, you would:
        # 1. Preprocess the image (resize, normalize, etc.)
        # 2. Run inference with your model
        # 3. Process the output to get bounding boxes, classes, and confidence scores
        
        # For this mock implementation, we'll generate random detections
        # to simulate what real detections would look like
        height, width = image.shape[:2]
        detections = []
        
        # Randomly choose how many objects to detect (0-3)
        num_detections = np.random.randint(0, 4)
        
        for _ in range(num_detections):
            # Randomly choose a class
            class_idx = np.random.randint(0, len(self.class_labels))
            class_name = self.class_labels[class_idx]
            
            # Random confidence score between threshold and 1.0
            confidence = np.random.uniform(self.confidence_threshold, 1.0)
            
            # Random bounding box
            x_center = np.random.randint(width // 4, width * 3 // 4)
            y_center = np.random.randint(height // 4, height * 3 // 4)
            w = np.random.randint(width // 8, width // 4)
            h = np.random.randint(height // 8, height // 4)
            
            # Convert to top-left corner format
            x1 = max(0, x_center - w // 2)
            y1 = max(0, y_center - h // 2)
            x2 = min(width - 1, x1 + w)
            y2 = min(height - 1, y1 + h)
            
            detection = {
                "class": class_name,
                "confidence": float(confidence),
                "bbox": {
                    "x1": int(x1),
                    "y1": int(y1),
                    "x2": int(x2),
                    "y2": int(y2),
                    "width": int(x2 - x1),
                    "height": int(y2 - y1)
                }
            }
            
            detections.append(detection)
        
        return detections
    
    def _analyze_object_presence(self, frames: List[Dict[str, Any]], class_labels: List[str]) -> Dict[str, Any]:
        """
        Analyze object presence over time.
        
        Args:
            frames: List of frame data dictionaries
            class_labels: List of class labels
            
        Returns:
            Dictionary with object presence analysis
        """
        # Count total detections per class
        class_counts = {label: 0 for label in class_labels}
        
        # Track object presence over time
        object_timeline = {label: [] for label in class_labels}
        
        for frame in frames:
            # Record which objects are present in this frame
            frame_objects = set()
            for detection in frame["detections"]:
                class_name = detection["class"]
                if class_name in class_labels:
                    class_counts[class_name] += 1
                    frame_objects.add(class_name)
            
            # Record presence/absence for each class
            for label in class_labels:
                object_timeline[label].append({
                    "timestamp": frame["timestamp"],
                    "present": label in frame_objects
                })
        
        # Calculate object presence percentage
        total_frames = len(frames)
        if total_frames > 0:
            object_presence = {}
            for label in class_labels:
                presence_count = sum(1 for frame in frames if any(
                    detection["class"] == label for detection in frame["detections"]
                ))
                object_presence[label] = presence_count / total_frames
        else:
            object_presence = {label: 0 for label in class_labels}
        
        return {
            "total_detections": class_counts,
            "presence_percentage": object_presence,
            "timeline": object_timeline
        } 