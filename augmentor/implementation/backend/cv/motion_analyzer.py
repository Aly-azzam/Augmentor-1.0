import cv2
import numpy as np
from typing import Dict, List, Any, Tuple
import scipy.signal as signal

class MotionAnalyzer:
    """
    Motion analyzer for craft videos.
    Tracks motion patterns and extracts motion quality metrics.
    """
    
    def __init__(self):
        # Parameters for optical flow
        self.lk_params = dict(
            winSize=(15, 15),
            maxLevel=2,
            criteria=(cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 10, 0.03)
        )
        
        # Parameters for feature detection
        self.feature_params = dict(
            maxCorners=100,
            qualityLevel=0.3,
            minDistance=7,
            blockSize=7
        )
    
    def analyze(self, video_path: str) -> Dict[str, Any]:
        """
        Analyze motion in a video, extracting motion patterns and quality metrics.
        
        Args:
            video_path: Path to the video file
            
        Returns:
            Dictionary containing motion tracking data and metrics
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
        
        # Initialize for optical flow
        ret, old_frame = cap.read()
        if not ret:
            cap.release()
            raise ValueError("Could not read the first frame")
        
        old_gray = cv2.cvtColor(old_frame, cv2.COLOR_BGR2GRAY)
        p0 = cv2.goodFeaturesToTrack(old_gray, mask=None, **self.feature_params)
        
        # Create a mask image for drawing
        mask = np.zeros_like(old_frame)
        
        # Storage for motion data
        frame_idx = 0
        motion_data = []
        velocities = []
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            frame_gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            # Only calculate every 3rd frame to reduce computation
            if frame_idx % 3 == 0 and p0 is not None and len(p0) > 0:
                # Calculate optical flow
                p1, st, err = cv2.calcOpticalFlowPyrLK(old_gray, frame_gray, p0, None, **self.lk_params)
                
                # Select good points
                if p1 is not None:
                    good_new = p1[st == 1]
                    good_old = p0[st == 1]
                    
                    # Calculate motion vectors
                    if len(good_new) > 0 and len(good_old) > 0:
                        vectors = good_new - good_old
                        
                        # Calculate frame motion metrics
                        frame_velocities = np.sqrt(vectors[:, 0]**2 + vectors[:, 1]**2)
                        velocity_mean = np.mean(frame_velocities) if len(frame_velocities) > 0 else 0
                        
                        # Calculate directions (in degrees)
                        directions = np.arctan2(vectors[:, 1], vectors[:, 0]) * 180 / np.pi
                        
                        # Store velocity for jerk calculation
                        velocities.append(velocity_mean)
                        
                        # Calculate dominant direction
                        hist, bin_edges = np.histogram(directions, bins=8, range=(-180, 180))
                        dominant_bin = np.argmax(hist)
                        dominant_direction = (bin_edges[dominant_bin] + bin_edges[dominant_bin + 1]) / 2
                        
                        # Calculate motion consistency (standard deviation of directions)
                        direction_std = np.std(directions) if len(directions) > 0 else 0
                        consistency = 1 - min(1, direction_std / 180)  # 1 is most consistent
                        
                        # Store motion data for this frame
                        timestamp = frame_idx / fps if fps > 0 else 0
                        frame_motion = {
                            "frame_idx": frame_idx,
                            "timestamp": timestamp,
                            "velocity": float(velocity_mean),
                            "direction": float(dominant_direction),
                            "consistency": float(consistency),
                            "tracked_points": len(good_new),
                            "flow_vectors": [
                                {
                                    "x": float(good_new[i, 0]),
                                    "y": float(good_new[i, 1]),
                                    "vx": float(vectors[i, 0]),
                                    "vy": float(vectors[i, 1])
                                }
                                for i in range(min(10, len(good_new)))  # Limit to 10 points for size
                            ]
                        }
                        
                        motion_data.append(frame_motion)
                    
                    # Update the features to track
                    if frame_idx % 30 == 0:  # Refresh tracking points every 30 frames
                        p0 = cv2.goodFeaturesToTrack(frame_gray, mask=None, **self.feature_params)
                    else:
                        p0 = good_new.reshape(-1, 1, 2)
                else:
                    # If tracking fails, get new features
                    p0 = cv2.goodFeaturesToTrack(frame_gray, mask=None, **self.feature_params)
            
            # Update the previous frame
            old_gray = frame_gray.copy()
            
            frame_idx += 1
        
        cap.release()
        
        # Calculate jerk (rate of change of velocity)
        jerks = []
        if len(velocities) > 1 and fps > 0:
            # Calculate time step
            dt = 3 / fps  # Since we process every 3rd frame
            
            # Calculate jerk (derivative of velocity)
            velocity_array = np.array(velocities)
            # Use gradient to calculate derivative
            jerks = np.gradient(velocity_array, dt)
        
        # Calculate aggregate motion metrics
        results["frames"] = motion_data
        results["metrics"] = self._calculate_aggregate_metrics(motion_data, jerks)
        
        return results
    
    def _calculate_aggregate_metrics(self, motion_data: List[Dict[str, Any]], jerks: List[float]) -> Dict[str, Any]:
        """
        Calculate aggregate motion metrics.
        
        Args:
            motion_data: List of per-frame motion data
            jerks: List of jerk values
            
        Returns:
            Dictionary with aggregate metrics
        """
        if not motion_data:
            return {}
        
        # Extract metrics
        velocities = [frame["velocity"] for frame in motion_data]
        directions = [frame["direction"] for frame in motion_data]
        consistencies = [frame["consistency"] for frame in motion_data]
        
        # Calculate average metrics
        avg_velocity = sum(velocities) / len(velocities) if velocities else 0
        
        # Calculate motion smoothness using jerk
        if jerks and len(jerks) > 0:
            avg_jerk = sum(abs(j) for j in jerks) / len(jerks)
            max_jerk = max(abs(j) for j in jerks) if jerks else 0
            # Smoothness is inversely related to jerk
            smoothness = 1 / (1 + avg_jerk)
        else:
            avg_jerk = 0
            max_jerk = 0
            smoothness = 1
        
        # Calculate motion periodicity using autocorrelation
        if len(velocities) > 10:
            # Calculate autocorrelation
            autocorr = signal.correlate(velocities, velocities, mode='full')
            autocorr = autocorr[len(autocorr)//2:]
            
            # Find peaks in autocorrelation
            peaks, _ = signal.find_peaks(autocorr)
            
            if len(peaks) > 1:
                # Calculate average distance between peaks
                peak_distances = np.diff(peaks)
                avg_period = np.mean(peak_distances) if len(peak_distances) > 0 else 0
                
                # Calculate coefficient of variation of periods (lower is more periodic)
                period_std = np.std(peak_distances) if len(peak_distances) > 0 else 0
                period_cv = period_std / avg_period if avg_period > 0 else float('inf')
                
                # Periodicity score (1 is most periodic, 0 is least)
                periodicity = 1 / (1 + period_cv)
            else:
                periodicity = 0
                avg_period = 0
        else:
            periodicity = 0
            avg_period = 0
        
        # Calculate directional consistency
        overall_direction_std = np.std(directions) if directions else 0
        directional_stability = 1 - min(1, overall_direction_std / 180)
        
        # Average consistency
        avg_consistency = sum(consistencies) / len(consistencies) if consistencies else 0
        
        # Return aggregate metrics
        return {
            "avg_velocity": float(avg_velocity),
            "max_velocity": float(max(velocities)) if velocities else 0,
            "min_velocity": float(min(velocities)) if velocities else 0,
            "avg_jerk": float(avg_jerk),
            "max_jerk": float(max_jerk),
            "smoothness": float(smoothness),
            "periodicity": float(periodicity),
            "avg_period": float(avg_period),
            "directional_stability": float(directional_stability),
            "avg_consistency": float(avg_consistency)
        } 