import json
import os
import pandas as pd
import numpy as np

def preprocess_skeleton_data():
    """
    This script preprocesses the skeleton_data.json file and embeds it directly
    into the HTML file to avoid CORS issues when viewing locally.
    """
    # File paths
    script_dir = os.path.dirname(os.path.abspath(__file__))
    parent_dir = os.path.dirname(script_dir)
    
    # Try to locate skeleton_data.json in various places
    json_paths = [
        os.path.join(script_dir, 'skeleton_data.json'),  # Same directory as script
        os.path.join(parent_dir, 'skeleton_data.json'),  # Parent directory
    ]
    
    json_file = None
    for path in json_paths:
        if os.path.exists(path):
            json_file = path
            print(f"Found skeleton_data.json at: {json_file}")
            break
    
    if not json_file:
        raise FileNotFoundError("Could not find skeleton_data.json file")
    
    # Load the JSON data
    print("Loading skeleton data...")
    with open(json_file, 'r') as f:
        skeleton_data = json.load(f)
    
    # Convert the data if needed (example: convert to pandas, process, then back to JSON)
    # For demonstration, we're just using the raw JSON data
    
    # For large files, you might want to optimize the data here
    # Example: Remove unnecessary fields, compress coordinates, etc.
    
    # HTML file to modify
    html_file = os.path.join(script_dir, 'craeft-skeleton-coordinates-analysis.html')
    if not os.path.exists(html_file):
        raise FileNotFoundError(f"HTML file not found: {html_file}")
    
    # Read HTML content
    with open(html_file, 'r', encoding='utf-8') as f:
        html_content = f.read()
    
    # Convert data to JavaScript
    json_str = json.dumps(skeleton_data)
    
    # Look for the marker to replace with actual data
    marker = "// const embeddedData = %SKELETON_DATA_JSON%; // Python will replace this"
    replacement = f"const embeddedData = {json_str};\n                skeletonData = embeddedData;"
    
    if marker not in html_content:
        print("Warning: Marker not found in HTML file. Make sure you've updated the HTML file first.")
        return
    
    # Replace the marker with the actual data
    new_html_content = html_content.replace(marker, replacement)
    
    # Write back to a new HTML file to avoid overwriting the original
    output_file = os.path.join(script_dir, 'craeft-skeleton-coordinates-analysis-embedded.html')
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(new_html_content)
    
    print(f"Successfully embedded data into: {output_file}")
    print(f"Open this file in your browser to view the report with embedded data")

if __name__ == "__main__":
    try:
        preprocess_skeleton_data()
    except Exception as e:
        print(f"Error: {str(e)}") 