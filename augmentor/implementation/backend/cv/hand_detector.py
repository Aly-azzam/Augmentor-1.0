import cv2
import mediapipe as mp
import numpy as np
import time
from typing import Dict, List, Any, Optional

class HandDetector:
    """
    Hand detector and analyzer using MediaPipe Hands.
    Detects hands in videos and extracts landmarks and metrics.
    """
    
    def __init__(self, static_image_mode=False, max_num_hands=2, min_detection_confidence=0.5, min_tracking_confidence=0.5):
        self.mp_hands = mp.solutions.hands
        self.mp_drawing = mp.solutions.drawing_utils
        self.mp_drawing_styles = mp.solutions.drawing_styles
        
        self.hands = self.mp_hands.Hands(
            static_image_mode=static_image_mode,
            max_num_hands=max_num_hands,
            min_detection_confidence=min_detection_confidence,
            min_tracking_confidence=min_tracking_confidence
        )
        
    def analyze(self, video_path: str) -> Dict[str, Any]:
        """
        Analyze hands in a video, extracting landmarks and computed metrics.
        
        Args:
            video_path: Path to the video file
            
        Returns:
            Dictionary containing hand tracking data and metrics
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
        prev_landmarks = None
        
        while cap.isOpened():
            success, image = cap.read()
            if not success:
                break
                
            # Convert the BGR image to RGB
            image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            
            # Process the image
            hand_results = self.hands.process(image_rgb)
            
            # Prepare frame data
            timestamp = frame_idx / fps if fps > 0 else 0
            frame_data = {
                "frame_idx": frame_idx,
                "timestamp": timestamp,
                "hands": []
            }
            
            # If hands are detected
            if hand_results.multi_hand_landmarks:
                for idx, hand_landmarks in enumerate(hand_results.multi_hand_landmarks):
                    # Get hand label (left/right)
                    handedness = "unknown"
                    if hand_results.multi_handedness and idx < len(hand_results.multi_handedness):
                        handedness = hand_results.multi_handedness[idx].classification[0].label
                    
                    # Extract landmarks
                    landmarks = []
                    for landmark in hand_landmarks.landmark:
                        landmarks.append({
                            "x": landmark.x * width,
                            "y": landmark.y * height,
                            "z": landmark.z,
                            "visibility": landmark.visibility if hasattr(landmark, 'visibility') else 1.0
                        })
                    
                    # Calculate metrics
                    metrics = self._calculate_hand_metrics(landmarks, prev_landmarks, fps)
                    
                    # Add hand data
                    frame_data["hands"].append({
                        "handedness": handedness,
                        "landmarks": landmarks,
                        "metrics": metrics
                    })
                    
                    # Save landmarks for velocity calculation
                    prev_landmarks = landmarks
            
            # Store frame data - skip frames if needed to reduce data size
            if frame_idx % 5 == 0:  # Store every 5th frame
                results["frames"].append(frame_data)
            
            frame_idx += 1
        
        cap.release()
        
        # Aggregate metrics across the entire video
        results["metrics"] = self._aggregate_metrics(results["frames"])
        
        return results
    
    def _calculate_hand_metrics(self, landmarks: List[Dict[str, float]], 
                                prev_landmarks: Optional[List[Dict[str, float]]], 
                                fps: float) -> Dict[str, Any]:
        """Calculate hand metrics for the current frame"""
        metrics = {}
        
        # Calculate hand centroid
        centroid_x = sum(lm["x"] for lm in landmarks) / len(landmarks)
        centroid_y = sum(lm["y"] for lm in landmarks) / len(landmarks)
        metrics["centroid"] = {"x": centroid_x, "y": centroid_y}
        
        # Calculate finger spread (distance between thumb and pinky)
        thumb_tip = landmarks[4]  # MediaPipe hand landmark 4 is the thumb tip
        pinky_tip = landmarks[20]  # MediaPipe hand landmark 20 is the pinky tip
        finger_spread = ((thumb_tip["x"] - pinky_tip["x"])**2 + 
                         (thumb_tip["y"] - pinky_tip["y"])**2)**0.5
        metrics["finger_spread"] = finger_spread
        
        # Calculate hand velocity if previous landmarks exist
        if prev_landmarks and len(prev_landmarks) == len(landmarks) and fps > 0:
            prev_centroid_x = sum(lm["x"] for lm in prev_landmarks) / len(prev_landmarks)
            prev_centroid_y = sum(lm["y"] for lm in prev_landmarks) / len(prev_landmarks)
            
            # Calculate displacement and velocity
            displacement = ((centroid_x - prev_centroid_x)**2 + 
                           (centroid_y - prev_centroid_y)**2)**0.5
            velocity = displacement * fps  # pixels per second
            metrics["velocity"] = velocity
        else:
            metrics["velocity"] = 0
        
        return metrics
    
    def _aggregate_metrics(self, frames: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Aggregate metrics across all frames"""
        # Extract hand frames (frames with detected hands)
        hand_frames = [f for f in frames if f["hands"]]
        
        if not hand_frames:
            return {"hand_detection_rate": 0}
        
        # Calculate detection rate
        detection_rate = len(hand_frames) / len(frames) if frames else 0
        
        # Extract velocities
        velocities = []
        for frame in hand_frames:
            for hand in frame["hands"]:
                if "metrics" in hand and "velocity" in hand["metrics"]:
                    velocities.append(hand["metrics"]["velocity"])
        
        # Calculate aggregate metrics
        aggregated = {
            "hand_detection_rate": detection_rate,
            "avg_velocity": sum(velocities) / len(velocities) if velocities else 0,
            "max_velocity": max(velocities) if velocities else 0,
            "min_velocity": min(velocities) if velocities else 0
        }
        
        return aggregated 