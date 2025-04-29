import json
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
import seaborn as sns
import os
from analyze_skeleton_data import load_skeleton_data, extract_keypoints_to_df
import glob

def calculate_hand_metrics(df):
    """Calculate various metrics for hand keypoints."""
    metrics = {}
    
    # Group by frame_id and hand
    grouped = df.groupby(['frame_id', 'hand'])
    
    # Calculate metrics for each group
    results = []
    for (frame_id, hand), group in grouped:
        # Calculate the centroid (mean position) of all keypoints
        centroid = [
            group['x_3d'].mean(),
            group['y_3d'].mean(),
            group['z_3d'].mean()
        ]
        
        # Calculate the dispersion (standard deviation) from the centroid
        dispersion = np.sqrt(
            (group['x_3d'] - centroid[0])**2 +
            (group['y_3d'] - centroid[1])**2 +
            (group['z_3d'] - centroid[2])**2
        ).mean()
        
        # Calculate min/max distances between keypoints
        distances = []
        keypoints = group[['x_3d', 'y_3d', 'z_3d']].values
        for i in range(len(keypoints)):
            for j in range(i+1, len(keypoints)):
                dist = np.sqrt(np.sum((keypoints[i] - keypoints[j])**2))
                distances.append(dist)
        
        # Calculate hand span (max distance between any two keypoints)
        hand_span = max(distances) if distances else 0
        
        # Store results
        results.append({
            'frame_id': frame_id,
            'hand': hand,
            'centroid_x': centroid[0],
            'centroid_y': centroid[1],
            'centroid_z': centroid[2],
            'dispersion': dispersion,
            'hand_span': hand_span,
            'min_kp_distance': min(distances) if distances else 0,
            'max_kp_distance': max(distances) if distances else 0,
            'mean_kp_distance': np.mean(distances) if distances else 0
        })
    
    return pd.DataFrame(results)

def analyze_keypoint_movement(df, category):
    """Analyze movement patterns of keypoints across frames."""
    # Create a directory for the results
    os.makedirs('analysis_results', exist_ok=True)
    
    # First, make sure we have frames in sequential order
    frames = sorted(df['frame_id'].unique(), key=lambda x: int(x))
    
    # Check if we have enough frames to analyze movement
    if len(frames) < 5:
        print(f"Not enough frames in {category} to analyze movement")
        return None
    
    # Select a subset of frames to analyze (to avoid cluttering the plots)
    if len(frames) > 20:
        frames = frames[:20]
    
    # Prepare data for plotting trajectories
    trajectories = {}
    for hand in df['hand'].unique():
        trajectories[hand] = {}
        for kp_id in df['keypoint_id'].unique():
            kp_data = df[(df['hand'] == hand) & (df['keypoint_id'] == kp_id)]
            if len(kp_data) >= len(frames):
                trajectories[hand][kp_id] = kp_data.sort_values('frame_id')
    
    # Plot 3D trajectories of keypoints
    fig = plt.figure(figsize=(15, 10))
    ax = fig.add_subplot(111, projection='3d')
    
    colors = plt.cm.jet(np.linspace(0, 1, max(df['keypoint_id'].unique()) + 1))
    
    for hand in trajectories:
        for kp_id in trajectories[hand]:
            kp_traj = trajectories[hand][kp_id]
            ax.plot(
                kp_traj['x_3d'], 
                kp_traj['y_3d'], 
                kp_traj['z_3d'],
                '-o',
                linewidth=2,
                markersize=4,
                label=f"{hand} keypoint {kp_id}",
                color=colors[kp_id]
            )
    
    ax.set_xlabel('X coordinate')
    ax.set_ylabel('Y coordinate')
    ax.set_zlabel('Z coordinate')
    ax.set_title(f'3D Trajectories of Keypoints - {category}')
    
    # Adjust legend to not be overwhelming
    if len(trajectories['left'] if 'left' in trajectories else []) + len(trajectories['right'] if 'right' in trajectories else []) > 10:
        # Just add a color bar instead of individual legend entries
        sm = plt.cm.ScalarMappable(cmap=plt.cm.jet, norm=plt.Normalize(vmin=0, vmax=max(df['keypoint_id'].unique())))
        sm.set_array([])
        cbar = plt.colorbar(sm, ax=ax)
        cbar.set_label('Keypoint ID')
    else:
        ax.legend(loc='upper right', bbox_to_anchor=(1.1, 1.05))
    
    plt.tight_layout()
    plt.savefig(f'analysis_results/{category}_trajectories_3d.png')
    plt.close()
    
    # Calculate velocity and acceleration for each keypoint
    for hand in trajectories:
        for kp_id in trajectories[hand]:
            kp_traj = trajectories[hand][kp_id]
            
            # Convert frame_id to numeric values
            kp_traj = kp_traj.sort_values('frame_id')
            
            # Calculate position changes
            kp_traj['x_diff'] = kp_traj['x_3d'].diff()
            kp_traj['y_diff'] = kp_traj['y_3d'].diff()
            kp_traj['z_diff'] = kp_traj['z_3d'].diff()
            
            # Calculate velocity (magnitude of position change)
            kp_traj['velocity'] = np.sqrt(
                kp_traj['x_diff']**2 + 
                kp_traj['y_diff']**2 + 
                kp_traj['z_diff']**2
            )
            
            # Calculate acceleration (change in velocity)
            kp_traj['acceleration'] = kp_traj['velocity'].diff()
            
            # Store back in the trajectories dictionary
            trajectories[hand][kp_id] = kp_traj
    
    # Plot average velocity of keypoints across frames
    plt.figure(figsize=(15, 8))
    
    for hand in trajectories:
        # Calculate average velocity across all keypoints for each frame
        avg_velocities = []
        for frame in frames[1:]:  # Skip first frame (no velocity)
            frame_velocities = []
            for kp_id in trajectories[hand]:
                kp_traj = trajectories[hand][kp_id]
                if frame in kp_traj['frame_id'].values:
                    vel = kp_traj.loc[kp_traj['frame_id'] == frame, 'velocity'].values[0]
                    if not np.isnan(vel):
                        frame_velocities.append(vel)
            
            if frame_velocities:
                avg_velocities.append(np.mean(frame_velocities))
            else:
                avg_velocities.append(np.nan)
        
        plt.plot(frames[1:], avg_velocities, '-o', linewidth=2, label=f"{hand} hand")
    
    plt.xlabel('Frame ID')
    plt.ylabel('Average Velocity')
    plt.title(f'Average Keypoint Velocity Across Frames - {category}')
    plt.grid(True)
    plt.legend()
    plt.tight_layout()
    plt.savefig(f'analysis_results/{category}_velocity.png')
    plt.close()
    
    return trajectories

def compute_similarity_matrix(categories, metric_dfs):
    """Compute similarity matrix between different categories based on hand metrics."""
    n_categories = len(categories)
    similarity_matrix = np.zeros((n_categories, n_categories))
    
    # Create a feature vector for each category by averaging metrics
    feature_vectors = {}
    
    for i, category in enumerate(categories):
        if category in metric_dfs:
            df = metric_dfs[category]
            
            # Create feature vector with averages of metrics
            feature_vectors[category] = [
                df['dispersion'].mean(),
                df['hand_span'].mean(),
                df['min_kp_distance'].mean(),
                df['max_kp_distance'].mean(),
                df['mean_kp_distance'].mean()
            ]
    
    # Compute similarity (cosine similarity)
    for i, cat1 in enumerate(categories):
        for j, cat2 in enumerate(categories):
            if cat1 in feature_vectors and cat2 in feature_vectors:
                v1 = np.array(feature_vectors[cat1])
                v2 = np.array(feature_vectors[cat2])
                
                # Cosine similarity
                similarity = np.dot(v1, v2) / (np.linalg.norm(v1) * np.linalg.norm(v2))
                similarity_matrix[i, j] = similarity
    
    return similarity_matrix, categories

def main():
    """Main function to run advanced analysis."""
    # Find all skeleton_data.json files
    data_files = glob.glob('*/skeleton_data.json')
    
    # Initialize containers for results
    all_metrics = {}
    metric_dfs = {}
    categories = []
    
    for data_file in data_files:
        category = os.path.dirname(data_file)
        categories.append(category)
        print(f"Processing advanced analysis for {category}...")
        
        # Load data
        skeleton_data = load_skeleton_data(data_file)
        
        # Extract to DataFrame
        df = extract_keypoints_to_df(skeleton_data)
        
        # Calculate hand metrics
        metrics_df = calculate_hand_metrics(df)
        metric_dfs[category] = metrics_df
        
        # Print some statistics
        print(f"  Average dispersion: {metrics_df['dispersion'].mean():.4f}")
        print(f"  Average hand span: {metrics_df['hand_span'].mean():.4f}")
        
        # Analyze keypoint movement
        if len(skeleton_data) > 5:  # Only analyze movement if we have enough frames
            trajectories = analyze_keypoint_movement(df, category)
            if trajectories:
                print(f"  Movement analysis complete - plots saved to analysis_results folder")
    
    # Compute similarity matrix between categories
    if len(categories) > 1:
        similarity_matrix, categories = compute_similarity_matrix(categories, metric_dfs)
        
        # Plot similarity matrix
        plt.figure(figsize=(10, 8))
        sns.heatmap(
            similarity_matrix,
            annot=True,
            fmt=".2f",
            cmap="YlGnBu",
            xticklabels=categories,
            yticklabels=categories
        )
        plt.title('Similarity Matrix Between Categories')
        plt.tight_layout()
        plt.savefig('analysis_results/category_similarity.png')
        plt.close()
        
        print("\nSimilarity matrix between categories computed and saved")
    
    # Generate statistics
    stats = pd.DataFrame([{
        'category': category,
        'dispersion': metric_dfs[category]['dispersion'].mean(),
        'hand_span': metric_dfs[category]['hand_span'].mean(),
        'min_distance': metric_dfs[category]['min_kp_distance'].mean(),
        'max_distance': metric_dfs[category]['max_kp_distance'].mean(),
        'mean_distance': metric_dfs[category]['mean_kp_distance'].mean()
    } for category in categories if category in metric_dfs])
    
    # Save statistics to CSV
    stats.to_csv('analysis_results/category_statistics.csv', index=False)
    print("\nCategory statistics saved to analysis_results/category_statistics.csv")
    
    print("\nAdvanced analysis complete!")

if __name__ == "__main__":
    main() 