import json
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os
import glob

def load_skeleton_data(file_path):
    """Load skeleton data from JSON file."""
    with open(file_path, 'r') as f:
        return json.load(f)

def extract_keypoints_to_df(skeleton_data):
    """Convert skeleton keypoints data to pandas DataFrame."""
    rows = []
    
    for frame_id, frame_data in skeleton_data.items():
        if 'image_name' not in frame_data or 'img' not in frame_data:
            continue
            
        image_name = frame_data['image_name']
        
        # Process right hand
        if 'right' in frame_data['img'] and 'keypoints_3d' in frame_data['img']['right'] and 'keypoints_2d' in frame_data['img']['right']:
            right_keypoints_3d = frame_data['img']['right']['keypoints_3d']
            right_keypoints_2d = frame_data['img']['right']['keypoints_2d']
            
            for i, (kp3d, kp2d) in enumerate(zip(right_keypoints_3d, right_keypoints_2d)):
                rows.append({
                    'frame_id': frame_id,
                    'image_name': image_name,
                    'hand': 'right',
                    'keypoint_id': i,
                    'x_3d': kp3d[0],
                    'y_3d': kp3d[1],
                    'z_3d': kp3d[2],
                    'x_2d': kp2d[0],
                    'y_2d': kp2d[1]
                })
        
        # Process left hand
        if 'left' in frame_data['img'] and 'keypoints_3d' in frame_data['img']['left'] and 'keypoints_2d' in frame_data['img']['left']:
            left_keypoints_3d = frame_data['img']['left']['keypoints_3d']
            left_keypoints_2d = frame_data['img']['left']['keypoints_2d']
            
            for i, (kp3d, kp2d) in enumerate(zip(left_keypoints_3d, left_keypoints_2d)):
                rows.append({
                    'frame_id': frame_id,
                    'image_name': image_name,
                    'hand': 'left',
                    'keypoint_id': i,
                    'x_3d': kp3d[0],
                    'y_3d': kp3d[1],
                    'z_3d': kp3d[2],
                    'x_2d': kp2d[0],
                    'y_2d': kp2d[1]
                })
    
    return pd.DataFrame(rows)

def analyze_dataset():
    """Analyze all skeleton_data.json files in the dataset."""
    # Find all skeleton_data.json files
    data_files = glob.glob('*/skeleton_data.json')
    
    results = {}
    
    for data_file in data_files:
        category = os.path.dirname(data_file)
        print(f"Processing {category}...")
        
        # Load data
        try:
            skeleton_data = load_skeleton_data(data_file)
            
            # Extract to DataFrame
            df = extract_keypoints_to_df(skeleton_data)
            
            if df.empty:
                print(f"  No valid keypoint data found in {category}")
                continue
            
            # Basic analysis
            frame_count = len(skeleton_data)
            keypoint_count = len(df)
            right_hand_frames = df[df['hand'] == 'right']['frame_id'].nunique()
            left_hand_frames = df[df['hand'] == 'left']['frame_id'].nunique()
            
            # Store results
            results[category] = {
                'frame_count': frame_count,
                'keypoint_count': keypoint_count,
                'right_hand_frames': right_hand_frames,
                'left_hand_frames': left_hand_frames,
                'dataframe': df
            }
            
            # Print basic statistics
            print(f"  Frames: {frame_count}")
            print(f"  Keypoints: {keypoint_count}")
            print(f"  Frames with right hand: {right_hand_frames}")
            print(f"  Frames with left hand: {left_hand_frames}")
            
            # Calculate 3D coordinate ranges
            x_range = (df['x_3d'].min(), df['x_3d'].max())
            y_range = (df['y_3d'].min(), df['y_3d'].max())
            z_range = (df['z_3d'].min(), df['z_3d'].max())
            
            print(f"  3D coordinate ranges:")
            print(f"    X: {x_range}")
            print(f"    Y: {y_range}")
            print(f"    Z: {z_range}")
            
            # Create a summary file
            os.makedirs('analysis_results', exist_ok=True)
            
            with open(f'analysis_results/{category}_summary.txt', 'w') as f:
                f.write(f"Category: {category}\n")
                f.write(f"Frames: {frame_count}\n")
                f.write(f"Keypoints: {keypoint_count}\n")
                f.write(f"Frames with right hand: {right_hand_frames}\n")
                f.write(f"Frames with left hand: {left_hand_frames}\n")
                f.write(f"3D coordinate ranges:\n")
                f.write(f"  X: {x_range}\n")
                f.write(f"  Y: {y_range}\n")
                f.write(f"  Z: {z_range}\n")
            
            # Optional: Plot a sample visualization for the first frame
            if not df.empty:
                first_frame_id = list(skeleton_data.keys())[0]
                first_frame = df[df['frame_id'] == first_frame_id]
                
                if not first_frame.empty:
                    plt.figure(figsize=(12, 6))
                    
                    # Plot left hand
                    left_hand = first_frame[first_frame['hand'] == 'left']
                    if not left_hand.empty:
                        plt.subplot(1, 2, 1)
                        plt.scatter(left_hand['x_3d'], left_hand['y_3d'], c=left_hand['z_3d'], cmap='viridis')
                        plt.colorbar(label='Z coordinate')
                        plt.title(f"{category} - Left Hand (Frame {first_frame_id})")
                        plt.xlabel('X coordinate')
                        plt.ylabel('Y coordinate')
                        plt.axis('equal')
                    
                    # Plot right hand
                    right_hand = first_frame[first_frame['hand'] == 'right']
                    if not right_hand.empty:
                        plt.subplot(1, 2, 2)
                        plt.scatter(right_hand['x_3d'], right_hand['y_3d'], c=right_hand['z_3d'], cmap='viridis')
                        plt.colorbar(label='Z coordinate')
                        plt.title(f"{category} - Right Hand (Frame {first_frame_id})")
                        plt.xlabel('X coordinate')
                        plt.ylabel('Y coordinate')
                        plt.axis('equal')
                    
                    plt.tight_layout()
                    plt.savefig(f'analysis_results/{category}_sample.png')
                    plt.close()
        except Exception as e:
            print(f"  Error processing {category}: {str(e)}")
    
    # Create a comparison table
    if results:
        comparison_data = []
        for category, data in results.items():
            comparison_data.append({
                'category': category,
                'frame_count': data['frame_count'],
                'right_hand_frames': data['right_hand_frames'],
                'left_hand_frames': data['left_hand_frames'],
                'total_keypoints': data['keypoint_count']
            })
        
        comparison_df = pd.DataFrame(comparison_data)
        comparison_df.to_csv('analysis_results/category_comparison.csv', index=False)
    
    return results

if __name__ == "__main__":
    print("Starting skeleton data analysis...")
    results = analyze_dataset()
    print("\nAnalysis complete. Results saved to 'analysis_results' directory.") 