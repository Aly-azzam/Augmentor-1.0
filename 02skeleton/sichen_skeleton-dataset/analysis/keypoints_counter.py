#!/usr/bin/env python3
"""
Script to analyze skeleton_data.json and return the number of elements in keypoints_3d and keypoints_2d for each frame.
"""

import json
import os
import argparse
from pathlib import Path


def count_keypoints(data):
    """Count keypoints for each frame in the skeleton data."""
    results = []
    
    for frame_id, frame_data in sorted(data.items(), key=lambda x: x[0]):
        # Initialize counters
        right_3d_count = 0
        left_3d_count = 0
        right_2d_count = 0
        left_2d_count = 0
        
        # Check if frame has valid data
        if 'img' in frame_data:
            # Count right hand keypoints
            if 'right' in frame_data['img']:
                right_hand = frame_data['img']['right']
                
                # Count 3D keypoints
                if 'keypoints_3d' in right_hand and right_hand['keypoints_3d'] is not None:
                    right_3d_count = len([p for p in right_hand['keypoints_3d'] if p is not None])
                
                # Count 2D keypoints
                if 'keypoints_2d' in right_hand and right_hand['keypoints_2d'] is not None:
                    right_2d_count = len([p for p in right_hand['keypoints_2d'] if p is not None])
            
            # Count left hand keypoints
            if 'left' in frame_data['img']:
                left_hand = frame_data['img']['left']
                
                # Count 3D keypoints
                if 'keypoints_3d' in left_hand and left_hand['keypoints_3d'] is not None:
                    left_3d_count = len([p for p in left_hand['keypoints_3d'] if p is not None])
                
                # Count 2D keypoints
                if 'keypoints_2d' in left_hand and left_hand['keypoints_2d'] is not None:
                    left_2d_count = len([p for p in left_hand['keypoints_2d'] if p is not None])
        
        # Add results for this frame
        results.append({
            'frame': frame_id,
            'right_3d': right_3d_count,
            'left_3d': left_3d_count,
            'right_2d': right_2d_count,
            'left_2d': left_2d_count,
            'total_3d': right_3d_count + left_3d_count,
            'total_2d': right_2d_count + left_2d_count
        })
    
    return results


def main():
    # Parse command line arguments
    parser = argparse.ArgumentParser(description='Analyze skeleton data keypoints')
    parser.add_argument('--input', '-i', type=str, default='./skeleton_data.json',
                        help='Path to the skeleton_data.json file (default: ./skeleton_data.json)')
    parser.add_argument('--output', '-o', type=str, default='',
                        help='Output CSV file path (default: based on input filename in analysis/outputs directory)')
    parser.add_argument('--summary', '-s', action='store_true',
                        help='Show summary statistics instead of full data')
    
    args = parser.parse_args()
    
    # Create outputs directory if it doesn't exist
    output_dir = 'analysis/outputs'
    os.makedirs(output_dir, exist_ok=True)
    
    # Set default output file if not specified
    if not args.output:
        input_path = Path(args.input)
        args.output = os.path.join(output_dir, f"{input_path.stem}_keypoint_counts.csv")
    
    # Load the skeleton data
    try:
        with open(args.input, 'r') as f:
            skeleton_data = json.load(f)
        print(f"Loaded skeleton data from {args.input}")
        print(f"Found {len(skeleton_data)} frames")
    except Exception as e:
        print(f"Error loading skeleton data: {e}")
        return
    
    # Count keypoints for each frame
    results = count_keypoints(skeleton_data)
    
    # Write results to CSV
    with open(args.output, 'w') as f:
        # Write header
        f.write("frame,right_3d,left_3d,right_2d,left_2d,total_3d,total_2d\n")
        
        # Write data
        for result in results:
            f.write(f"{result['frame']},{result['right_3d']},{result['left_3d']},{result['right_2d']},{result['left_2d']},{result['total_3d']},{result['total_2d']}\n")
    
    print(f"Results written to {args.output}")
    
    # Show summary if requested
    if args.summary or len(results) <= 5:
        # Calculate statistics
        avg_right_3d = sum(r['right_3d'] for r in results) / len(results)
        avg_left_3d = sum(r['left_3d'] for r in results) / len(results)
        avg_right_2d = sum(r['right_2d'] for r in results) / len(results)
        avg_left_2d = sum(r['left_2d'] for r in results) / len(results)
        
        max_right_3d = max(r['right_3d'] for r in results)
        max_left_3d = max(r['left_3d'] for r in results)
        max_right_2d = max(r['right_2d'] for r in results)
        max_left_2d = max(r['left_2d'] for r in results)
        
        # Print summary
        print("\nSummary Statistics:")
        print(f"{'Keypoint Type':<15}{'Average':<10}{'Maximum':<10}")
        print("-" * 35)
        print(f"{'Right Hand 3D':<15}{avg_right_3d:<10.1f}{max_right_3d:<10}")
        print(f"{'Left Hand 3D':<15}{avg_left_3d:<10.1f}{max_left_3d:<10}")
        print(f"{'Right Hand 2D':<15}{avg_right_2d:<10.1f}{max_right_2d:<10}")
        print(f"{'Left Hand 2D':<15}{avg_left_2d:<10.1f}{max_left_2d:<10}")
    
    # Print first 5 frames as example
    if not args.summary and len(results) > 5:
        print("\nFirst 5 frames:")
        print(f"{'Frame':<10}{'Right 3D':<10}{'Left 3D':<10}{'Right 2D':<10}{'Left 2D':<10}{'Total 3D':<10}{'Total 2D':<10}")
        print("-" * 70)
        for result in results[:5]:
            print(f"{result['frame']:<10}{result['right_3d']:<10}{result['left_3d']:<10}{result['right_2d']:<10}{result['left_2d']:<10}{result['total_3d']:<10}{result['total_2d']:<10}")
        print("...")
        print("Run with --summary flag to see only the statistical summary")


if __name__ == "__main__":
    main() 