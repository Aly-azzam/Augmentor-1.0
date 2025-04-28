import json
import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
import matplotlib.cm as cm
from scipy.signal import savgol_filter
import os
import argparse

def parse_args():
    parser = argparse.ArgumentParser(description='Visualize skeleton data quality metrics')
    parser.add_argument('--input', '-i', type=str, default='./skeleton_data.json',
                        help='Path to the skeleton_data.json file (default: ./skeleton_data.json)')
    parser.add_argument('--output-dir', '-o', type=str, default='./outputs',
                        help='Directory to save outputs (default: ./outputs)')
    return parser.parse_args()

# Create outputs directory if it doesn't exist
args = parse_args()
output_dir = args.output_dir
os.makedirs(output_dir, exist_ok=True)

# Load skeleton data
file_path = args.input
with open(file_path, 'r') as f:
    skeleton_data = json.load(f)

# Convert frame IDs to integers and sort them
frame_ids = sorted([int(key) for key in skeleton_data.keys()])
sorted_frame_ids = [str(id).zfill(5) for id in frame_ids]  # Convert back to zero-padded strings

# Function to safely access keypoints
def safe_get_keypoints(frame_data, hand='right'):
    """Safely get keypoints from frame data, handling missing data gracefully."""
    try:
        if ('img' in frame_data and 
            hand in frame_data['img'] and 
            'keypoints_3d' in frame_data['img'][hand]):
            return np.array(frame_data['img'][hand]['keypoints_3d'])
        return None
    except Exception as e:
        print(f"Error accessing keypoints: {e}")
        return None

# Calculate velocity and acceleration for each keypoint to detect issues
def calculate_dynamics(keypoints_seq):
    """Calculate velocity and acceleration for a sequence of keypoints."""
    if len(keypoints_seq) < 2:
        return np.array([]), np.array([])
    
    velocities = np.diff(keypoints_seq, axis=0)
    
    if len(velocities) < 2:
        return np.linalg.norm(velocities, axis=1), np.array([])
    
    accelerations = np.diff(velocities, axis=0)
    
    # Compute magnitude of velocity and acceleration
    vel_magnitude = np.linalg.norm(velocities, axis=1)
    acc_magnitude = np.linalg.norm(accelerations, axis=1)
    return vel_magnitude, acc_magnitude

# Function to identify potential issues
def identify_issues(vel_magnitude, acc_magnitude, vel_threshold=0.01, acc_threshold=0.02):
    """Identify frames with potential tracking issues based on dynamics."""
    vel_issues = np.where(vel_magnitude > vel_threshold)[0] if len(vel_magnitude) > 0 else []
    acc_issues = np.where(acc_magnitude > acc_threshold)[0] if len(acc_magnitude) > 0 else []
    return vel_issues, acc_issues

# Extract hand keypoints for all frames
right_hand_keypoints = []
left_hand_keypoints = []
valid_frame_ids = []

for frame_id in sorted_frame_ids:
    if frame_id in skeleton_data:
        right_keypoints = safe_get_keypoints(skeleton_data[frame_id], 'right')
        left_keypoints = safe_get_keypoints(skeleton_data[frame_id], 'left')
        
        # Only add frames where both hands have valid data
        if right_keypoints is not None and left_keypoints is not None:
            right_hand_keypoints.append(right_keypoints)
            left_hand_keypoints.append(left_keypoints)
            valid_frame_ids.append(int(frame_id))
        else:
            print(f"Skipping frame {frame_id} due to missing keypoint data")

# Create a log file for data quality analysis
log_file = os.path.join(output_dir, 'skeleton_quality_report.txt')
with open(log_file, 'w') as f:
    f.write("Skeleton Data Quality Analysis Report\n")
    f.write("====================================\n\n")
    f.write(f"Total frames analyzed: {len(valid_frame_ids)}\n")
    f.write(f"Total frames skipped: {len(sorted_frame_ids) - len(valid_frame_ids)}\n\n")

# Check if we have any valid data
if not right_hand_keypoints or not left_hand_keypoints:
    message = "No valid keypoint data found in the dataset."
    print(message)
    with open(log_file, 'a') as f:
        f.write(message + "\n")
    exit(1)

# Convert to numpy arrays
right_hand_keypoints = np.array(right_hand_keypoints)
left_hand_keypoints = np.array(left_hand_keypoints)
valid_frame_ids = np.array(valid_frame_ids)

# Analyze keypoint stability
num_keypoints = right_hand_keypoints.shape[1]
keypoint_names = ["Wrist", "Thumb1", "Thumb2", "Thumb3", "Thumb Tip", 
                  "Index1", "Index2", "Index3", "Index Tip",
                  "Middle1", "Middle2", "Middle3", "Middle Tip",
                  "Ring1", "Ring2", "Ring3", "Ring Tip",
                  "Pinky1", "Pinky2", "Pinky3", "Pinky Tip"]

# Create summary plots
plt.figure(figsize=(15, 10))

# 1. Plot Z-coordinate (depth) jitter for each keypoint
plt.subplot(2, 2, 1)
z_jitter = np.std(right_hand_keypoints[:, :, 2], axis=0)
plt.bar(range(num_keypoints), z_jitter)
plt.xticks(range(num_keypoints), [f"{i}" for i in range(num_keypoints)], rotation=90)
plt.title('Z-coordinate Jitter by Keypoint (Right Hand)')
plt.ylabel('Standard Deviation')
plt.grid(True, alpha=0.3)

# 2. Plot overall movement (position changes) for key points
plt.subplot(2, 2, 2)

# Focus on fingertips (keypoints 4, 8, 12, 16, 20)
fingertips = [4, 8, 12, 16, 20]
fingertip_names = ["Thumb", "Index", "Middle", "Ring", "Pinky"]

for i, kp_idx in enumerate(fingertips):
    if kp_idx < num_keypoints:
        # Calculate frame-to-frame movement for the keypoint
        kp_seq = right_hand_keypoints[:, kp_idx, :]
        diffs = np.linalg.norm(np.diff(kp_seq, axis=0), axis=1)
        plt.plot(diffs, label=fingertip_names[i])
    
plt.title('Frame-to-Frame Movement of Fingertips (Right Hand)')
plt.xlabel('Frame')
plt.ylabel('Distance moved')
plt.legend()
plt.grid(True)

# 3. 3D trajectory plot for a sample keypoint (e.g., index finger tip)
ax = plt.subplot(2, 2, 3, projection='3d')
selected_keypoint = min(8, num_keypoints - 1)  # Index fingertip or closest available

# Extract trajectory
x = right_hand_keypoints[:, selected_keypoint, 0]
y = right_hand_keypoints[:, selected_keypoint, 1]
z = right_hand_keypoints[:, selected_keypoint, 2]

# Color points by frame number to visualize time progression
colors = cm.viridis(np.linspace(0, 1, len(x)))
scatter = ax.scatter(x, y, z, c=colors, s=10)

# Add lines between consecutive points
for i in range(len(x)-1):
    ax.plot([x[i], x[i+1]], [y[i], y[i+1]], [z[i], z[i+1]], color=colors[i], alpha=0.5)

kp_name = keypoint_names[selected_keypoint] if selected_keypoint < len(keypoint_names) else f"Keypoint {selected_keypoint}"
ax.set_title(f'Trajectory of {kp_name} (Right Hand)')
ax.set_xlabel('X')
ax.set_ylabel('Y')
ax.set_zlabel('Z')

# 4. Velocity magnitude heatmap for all keypoints
plt.subplot(2, 2, 4)
if len(valid_frame_ids) > 1:  # Need at least 2 frames for velocity
    velocity_data = np.zeros((len(valid_frame_ids)-1, num_keypoints))
    
    for kp_idx in range(num_keypoints):
        kp_seq = right_hand_keypoints[:, kp_idx, :]
        vel_magnitude, _ = calculate_dynamics(kp_seq)
        if len(vel_magnitude) > 0:
            velocity_data[:len(vel_magnitude), kp_idx] = vel_magnitude
    
    plt.imshow(velocity_data.T, aspect='auto', cmap='hot')
    plt.colorbar(label='Velocity magnitude')
    plt.xlabel('Frame')
    plt.ylabel('Keypoint Index')
    plt.title('Velocity Heatmap (Right Hand)')
else:
    plt.text(0.5, 0.5, "Not enough frames for velocity analysis", ha='center', va='center')

plt.tight_layout()
plt.savefig(os.path.join(output_dir, 'skeleton_quality_analysis.png'))

# Create a second figure for detailed analysis of problematic keypoints
plt.figure(figsize=(15, 10))

# Apply Savitzky-Golay filter to identify anomalies
def detect_anomalies(data, window_length=5, polyorder=2, threshold=2.0):
    """
    Detect anomalies where the actual value deviates significantly from the smoothed value.
    """
    if len(data) < window_length:
        return []
    
    try:
        smoothed = savgol_filter(data, window_length, polyorder)
        residuals = np.abs(data - smoothed)
        std_residual = np.std(residuals)
        anomalies = np.where(residuals > threshold * std_residual)[0] if std_residual > 0 else []
        return anomalies
    except Exception as e:
        print(f"Error in anomaly detection: {e}")
        return []

# 1. Analyze problematic frames for each keypoint
problematic_frames = {}
problematic_keypoints = {}

for kp_idx in range(num_keypoints):
    # Analyze x, y, z coordinates separately
    try:
        anomalies_x = detect_anomalies(right_hand_keypoints[:, kp_idx, 0])
        anomalies_y = detect_anomalies(right_hand_keypoints[:, kp_idx, 1])
        anomalies_z = detect_anomalies(right_hand_keypoints[:, kp_idx, 2])
        
        all_anomalies = np.unique(np.concatenate([anomalies_x, anomalies_y, anomalies_z])) if (
            len(anomalies_x) > 0 or len(anomalies_y) > 0 or len(anomalies_z) > 0) else []
        
        if len(all_anomalies) > 0:
            problematic_keypoints[kp_idx] = len(all_anomalies)
            for frame_idx in all_anomalies:
                if frame_idx not in problematic_frames:
                    problematic_frames[frame_idx] = []
                problematic_frames[frame_idx].append(kp_idx)
    except Exception as e:
        print(f"Error analyzing keypoint {kp_idx}: {e}")

# 2. Plot summary of problematic keypoints
plt.subplot(2, 2, 1)
keypoint_indices = list(problematic_keypoints.keys())
anomaly_counts = list(problematic_keypoints.values())

if keypoint_indices:
    sorted_indices = np.argsort(anomaly_counts)[::-1]  # Sort in descending order
    sorted_keypoints = [keypoint_indices[i] for i in sorted_indices]
    sorted_counts = [anomaly_counts[i] for i in sorted_indices]
    
    plt.bar(range(len(sorted_keypoints)), sorted_counts)
    plt.xticks(range(len(sorted_keypoints)), [f"{kp}" for kp in sorted_keypoints], rotation=90)
    plt.title('Most Problematic Keypoints')
    plt.ylabel('Number of Anomalies')
    plt.grid(True, alpha=0.3)
else:
    plt.text(0.5, 0.5, "No keypoint anomalies detected", ha='center', va='center')
    plt.title('Keypoint Analysis')

# 3. Plot summary of problematic frames
plt.subplot(2, 2, 2)
frame_indices = list(problematic_frames.keys())
frame_issue_counts = [len(problematic_frames[idx]) for idx in frame_indices]

if frame_indices:
    sorted_indices = np.argsort(frame_issue_counts)[::-1]  # Sort in descending order
    sorted_frames = [frame_indices[i] for i in sorted_indices]
    sorted_counts = [frame_issue_counts[i] for i in sorted_indices]
    
    plt.bar(range(len(sorted_frames)), sorted_counts)
    plt.xticks(range(len(sorted_frames)), [f"{sorted_frames[i]}" for i in range(len(sorted_frames))], rotation=90)
    plt.title('Most Problematic Frames')
    plt.ylabel('Number of Problematic Keypoints')
    plt.grid(True, alpha=0.3)
else:
    plt.text(0.5, 0.5, "No frame anomalies detected", ha='center', va='center')
    plt.title('Frame Analysis')

# 4. Plot trajectory of most problematic keypoint if any exist
plt.subplot(2, 2, 3)
if problematic_keypoints:
    most_problematic_kp = max(problematic_keypoints, key=problematic_keypoints.get)
    kp_trajectory = right_hand_keypoints[:, most_problematic_kp, :]
    
    # Plot coordinates over time
    plt.plot(kp_trajectory[:, 0], label='X')
    plt.plot(kp_trajectory[:, 1], label='Y')
    plt.plot(kp_trajectory[:, 2], label='Z')
    
    # Highlight anomalies
    anomalies_x = detect_anomalies(kp_trajectory[:, 0])
    anomalies_y = detect_anomalies(kp_trajectory[:, 1])
    anomalies_z = detect_anomalies(kp_trajectory[:, 2])
    
    for idx in anomalies_x:
        plt.scatter(idx, kp_trajectory[idx, 0], color='red', s=50, alpha=0.5)
    for idx in anomalies_y:
        plt.scatter(idx, kp_trajectory[idx, 1], color='red', s=50, alpha=0.5)
    for idx in anomalies_z:
        plt.scatter(idx, kp_trajectory[idx, 2], color='red', s=50, alpha=0.5)
    
    kp_name = keypoint_names[most_problematic_kp] if most_problematic_kp < len(keypoint_names) else f"Keypoint {most_problematic_kp}"
    plt.title(f'Trajectory of Most Problematic Keypoint ({kp_name})')
    plt.xlabel('Frame')
    plt.ylabel('Coordinate Value')
    plt.legend()
    plt.grid(True)
else:
    plt.text(0.5, 0.5, "No problematic keypoints to analyze", ha='center', va='center')
    plt.title('Keypoint Trajectory')

# 5. Plot acceleration heatmap to identify sudden movements
plt.subplot(2, 2, 4)
if len(valid_frame_ids) > 2:  # Need at least 3 frames for acceleration
    acceleration_data = np.zeros((len(valid_frame_ids)-2, num_keypoints))
    
    for kp_idx in range(num_keypoints):
        kp_seq = right_hand_keypoints[:, kp_idx, :]
        _, acc_magnitude = calculate_dynamics(kp_seq)
        if len(acc_magnitude) > 0:  # Ensure there's data
            acceleration_data[:len(acc_magnitude), kp_idx] = acc_magnitude
    
    plt.imshow(acceleration_data.T, aspect='auto', cmap='hot')
    plt.colorbar(label='Acceleration magnitude')
    plt.xlabel('Frame')
    plt.ylabel('Keypoint Index')
    plt.title('Acceleration Heatmap (Right Hand)')
else:
    plt.text(0.5, 0.5, "Not enough frames for acceleration analysis", ha='center', va='center')
    plt.title('Acceleration Analysis')

plt.tight_layout()
plt.savefig(os.path.join(output_dir, 'skeleton_anomaly_detection.png'))

# Save data for further analysis
if problematic_keypoints:
    np.savez(os.path.join(output_dir, 'problematic_data.npz'), 
             problematic_keypoints=problematic_keypoints, 
             problematic_frames=problematic_frames)

# Write summary to report
with open(log_file, 'a') as f:
    f.write("\nAnalysis Results:\n")
    f.write("----------------\n")

    if problematic_keypoints:
        f.write(f"\nFound {len(problematic_keypoints)} keypoints with anomalies:\n")
        for kp, count in sorted(problematic_keypoints.items(), key=lambda x: x[1], reverse=True)[:5]:
            kp_name = keypoint_names[kp] if kp < len(keypoint_names) else f"Keypoint {kp}"
            f.write(f"  - {kp_name} (index {kp}): {count} anomalies\n")
    else:
        f.write("\nNo significant keypoint anomalies detected.\n")

    if problematic_frames:
        f.write(f"\nFound {len(problematic_frames)} frames with anomalies:\n")
        top_frames = sorted(problematic_frames.items(), key=lambda x: len(x[1]), reverse=True)[:5]
        for frame_idx, kps in top_frames:
            real_frame_id = valid_frame_ids[frame_idx] if frame_idx < len(valid_frame_ids) else "unknown"
            f.write(f"  - Frame {real_frame_id} (index {frame_idx}): {len(kps)} problematic keypoints\n")
    else:
        f.write("\nNo significant frame anomalies detected.\n")
        
    f.write("\nOutput Files:\n")
    f.write("------------\n")
    f.write("- skeleton_quality_analysis.png: Overview of keypoint jitter and movement patterns\n")
    f.write("- skeleton_anomaly_detection.png: Detailed analysis of problematic keypoints and frames\n")
    f.write("- problematic_data.npz: NumPy data file containing problematic keypoints and frames for further analysis\n")

# Print summary
print(f"Analysis complete. Visualizations and report saved to {output_dir}")
if problematic_keypoints:
    print(f"\nFound {len(problematic_keypoints)} keypoints with anomalies.")
    for kp, count in sorted(problematic_keypoints.items(), key=lambda x: x[1], reverse=True)[:3]:
        kp_name = keypoint_names[kp] if kp < len(keypoint_names) else f"Keypoint {kp}"
        print(f"  - {kp_name} (index {kp}): {count} anomalies")
else:
    print("\nNo significant keypoint anomalies detected.")

if problematic_frames:
    print(f"\nFound {len(problematic_frames)} frames with anomalies.")
else:
    print("\nNo significant frame anomalies detected.") 