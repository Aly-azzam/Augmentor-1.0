import json
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
import os
import sys
from analyze_skeleton_data import load_skeleton_data, extract_keypoints_to_df
from analysis.advanced_analysis import calculate_hand_metrics, analyze_keypoint_movement

def analyze_specific_category(category_path):
    """Analyze a specific category's skeleton data."""
    # Make sure the category directory exists
    if not os.path.exists(category_path):
        print(f"Error: Category directory '{category_path}' not found.")
        return
    
    # Check for skeleton_data.json file
    data_path = os.path.join(category_path, 'skeleton_data.json')
    if not os.path.exists(data_path):
        print(f"Error: skeleton_data.json not found in {category_path}")
        return
    
    print(f"Analyzing skeleton data for category: {os.path.basename(category_path)}")
    
    # Load the data
    skeleton_data = load_skeleton_data(data_path)
    print(f"Loaded {len(skeleton_data)} frames of data")
    
    # Convert to DataFrame
    df = extract_keypoints_to_df(skeleton_data)
    print(f"Created DataFrame with {len(df)} rows")
    
    # Create output directory
    category_name = os.path.basename(category_path)
    output_dir = f"analysis_results_{category_name}"
    os.makedirs(output_dir, exist_ok=True)
    
    # Basic statistics
    frames = df['frame_id'].nunique()
    keypoints = df['keypoint_id'].nunique()
    right_hand_frames = df[df['hand'] == 'right']['frame_id'].nunique()
    left_hand_frames = df[df['hand'] == 'left']['frame_id'].nunique()
    
    print(f"Statistics:")
    print(f"- Total frames: {frames}")
    print(f"- Total keypoints per hand: {keypoints}")
    print(f"- Frames with right hand: {right_hand_frames}")
    print(f"- Frames with left hand: {left_hand_frames}")
    
    # Calculate hand metrics
    metrics_df = calculate_hand_metrics(df)
    print("\nHand Metrics:")
    print(f"- Average dispersion: {metrics_df['dispersion'].mean():.4f}")
    print(f"- Average hand span: {metrics_df['hand_span'].mean():.4f}")
    
    # Save metrics to CSV
    metrics_df.to_csv(f"{output_dir}/hand_metrics.csv", index=False)
    print(f"Hand metrics saved to {output_dir}/hand_metrics.csv")
    
    # Visualize 3D keypoint positions for a sample frame
    frame_ids = sorted(df['frame_id'].unique())
    if len(frame_ids) > 0:
        # Pick a sample frame (middle of the sequence)
        sample_frame_id = frame_ids[len(frame_ids) // 2]
        sample_frame_data = df[df['frame_id'] == sample_frame_id]
        
        # Plot 3D keypoints
        fig = plt.figure(figsize=(15, 10))
        ax = fig.add_subplot(111, projection='3d')
        
        # Plot each hand
        for hand in sample_frame_data['hand'].unique():
            hand_data = sample_frame_data[sample_frame_data['hand'] == hand]
            ax.scatter(
                hand_data['x_3d'],
                hand_data['y_3d'],
                hand_data['z_3d'],
                label=f"{hand} hand",
                s=100,
                alpha=0.8
            )
            
            # Connect keypoints with lines (simplified connection pattern)
            # This is a basic pattern - you might want to adjust based on actual hand skeleton
            keypoints = hand_data[['keypoint_id', 'x_3d', 'y_3d', 'z_3d']].sort_values('keypoint_id')
            for i in range(len(keypoints) - 1):
                ax.plot(
                    [keypoints.iloc[i]['x_3d'], keypoints.iloc[i+1]['x_3d']],
                    [keypoints.iloc[i]['y_3d'], keypoints.iloc[i+1]['y_3d']],
                    [keypoints.iloc[i]['z_3d'], keypoints.iloc[i+1]['z_3d']],
                    'k-', alpha=0.3
                )
        
        ax.set_xlabel('X coordinate')
        ax.set_ylabel('Y coordinate')
        ax.set_zlabel('Z coordinate')
        ax.set_title(f'3D Hand Keypoints - Frame {sample_frame_id}')
        ax.legend()
        
        plt.tight_layout()
        plt.savefig(f"{output_dir}/sample_frame_3d.png")
        plt.close()
        print(f"3D visualization of sample frame saved to {output_dir}/sample_frame_3d.png")
        
        # Create a 2D visualization from top view
        plt.figure(figsize=(12, 10))
        
        for hand in sample_frame_data['hand'].unique():
            hand_data = sample_frame_data[sample_frame_data['hand'] == hand]
            plt.scatter(
                hand_data['x_3d'],
                hand_data['y_3d'],
                label=f"{hand} hand",
                s=100,
                alpha=0.8
            )
            
            # Add keypoint IDs as labels
            for i, row in hand_data.iterrows():
                plt.text(row['x_3d'], row['y_3d'], str(int(row['keypoint_id'])), 
                        fontsize=9, ha='center', va='center')
        
        plt.xlabel('X coordinate')
        plt.ylabel('Y coordinate')
        plt.title(f'2D Hand Keypoints (Top View) - Frame {sample_frame_id}')
        plt.grid(True)
        plt.axis('equal')
        plt.legend()
        
        plt.tight_layout()
        plt.savefig(f"{output_dir}/sample_frame_2d.png")
        plt.close()
        print(f"2D visualization of sample frame saved to {output_dir}/sample_frame_2d.png")
    
    # Analyze movement if there are enough frames
    if len(frame_ids) > 5:
        print("\nAnalyzing keypoint movement...")
        analyze_keypoint_movement(df, category_name)
        print(f"Movement analysis complete - plots saved to analysis_results folder")
    
    # Distribution of 3D coordinates
    plt.figure(figsize=(15, 5))
    
    plt.subplot(1, 3, 1)
    plt.hist(df['x_3d'], bins=30, alpha=0.7)
    plt.title('Distribution of X coordinates')
    plt.xlabel('X value')
    
    plt.subplot(1, 3, 2)
    plt.hist(df['y_3d'], bins=30, alpha=0.7)
    plt.title('Distribution of Y coordinates')
    plt.xlabel('Y value')
    
    plt.subplot(1, 3, 3)
    plt.hist(df['z_3d'], bins=30, alpha=0.7)
    plt.title('Distribution of Z coordinates')
    plt.xlabel('Z value')
    
    plt.tight_layout()
    plt.savefig(f"{output_dir}/coordinate_distributions.png")
    plt.close()
    print(f"Coordinate distributions saved to {output_dir}/coordinate_distributions.png")
    
    # Keypoint position variability
    # Group by keypoint_id and hand to find standard deviation of positions
    keypoint_variability = df.groupby(['keypoint_id', 'hand']).agg({
        'x_3d': 'std',
        'y_3d': 'std',
        'z_3d': 'std'
    }).reset_index()
    
    # Calculate total variability
    keypoint_variability['total_variability'] = np.sqrt(
        keypoint_variability['x_3d']**2 + 
        keypoint_variability['y_3d']**2 + 
        keypoint_variability['z_3d']**2
    )
    
    # Plot variability by keypoint
    plt.figure(figsize=(12, 8))
    
    for hand in keypoint_variability['hand'].unique():
        hand_data = keypoint_variability[keypoint_variability['hand'] == hand]
        plt.bar(
            [f"{hand}_{kp}" for kp in hand_data['keypoint_id']],
            hand_data['total_variability'],
            alpha=0.7,
            label=f"{hand} hand"
        )
    
    plt.xlabel('Keypoint')
    plt.ylabel('Position Variability')
    plt.title('Keypoint Position Variability Across Frames')
    plt.xticks(rotation=90)
    plt.legend()
    plt.tight_layout()
    
    plt.savefig(f"{output_dir}/keypoint_variability.png")
    plt.close()
    print(f"Keypoint variability analysis saved to {output_dir}/keypoint_variability.png")
    
    print("\nAnalysis complete!")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        # Use command line argument
        category_path = sys.argv[1]
    else:
        # Default to glass category
        category_path = "glass"
    
    analyze_specific_category(category_path) 