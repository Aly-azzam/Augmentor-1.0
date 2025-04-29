import os
import pandas as pd
import glob
import json
import matplotlib.pyplot as plt
import seaborn as sns
import shutil
from datetime import datetime

def check_folder_exists(folder_path):
    """Check if a folder exists and has content."""
    return os.path.exists(folder_path) and os.path.isdir(folder_path) and len(os.listdir(folder_path)) > 0

def list_folder_contents(folder_path):
    """List all files in a folder, with sizes and types."""
    if not check_folder_exists(folder_path):
        return []
    
    contents = []
    for root, dirs, files in os.walk(folder_path):
        for file in files:
            full_path = os.path.join(root, file)
            rel_path = os.path.relpath(full_path, folder_path)
            size = os.path.getsize(full_path)
            file_type = os.path.splitext(file)[1].lower()
            
            contents.append({
                'path': rel_path,
                'size': size,
                'type': file_type,
                'full_path': full_path
            })
    
    return contents

def compare_folders(folder1, folder2):
    """Compare the contents of two folders."""
    if not check_folder_exists(folder1) or not check_folder_exists(folder2):
        print(f"One or both folders don't exist or are empty.")
        return
    
    contents1 = list_folder_contents(folder1)
    contents2 = list_folder_contents(folder2)
    
    # Convert to DataFrames for easier comparison
    df1 = pd.DataFrame(contents1)
    df2 = pd.DataFrame(contents2)
    
    # Group files by type for comparison
    types1 = df1.groupby('type').count()['path'].reset_index()
    types2 = df2.groupby('type').count()['path'].reset_index()
    
    print(f"\nFile type comparison between '{folder1}' and '{folder2}':")
    print(f"{'Type':<10} {'Count in '+folder1:<20} {'Count in '+folder2:<20}")
    print("-" * 50)
    
    all_types = set(types1['type'].tolist() + types2['type'].tolist())
    for file_type in all_types:
        count1 = types1[types1['type'] == file_type]['path'].values[0] if file_type in types1['type'].values else 0
        count2 = types2[types2['type'] == file_type]['path'].values[0] if file_type in types2['type'].values else 0
        print(f"{file_type:<10} {count1:<20} {count2:<20}")
    
    # Find common files and unique files
    common_paths = set(df1['path']) & set(df2['path'])
    only_in_1 = set(df1['path']) - set(df2['path'])
    only_in_2 = set(df2['path']) - set(df1['path'])
    
    print(f"\nCommon files: {len(common_paths)}")
    print(f"Files only in '{folder1}': {len(only_in_1)}")
    print(f"Files only in '{folder2}': {len(only_in_2)}")
    
    return {
        'contents1': df1,
        'contents2': df2,
        'common_paths': common_paths,
        'only_in_1': only_in_1,
        'only_in_2': only_in_2
    }

def compare_csv_files(csv1_path, csv2_path):
    """Compare two CSV files and return differences."""
    if not os.path.exists(csv1_path) or not os.path.exists(csv2_path):
        return None
    
    try:
        df1 = pd.read_csv(csv1_path)
        df2 = pd.read_csv(csv2_path)
        
        # Check if they have the same columns
        if set(df1.columns) != set(df2.columns):
            print(f"CSV files have different columns:")
            print(f"Only in file 1: {set(df1.columns) - set(df2.columns)}")
            print(f"Only in file 2: {set(df2.columns) - set(df1.columns)}")
            return None
        
        # Check if they have the same number of rows
        if len(df1) != len(df2):
            print(f"CSV files have different number of rows: {len(df1)} vs {len(df2)}")
        
        return {
            'df1': df1,
            'df2': df2,
            'same_columns': set(df1.columns) == set(df2.columns),
            'same_rows': len(df1) == len(df2)
        }
    except Exception as e:
        print(f"Error comparing CSV files: {str(e)}")
        return None

def create_comparison_report(existing_folder='analysis', new_folder='analysis_results'):
    """Create a detailed comparison report between the existing and new analysis folders."""
    if not check_folder_exists(existing_folder):
        print(f"Warning: Existing analysis folder '{existing_folder}' not found or empty.")
        
    if not check_folder_exists(new_folder):
        print(f"Warning: New analysis folder '{new_folder}' not found or empty.")
        return
    
    # Create a report folder
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_folder = f"analysis_comparison_{timestamp}"
    os.makedirs(report_folder, exist_ok=True)
    
    # Write basic info to report
    with open(f"{report_folder}/comparison_report.txt", "w") as f:
        f.write("ANALYSIS FOLDER COMPARISON REPORT\n")
        f.write("================================\n\n")
        f.write(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        f.write(f"Comparing folders:\n")
        f.write(f"1. Existing: {os.path.abspath(existing_folder)}\n")
        f.write(f"2. New: {os.path.abspath(new_folder)}\n\n")
        
        # Compare folder contents
        if check_folder_exists(existing_folder) and check_folder_exists(new_folder):
            comparison = compare_folders(existing_folder, new_folder)
            
            # Write file type comparison
            f.write("File Type Comparison:\n")
            f.write("-" * 50 + "\n")
            
            contents1 = comparison['contents1']
            contents2 = comparison['contents2']
            
            types1 = contents1.groupby('type').count()['path'].reset_index()
            types2 = contents2.groupby('type').count()['path'].reset_index()
            
            f.write(f"{'Type':<10} {'Count in '+existing_folder:<20} {'Count in '+new_folder:<20}\n")
            f.write("-" * 50 + "\n")
            
            all_types = set(types1['type'].tolist() + types2['type'].tolist())
            for file_type in all_types:
                count1 = types1[types1['type'] == file_type]['path'].values[0] if file_type in types1['type'].values else 0
                count2 = types2[types2['type'] == file_type]['path'].values[0] if file_type in types2['type'].values else 0
                f.write(f"{file_type:<10} {count1:<20} {count2:<20}\n")
            
            # Write common and unique files
            f.write("\nFile Overlap:\n")
            f.write("-" * 50 + "\n")
            f.write(f"Common files: {len(comparison['common_paths'])}\n")
            f.write(f"Files only in '{existing_folder}': {len(comparison['only_in_1'])}\n")
            f.write(f"Files only in '{new_folder}': {len(comparison['only_in_2'])}\n\n")
            
            # List some of the unique files
            f.write("Sample of files only in existing folder:\n")
            for path in list(comparison['only_in_1'])[:10]:
                f.write(f"  - {path}\n")
            if len(comparison['only_in_1']) > 10:
                f.write(f"  ... and {len(comparison['only_in_1']) - 10} more\n")
            
            f.write("\nSample of files only in new folder:\n")
            for path in list(comparison['only_in_2'])[:10]:
                f.write(f"  - {path}\n")
            if len(comparison['only_in_2']) > 10:
                f.write(f"  ... and {len(comparison['only_in_2']) - 10} more\n")
            
            # Compare CSV files if they exist in both folders
            csv_files = [(file, file) for file in comparison['common_paths'] if file.lower().endswith('.csv')]
            
            if csv_files:
                f.write("\nCSV File Comparison:\n")
                f.write("-" * 50 + "\n")
                
                for csv1, csv2 in csv_files:
                    csv1_path = os.path.join(existing_folder, csv1)
                    csv2_path = os.path.join(new_folder, csv2)
                    
                    f.write(f"\nComparing {csv1}:\n")
                    
                    csv_comparison = compare_csv_files(csv1_path, csv2_path)
                    if csv_comparison:
                        f.write(f"  Same columns: {csv_comparison['same_columns']}\n")
                        f.write(f"  Same row count: {csv_comparison['same_rows']}\n")
                        
                        if csv_comparison['same_columns'] and not csv_comparison['same_rows']:
                            f.write(f"  Row count in existing file: {len(csv_comparison['df1'])}\n")
                            f.write(f"  Row count in new file: {len(csv_comparison['df2'])}\n")
            
            # Generate visualizations for the report
            f.write("\nVisualizations:\n")
            f.write("-" * 50 + "\n")
            
            # Create a bar chart comparing file types
            plt.figure(figsize=(12, 6))
            
            # Prepare data for plotting
            all_types_list = list(all_types)
            counts1 = []
            counts2 = []
            
            for file_type in all_types_list:
                count1 = types1[types1['type'] == file_type]['path'].values[0] if file_type in types1['type'].values else 0
                count2 = types2[types2['type'] == file_type]['path'].values[0] if file_type in types2['type'].values else 0
                counts1.append(count1)
                counts2.append(count2)
            
            # Plot
            x = range(len(all_types_list))
            width = 0.35
            
            plt.bar([i - width/2 for i in x], counts1, width, label=existing_folder)
            plt.bar([i + width/2 for i in x], counts2, width, label=new_folder)
            
            plt.xlabel('File Type')
            plt.ylabel('Count')
            plt.title('File Types Comparison Between Folders')
            plt.xticks(x, all_types_list)
            plt.legend()
            
            plt.tight_layout()
            plt.savefig(f"{report_folder}/file_types_comparison.png")
            plt.close()
            
            f.write(f"1. File types comparison chart saved to file_types_comparison.png\n")
            
            # Create a pie chart showing overlap
            plt.figure(figsize=(12, 6))
            
            only_in_existing = len(comparison['only_in_1'])
            common = len(comparison['common_paths'])
            only_in_new = len(comparison['only_in_2'])
            
            plt.subplot(1, 2, 1)
            plt.pie([only_in_existing, common], 
                   labels=[f'Only in {existing_folder}', 'Common'],
                   autopct='%1.1f%%')
            plt.title(f'Files in {existing_folder}')
            
            plt.subplot(1, 2, 2)
            plt.pie([only_in_new, common], 
                   labels=[f'Only in {new_folder}', 'Common'],
                   autopct='%1.1f%%')
            plt.title(f'Files in {new_folder}')
            
            plt.tight_layout()
            plt.savefig(f"{report_folder}/file_overlap_comparison.png")
            plt.close()
            
            f.write(f"2. File overlap comparison chart saved to file_overlap_comparison.png\n")
    
    # Copy a sample of files from both folders for direct comparison
    sample_files_folder = f"{report_folder}/sample_files"
    os.makedirs(f"{sample_files_folder}/{existing_folder}", exist_ok=True)
    os.makedirs(f"{sample_files_folder}/{new_folder}", exist_ok=True)
    
    # Copy image files for visual comparison
    if check_folder_exists(existing_folder) and check_folder_exists(new_folder):
        # Find common image files
        image_extensions = ['.png', '.jpg', '.jpeg', '.bmp', '.gif']
        image_files = [path for path in comparison['common_paths'] 
                      if any(path.lower().endswith(ext) for ext in image_extensions)]
        
        # Copy a sample of image files
        for image_file in image_files[:5]:  # Copy up to 5 images
            src1 = os.path.join(existing_folder, image_file)
            dst1 = os.path.join(sample_files_folder, existing_folder, os.path.basename(image_file))
            src2 = os.path.join(new_folder, image_file)
            dst2 = os.path.join(sample_files_folder, new_folder, os.path.basename(image_file))
            
            try:
                shutil.copy2(src1, dst1)
                shutil.copy2(src2, dst2)
            except Exception as e:
                print(f"Error copying file {image_file}: {str(e)}")
    
    print(f"Comparison report generated in folder: {report_folder}")
    return report_folder

if __name__ == "__main__":
    print("Starting analysis folder comparison...")
    
    # Check if the analysis folder exists
    if not check_folder_exists('analysis'):
        print("No existing 'analysis' folder found. Running only new analysis.")
        import analyze_skeleton_data
        analyze_skeleton_data.analyze_dataset()
    else:
        # Run the comparison
        report_folder = create_comparison_report('analysis', 'analysis_results')
    
    # Check if comparison_results folder exists from previous runs
    if check_folder_exists('comparison_results'):
        print("Found existing comparison_results folder. Comparing with analysis folder...")
        create_comparison_report('analysis', 'comparison_results')
    
    print("Analysis comparison complete!") 