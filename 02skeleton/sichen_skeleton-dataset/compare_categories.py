import json
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os
import glob
from analyze_skeleton_data import load_skeleton_data, extract_keypoints_to_df

def calculate_hand_metrics(df):
    """Calculate various metrics for hand keypoints."""
    if df.empty:
        return pd.DataFrame()
        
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

def load_all_categories():
    """Load data from all categories."""
    data_files = glob.glob('*/skeleton_data.json')
    
    categories = {}
    
    for data_file in data_files:
        category = os.path.dirname(data_file)
        print(f"Loading data for {category}...")
        
        try:
            # Load data
            skeleton_data = load_skeleton_data(data_file)
            
            # Extract to DataFrame
            df = extract_keypoints_to_df(skeleton_data)
            
            if df.empty:
                print(f"  No valid keypoint data found in {category}")
                continue
            
            # Calculate metrics
            metrics_df = calculate_hand_metrics(df)
            
            # Store results
            categories[category] = {
                'skeleton_data': skeleton_data,
                'dataframe': df,
                'metrics': metrics_df,
                'frame_count': len(skeleton_data),
                'keypoint_count': df['keypoint_id'].nunique()
            }
            
            print(f"  Loaded {len(skeleton_data)} frames with {df['keypoint_id'].nunique()} keypoints")
        except Exception as e:
            print(f"  Error processing {category}: {str(e)}")
    
    return categories

def compare_hand_positions(categories):
    """Compare hand positions across categories."""
    if not categories:
        print("No valid categories to compare")
        return pd.DataFrame()
        
    os.makedirs('comparison_results', exist_ok=True)
    
    # Prepare data for boxplot
    position_data = []
    
    for category, data in categories.items():
        df = data['dataframe']
        
        # Get centroid position for each hand in each frame
        for hand in ['left', 'right']:
            hand_data = df[df['hand'] == hand]
            if not hand_data.empty:
                for frame_id in hand_data['frame_id'].unique():
                    frame_hand_data = hand_data[hand_data['frame_id'] == frame_id]
                    
                    # Calculate centroid
                    centroid_x = frame_hand_data['x_3d'].mean()
                    centroid_y = frame_hand_data['y_3d'].mean()
                    centroid_z = frame_hand_data['z_3d'].mean()
                    
                    position_data.append({
                        'category': category,
                        'hand': hand,
                        'frame_id': frame_id,
                        'centroid_x': centroid_x,
                        'centroid_y': centroid_y,
                        'centroid_z': centroid_z
                    })
    
    position_df = pd.DataFrame(position_data)
    
    if position_df.empty:
        print("No position data to plot")
        return position_df
    
    # Create box plots for each coordinate
    plt.figure(figsize=(15, 10))
    
    plt.subplot(3, 1, 1)
    sns.boxplot(x='category', y='centroid_x', hue='hand', data=position_df)
    plt.title('X-coordinate Distribution by Category')
    plt.xlabel('')
    plt.ylabel('X-coordinate')
    plt.xticks(rotation=45)
    
    plt.subplot(3, 1, 2)
    sns.boxplot(x='category', y='centroid_y', hue='hand', data=position_df)
    plt.title('Y-coordinate Distribution by Category')
    plt.xlabel('')
    plt.ylabel('Y-coordinate')
    plt.xticks(rotation=45)
    
    plt.subplot(3, 1, 3)
    sns.boxplot(x='category', y='centroid_z', hue='hand', data=position_df)
    plt.title('Z-coordinate Distribution by Category')
    plt.xlabel('Category')
    plt.ylabel('Z-coordinate')
    plt.xticks(rotation=45)
    
    plt.tight_layout()
    plt.savefig('comparison_results/hand_position_comparison.png')
    plt.close()
    print("Hand position comparison saved to comparison_results/hand_position_comparison.png")
    
    return position_df

def compare_metrics(categories):
    """Compare hand metrics across categories."""
    if not categories:
        print("No valid categories to compare")
        return pd.DataFrame()
        
    # Prepare data
    metric_data = []
    
    for category, data in categories.items():
        metrics_df = data['metrics']
        
        if metrics_df.empty:
            continue
            
        for hand in metrics_df['hand'].unique():
            hand_metrics = metrics_df[metrics_df['hand'] == hand]
            
            # Calculate average metrics
            avg_dispersion = hand_metrics['dispersion'].mean()
            avg_hand_span = hand_metrics['hand_span'].mean()
            avg_min_distance = hand_metrics['min_kp_distance'].mean()
            avg_max_distance = hand_metrics['max_kp_distance'].mean()
            
            metric_data.append({
                'category': category,
                'hand': hand,
                'dispersion': avg_dispersion,
                'hand_span': avg_hand_span,
                'min_distance': avg_min_distance,
                'max_distance': avg_max_distance
            })
    
    metrics_comparison = pd.DataFrame(metric_data)
    
    if metrics_comparison.empty:
        print("No metrics data to plot")
        return metrics_comparison
    
    # Create bar plots for metrics
    plt.figure(figsize=(15, 12))
    
    plt.subplot(2, 2, 1)
    sns.barplot(x='category', y='dispersion', hue='hand', data=metrics_comparison)
    plt.title('Average Dispersion by Category')
    plt.xlabel('')
    plt.ylabel('Dispersion')
    plt.xticks(rotation=45)
    
    plt.subplot(2, 2, 2)
    sns.barplot(x='category', y='hand_span', hue='hand', data=metrics_comparison)
    plt.title('Average Hand Span by Category')
    plt.xlabel('')
    plt.ylabel('Hand Span')
    plt.xticks(rotation=45)
    
    plt.subplot(2, 2, 3)
    sns.barplot(x='category', y='min_distance', hue='hand', data=metrics_comparison)
    plt.title('Average Minimum Keypoint Distance by Category')
    plt.xlabel('Category')
    plt.ylabel('Min Distance')
    plt.xticks(rotation=45)
    
    plt.subplot(2, 2, 4)
    sns.barplot(x='category', y='max_distance', hue='hand', data=metrics_comparison)
    plt.title('Average Maximum Keypoint Distance by Category')
    plt.xlabel('Category')
    plt.ylabel('Max Distance')
    plt.xticks(rotation=45)
    
    plt.tight_layout()
    plt.savefig('comparison_results/metrics_comparison.png')
    plt.close()
    
    # Save comparison data
    metrics_comparison.to_csv('comparison_results/metrics_comparison.csv', index=False)
    print("Metrics comparison saved to comparison_results/metrics_comparison.csv")
    
    return metrics_comparison

def visualize_category_clusters(position_df):
    """Visualize how categories cluster in 3D space."""
    if position_df.empty:
        print("No data to visualize category clusters")
        return
        
    # Aggregate data by category and hand
    grouped = position_df.groupby(['category', 'hand']).agg({
        'centroid_x': 'mean',
        'centroid_y': 'mean',
        'centroid_z': 'mean'
    }).reset_index()
    
    # Create 3D scatter plot
    fig = plt.figure(figsize=(12, 10))
    ax = fig.add_subplot(111, projection='3d')
    
    # Define colors and markers
    colors = plt.cm.tab10(np.linspace(0, 1, len(grouped['category'].unique())))
    markers = ['o', '^']
    
    # Plot each category
    for i, category in enumerate(grouped['category'].unique()):
        for j, hand in enumerate(['left', 'right']):
            data = grouped[(grouped['category'] == category) & (grouped['hand'] == hand)]
            if not data.empty:
                ax.scatter(
                    data['centroid_x'],
                    data['centroid_y'],
                    data['centroid_z'],
                    label=f"{category} ({hand})",
                    color=colors[i],
                    marker=markers[j],
                    s=100,
                    alpha=0.8
                )
    
    ax.set_xlabel('X-coordinate')
    ax.set_ylabel('Y-coordinate')
    ax.set_zlabel('Z-coordinate')
    ax.set_title('Average Hand Positions by Category')
    
    # Add legend
    plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
    
    plt.tight_layout()
    plt.savefig('comparison_results/category_clusters_3d.png')
    plt.close()
    print("Category clusters visualization saved to comparison_results/category_clusters_3d.png")
    
    # Create 2D scatter plots for different projections
    fig, axes = plt.subplots(1, 3, figsize=(18, 6))
    
    # XY projection
    for i, category in enumerate(grouped['category'].unique()):
        for j, hand in enumerate(['left', 'right']):
            data = grouped[(grouped['category'] == category) & (grouped['hand'] == hand)]
            if not data.empty:
                axes[0].scatter(
                    data['centroid_x'],
                    data['centroid_y'],
                    label=f"{category} ({hand})",
                    color=colors[i],
                    marker=markers[j],
                    s=100,
                    alpha=0.8
                )
    
    axes[0].set_xlabel('X-coordinate')
    axes[0].set_ylabel('Y-coordinate')
    axes[0].set_title('XY Projection')
    
    # XZ projection
    for i, category in enumerate(grouped['category'].unique()):
        for j, hand in enumerate(['left', 'right']):
            data = grouped[(grouped['category'] == category) & (grouped['hand'] == hand)]
            if not data.empty:
                axes[1].scatter(
                    data['centroid_x'],
                    data['centroid_z'],
                    label=f"{category} ({hand})",
                    color=colors[i],
                    marker=markers[j],
                    s=100,
                    alpha=0.8
                )
    
    axes[1].set_xlabel('X-coordinate')
    axes[1].set_ylabel('Z-coordinate')
    axes[1].set_title('XZ Projection')
    
    # YZ projection
    for i, category in enumerate(grouped['category'].unique()):
        for j, hand in enumerate(['left', 'right']):
            data = grouped[(grouped['category'] == category) & (grouped['hand'] == hand)]
            if not data.empty:
                axes[2].scatter(
                    data['centroid_y'],
                    data['centroid_z'],
                    label=f"{category} ({hand})",
                    color=colors[i],
                    marker=markers[j],
                    s=100,
                    alpha=0.8
                )
    
    axes[2].set_xlabel('Y-coordinate')
    axes[2].set_ylabel('Z-coordinate')
    axes[2].set_title('YZ Projection')
    
    # Add legend to the last plot
    handles, labels = axes[2].get_legend_handles_labels()
    fig.legend(handles, labels, loc='upper center', bbox_to_anchor=(0.5, 0), ncol=5)
    
    plt.tight_layout()
    plt.subplots_adjust(bottom=0.15)  # Make room for the legend
    plt.savefig('comparison_results/category_clusters_2d_projections.png')
    plt.close()
    print("2D projections saved to comparison_results/category_clusters_2d_projections.png")

def main():
    """Main function to run category comparisons."""
    print("Starting category comparison analysis...")
    
    # Load all categories
    categories = load_all_categories()
    
    if len(categories) < 2:
        print("Error: At least two categories with skeleton_data.json are needed for comparison.")
        return
    
    print(f"Loaded {len(categories)} categories for comparison.")
    
    # Create output directory
    os.makedirs('comparison_results', exist_ok=True)
    
    # Compare hand positions
    position_df = compare_hand_positions(categories)
    
    # Compare metrics
    metrics_comparison = compare_metrics(categories)
    
    # Visualize category clusters
    visualize_category_clusters(position_df)
    
    print("\nComparison analysis complete! Results saved to 'comparison_results' directory.")
    
    # Create a summary file with information about the categories
    with open('comparison_results/comparison_summary.txt', 'w') as f:
        f.write("SKELETON DATA COMPARISON SUMMARY\n")
        f.write("===============================\n\n")
        f.write(f"Number of categories analyzed: {len(categories)}\n\n")
        
        for category, data in categories.items():
            f.write(f"Category: {category}\n")
            f.write(f"  Frames: {data['frame_count']}\n")
            f.write(f"  Right hand frames: {data['dataframe'][data['dataframe']['hand'] == 'right']['frame_id'].nunique()}\n")
            f.write(f"  Left hand frames: {data['dataframe'][data['dataframe']['hand'] == 'left']['frame_id'].nunique()}\n")
            f.write(f"  Total keypoints: {data['keypoint_count']}\n")
            
            if not data['metrics'].empty:
                # Calculate means manually instead of using groupby.mean()
                for hand in ['left', 'right']:
                    hand_metrics = data['metrics'][data['metrics']['hand'] == hand]
                    if not hand_metrics.empty:
                        f.write(f"  {hand} hand metrics:\n")
                        f.write(f"    Dispersion: {hand_metrics['dispersion'].mean():.4f}\n")
                        f.write(f"    Hand span: {hand_metrics['hand_span'].mean():.4f}\n")
                        f.write(f"    Min distance: {hand_metrics['min_kp_distance'].mean():.4f}\n")
                        f.write(f"    Max distance: {hand_metrics['max_kp_distance'].mean():.4f}\n")
            f.write("\n")
    
    print("Comparison summary saved to comparison_results/comparison_summary.txt")

if __name__ == "__main__":
    main() 