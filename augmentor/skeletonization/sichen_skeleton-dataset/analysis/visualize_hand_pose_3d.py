import json
import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
import matplotlib.animation as animation
from matplotlib.widgets import Slider
import os
import argparse

# Create outputs directory if it doesn't exist
def main():
    parser = argparse.ArgumentParser(description='Visualize 3D hand poses from skeleton data')
    parser.add_argument('--input', '-i', type=str, default='./skeleton_data.json',
                        help='Path to the skeleton_data.json file (default: ./skeleton_data.json)')
    parser.add_argument('--frame', '-f', type=int, default=0,
                        help='Frame number to visualize (default: 0)')
    parser.add_argument('--output-dir', '-o', type=str, default='./outputs',
                        help='Directory to save outputs (default: ./outputs)')
    args = parser.parse_args()

    file_path = args.input
    output_dir = args.output_dir
    os.makedirs(output_dir, exist_ok=True)

    with open(file_path, 'r') as f:
        skeleton_data = json.load(f)

    # Convert frame IDs to integers and sort them
    frame_ids = sorted([int(key) for key in skeleton_data.keys()])
    sorted_frame_ids = [str(id).zfill(5) for id in frame_ids]  # Convert back to zero-padded strings

    # Define hand skeleton structure (connectivity between keypoints)
    # This represents which keypoints should be connected by lines in the visualization
    # Based on the standard 21-keypoint hand model
    connections = [
        # Thumb
        (0, 1), (1, 2), (2, 3), (3, 4),
        # Index finger
        (0, 5), (5, 6), (6, 7), (7, 8),
        # Middle finger
        (0, 9), (9, 10), (10, 11), (11, 12),
        # Ring finger
        (0, 13), (13, 14), (14, 15), (15, 16),
        # Pinky finger
        (0, 17), (17, 18), (18, 19), (19, 20),
        # Palm connections
        (1, 5), (5, 9), (9, 13), (13, 17)
    ]

    # Function to plot a single hand skeleton
    def plot_hand_skeleton(ax, keypoints, title="Hand Skeleton", color='blue'):
        # Clear previous plot
        ax.clear()
        
        # Set axis properties
        ax.set_xlim(-0.15, 0.15)
        ax.set_ylim(-0.15, 0.15)
        ax.set_zlim(-0.05, 0.1)
        ax.set_xlabel('X')
        ax.set_ylabel('Y')
        ax.set_zlabel('Z')
        ax.set_title(title)
        
        # Plot keypoints
        ax.scatter(keypoints[:, 0], keypoints[:, 1], keypoints[:, 2], c='black', s=20)
        
        # Plot connections between keypoints
        for connection in connections:
            start_idx, end_idx = connection
            if start_idx < len(keypoints) and end_idx < len(keypoints):
                start_point = keypoints[start_idx]
                end_point = keypoints[end_idx]
                ax.plot([start_point[0], end_point[0]],
                        [start_point[1], end_point[1]],
                        [start_point[2], end_point[2]], color=color, linewidth=2)

    # Create figure and 3D axes for both hands
    fig = plt.figure(figsize=(15, 8))
    ax_right = fig.add_subplot(121, projection='3d')
    ax_left = fig.add_subplot(122, projection='3d')

    # Add slider for frame selection
    ax_slider = plt.axes([0.2, 0.01, 0.65, 0.03])
    frame_slider = Slider(ax_slider, 'Frame', 0, len(sorted_frame_ids)-1, valinit=args.frame, valstep=1)

    # Function to update plot based on slider value
    def update(val):
        frame_idx = int(frame_slider.val)
        frame_id = sorted_frame_ids[frame_idx]
        
        if frame_id in skeleton_data:
            # Get keypoints for the selected frame
            right_keypoints = np.array(skeleton_data[frame_id]['img']['right']['keypoints_3d'])
            left_keypoints = np.array(skeleton_data[frame_id]['img']['left']['keypoints_3d'])
            
            # Plot skeletons
            plot_hand_skeleton(ax_right, right_keypoints, f"Right Hand (Frame {frame_id})", 'blue')
            plot_hand_skeleton(ax_left, left_keypoints, f"Left Hand (Frame {frame_id})", 'red')
            
            # Update figure
            fig.canvas.draw_idle()

    # Register update function with slider
    frame_slider.on_changed(update)

    # Initial plot
    update(args.frame)

    # Function for animation
    def animate(frame_idx):
        frame_slider.set_val(frame_idx)
        return []

    # Create animation button
    def start_animation():
        ani = animation.FuncAnimation(fig, animate, frames=len(sorted_frame_ids),
                                     interval=200, blit=True)
        plt.show()

    # Add animation button
    ax_button = plt.axes([0.8, 0.05, 0.1, 0.04])
    button = plt.Button(ax_button, 'Animate')
    button.on_clicked(lambda event: start_animation())

    # Create a function to save frames for a sequence
    def save_sequence(start_frame, end_frame, step=1, filename_prefix='hand_pose'):
        """Save a sequence of hand poses as individual PNG files."""
        frame_range = range(start_frame, min(end_frame+1, len(sorted_frame_ids)), step)
        
        # Create a subfolder for the sequence
        sequence_dir = os.path.join(output_dir, 'hand_sequence')
        os.makedirs(sequence_dir, exist_ok=True)
        
        for i in frame_range:
            frame_id = sorted_frame_ids[i]
            if frame_id in skeleton_data:
                # Create a new figure for each frame to avoid slider and button
                fig_save = plt.figure(figsize=(15, 8))
                ax_right_save = fig_save.add_subplot(121, projection='3d')
                ax_left_save = fig_save.add_subplot(122, projection='3d')
                
                # Get keypoints
                right_keypoints = np.array(skeleton_data[frame_id]['img']['right']['keypoints_3d'])
                left_keypoints = np.array(skeleton_data[frame_id]['img']['left']['keypoints_3d'])
                
                # Plot skeletons
                plot_hand_skeleton(ax_right_save, right_keypoints, f"Right Hand (Frame {frame_id})", 'blue')
                plot_hand_skeleton(ax_left_save, left_keypoints, f"Left Hand (Frame {frame_id})", 'red')
                
                # Save figure
                plt.tight_layout()
                save_path = os.path.join(sequence_dir, f"{filename_prefix}_{frame_id}.png")
                plt.savefig(save_path)
                plt.close(fig_save)
                
        print(f"Saved {len(frame_range)} frames with prefix '{filename_prefix}' to {sequence_dir}")

    # Calculate motion metrics between frames
    def compute_motion_metrics(keypoints1, keypoints2):
        """Compute motion metrics between two sets of keypoints."""
        if keypoints1.shape != keypoints2.shape:
            return None
        
        # Compute Euclidean distance between corresponding keypoints
        distances = np.sqrt(np.sum((keypoints1 - keypoints2)**2, axis=1))
        avg_distance = np.mean(distances)
        max_distance = np.max(distances)
        
        return {
            'average_distance': avg_distance,
            'max_distance': max_distance,
            'distances_per_keypoint': distances
        }

    # Create a log file for analysis results
    log_file = os.path.join(output_dir, 'hand_pose_analysis.txt')

    # Add console output for detected issues
    def analyze_and_print_issues():
        """Analyze the skeleton data for common issues and print findings."""
        analysis_text = "\n--- Skeleton Data Analysis ---\n"
        
        # Check for missing frames
        all_possible_frames = set(range(min(frame_ids), max(frame_ids) + 1))
        missing_frames = all_possible_frames - set(frame_ids)
        if missing_frames:
            analysis_text += f"Warning: {len(missing_frames)} missing frames detected\n"
            if len(missing_frames) < 20:  # Only print if there aren't too many
                analysis_text += f"Missing frames: {sorted(missing_frames)}\n"
        else:
            analysis_text += "✓ No missing frames detected\n"
        
        # Check for large movements between consecutive frames
        large_movements = []
        for i in range(1, len(sorted_frame_ids)):
            prev_frame = sorted_frame_ids[i-1]
            curr_frame = sorted_frame_ids[i]
            
            prev_right = np.array(skeleton_data[prev_frame]['img']['right']['keypoints_3d'])
            curr_right = np.array(skeleton_data[curr_frame]['img']['right']['keypoints_3d'])
            
            metrics = compute_motion_metrics(prev_right, curr_right)
            if metrics and metrics['max_distance'] > 0.03:  # Threshold for "large" movement
                large_movements.append((curr_frame, metrics['max_distance']))
        
        if large_movements:
            analysis_text += f"\nWarning: {len(large_movements)} frames with potentially large movements detected\n"
            top_5 = sorted(large_movements, key=lambda x: x[1], reverse=True)[:5]
            analysis_text += "Top 5 largest movements:\n"
            for frame, distance in top_5:
                analysis_text += f"  - Frame {frame}: Max movement of {distance:.4f} units\n"
        else:
            analysis_text += "✓ No unusually large movements detected\n"
        
        # Print to console and save to file
        print(analysis_text)
        with open(log_file, 'w') as f:
            f.write(analysis_text)
        
        # Also save a snapshot of the current frame
        current_frame_idx = int(frame_slider.val)
        current_frame_id = sorted_frame_ids[current_frame_idx]
        snapshot_path = os.path.join(output_dir, f'frame_{current_frame_id}_snapshot.png')
        plt.savefig(snapshot_path)
        print(f"Current frame snapshot saved to {snapshot_path}")

    # Add button to analyze and print issues
    ax_analyze = plt.axes([0.65, 0.05, 0.1, 0.04])
    analyze_button = plt.Button(ax_analyze, 'Analyze')
    analyze_button.on_clicked(lambda event: analyze_and_print_issues())

    # Add button to save a sequence of frames
    ax_save = plt.axes([0.5, 0.05, 0.1, 0.04])
    save_button = plt.Button(ax_save, 'Save Seq')
    save_button.on_clicked(lambda event: save_sequence(0, 100, 5))

    # Adjust viewing angle for better visualization
    ax_right.view_init(elev=20, azim=-60)
    ax_left.view_init(elev=20, azim=-60)

    # Save a sample initial view
    plt.savefig(os.path.join(output_dir, 'hand_pose_initial_view.png'))

    plt.tight_layout()
    plt.subplots_adjust(bottom=0.15)  # Make room for slider and buttons
    plt.show()

    # Write instructions to the log file
    with open(log_file, 'a') as f:
        f.write("\n\nOutput files explanation:\n")
        f.write("- hand_pose_initial_view.png: Initial view of the hand poses\n")
        f.write("- frame_XXXXX_snapshot.png: Snapshot of specific frames when 'Analyze' is clicked\n")
        f.write("- hand_sequence/: Directory containing sequences of hand poses when 'Save Seq' is clicked\n")

    print("Interactive visualization started. Use the slider to navigate through frames.")
    print("Click 'Animate' to play through all frames automatically.")
    print("Click 'Analyze' to check for potential issues in the data.")
    print(f"Click 'Save Seq' to save a sequence of frames as PNG files to {os.path.join(output_dir, 'hand_sequence')}.")

if __name__ == "__main__":
    main() 