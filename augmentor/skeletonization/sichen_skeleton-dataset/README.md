# Skeleton Data Analysis

This repository contains tools for analyzing skeleton data from hand tracking datasets. The dataset contains 3D and 2D keypoints for left and right hands across different categories.

## Scripts

### 1. Basic Analysis Script (`analyze_skeleton_data.py`)

This script performs basic analysis of the skeleton data:

- Loads skeleton data from JSON files
- Converts data to pandas DataFrames for analysis
- Calculates basic statistics (frame counts, keypoint counts)
- Visualizes sample frames with 3D keypoints
- Analyzes coordinate ranges

Usage:

```bash
python analyze_skeleton_data.py
```

### 2. Advanced Analysis Script (`advanced_analysis.py`)

This script builds upon the basic analysis to perform more in-depth analysis:

- Calculates hand metrics (dispersion, hand span, distances between keypoints)
- Analyzes keypoint movement patterns over time
- Computes velocities and accelerations
- Creates 3D trajectory visualizations
- Computes similarity matrices between different categories
- Exports analysis results as CSV and visualizations as PNG

Usage:

```bash
python advanced_analysis.py
```

### 3. Example Analysis Script (`example_analysis.py`)

This script demonstrates how to analyze a specific category in detail:

- Focuses on a single category (default is "glass")
- Creates detailed visualizations of hand keypoints in 2D and 3D
- Analyzes keypoint position variability
- Shows distribution of coordinates
- Saves results to category-specific output directory

Usage:

```bash
python example_analysis.py [category_path]
```

Where `category_path` is optional and defaults to "glass" if not provided.

Example:

```bash
python example_analysis.py leather
```

### 4. Category Comparison Script (`compare_categories.py`)

This script specifically focuses on comparing data between different categories:

- Loads data from all categories with skeleton_data.json files
- Compares hand positions across categories using boxplots
- Creates bar charts comparing various hand metrics 
- Visualizes how categories cluster in 3D space
- Generates 2D projections for easier interpretation
- Exports comparison results as CSV and visualizations

Usage:

```bash
python compare_categories.py
```

Results are saved to the `comparison_results` directory.

## Data Structure

The skeleton data is stored in JSON files with the following structure:

- Each file contains multiple frames
- Each frame has:
  - Image name
  - Left and/or right hand data
  - 3D keypoints (x, y, z coordinates)
  - 2D keypoints (x, y coordinates)
  - Camera translation information

## Analysis Results

The analysis results are saved to various directories:

- `analysis_results`: Results from basic and advanced analysis
- `analysis_results_[category]`: Results from example analysis for specific categories 
- `comparison_results`: Results from category comparisons

Types of outputs include:
- Visualizations of hand keypoints
- 3D trajectory plots
- Velocity graphs
- Category similarity heatmaps
- Statistical summaries in CSV format
- Comparative boxplots and bar charts

## Required Libraries

- pandas
- numpy
- matplotlib
- seaborn
- mpl_toolkits.mplot3d (part of matplotlib)

Install required packages:

```bash
pip install -r requirements.txt
``` 