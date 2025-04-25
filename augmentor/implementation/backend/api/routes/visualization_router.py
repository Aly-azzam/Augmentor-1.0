from fastapi import APIRouter, HTTPException, Path, Body, BackgroundTasks
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import os
from pathlib import Path as FilePath
import json

# Directory for visualization results
VISUALIZATION_DIR = FilePath("visualization_results")
VISUALIZATION_DIR.mkdir(exist_ok=True)

ANALYSIS_DIR = FilePath("analysis_results")
UPLOAD_DIR = FilePath("uploads")

router = APIRouter()

class VisualizationRequest(BaseModel):
    analysis_id: str
    visualizations: List[Dict[str, Any]]  # List of visualization configs

class VisualizationResult(BaseModel):
    visualization_id: str
    analysis_id: str
    status: str
    progress: Optional[float] = 0.0
    output_video_url: Optional[str] = None

# In-memory storage for visualization jobs status
visualization_jobs = {}

@router.post("/generate/", response_model=VisualizationResult)
async def generate_visualization(request: VisualizationRequest, background_tasks: BackgroundTasks):
    """
    Generate visualizations based on analysis results
    """
    analysis_id = request.analysis_id
    
    # Check if analysis exists and is complete
    analysis_dir = ANALYSIS_DIR / analysis_id
    analysis_file = analysis_dir / "analysis_results.json"
    
    if not analysis_file.exists():
        raise HTTPException(status_code=404, detail="Analysis results not found")
    
    # Generate unique visualization ID
    visualization_id = f"viz_{analysis_id}"
    
    # Create a results directory for this visualization
    viz_dir = VISUALIZATION_DIR / visualization_id
    viz_dir.mkdir(exist_ok=True)
    
    # Initialize visualization job status
    visualization_jobs[visualization_id] = {
        "status": "started",
        "progress": 0.0,
        "analysis_id": analysis_id,
        "visualizations": request.visualizations
    }
    
    # Extract video_id from analysis_id
    video_id = analysis_id.replace("analysis_", "")
    video_path = str(UPLOAD_DIR / video_id)
    
    # Start visualization generation in background
    background_tasks.add_task(
        generate_visualization_task, 
        visualization_id=visualization_id, 
        analysis_id=analysis_id,
        video_path=video_path,
        visualization_configs=request.visualizations,
        output_dir=str(viz_dir)
    )
    
    return VisualizationResult(
        visualization_id=visualization_id,
        analysis_id=analysis_id,
        status="started",
        progress=0.0
    )

def generate_visualization_task(visualization_id: str, analysis_id: str, video_path: str, 
                               visualization_configs: List[Dict[str, Any]], output_dir: str):
    """
    Background task to generate visualizations
    """
    try:
        visualization_jobs[visualization_id]["status"] = "processing"
        
        # Load analysis results
        analysis_file = ANALYSIS_DIR / analysis_id / "analysis_results.json"
        with open(analysis_file, "r") as f:
            analysis_results = json.load(f)
        
        # TODO: Implement actual visualization generation
        # This would use OpenCV, MoviePy, or similar to generate overlays
        
        # For now, we'll just simulate the process
        import time
        time.sleep(5)  # Simulate processing time
        
        # Output video path
        output_video = os.path.join(output_dir, "augmented_video.mp4")
        
        # Create a dummy output file
        with open(output_video, "w") as f:
            f.write("Dummy video file")
        
        # Update job status
        visualization_jobs[visualization_id]["status"] = "completed"
        visualization_jobs[visualization_id]["progress"] = 1.0
        visualization_jobs[visualization_id]["output_video_url"] = f"/visualizations/{visualization_id}/augmented_video.mp4"
        
    except Exception as e:
        # Update job status on error
        visualization_jobs[visualization_id]["status"] = "failed"
        visualization_jobs[visualization_id]["error"] = str(e)

@router.get("/status/{visualization_id}", response_model=VisualizationResult)
async def get_visualization_status(visualization_id: str = Path(...)):
    """
    Get the status of a visualization job
    """
    if visualization_id not in visualization_jobs:
        raise HTTPException(status_code=404, detail="Visualization job not found")
    
    job = visualization_jobs[visualization_id]
    
    return VisualizationResult(
        visualization_id=visualization_id,
        analysis_id=job["analysis_id"],
        status=job["status"],
        progress=job["progress"],
        output_video_url=job.get("output_video_url")
    )

@router.get("/templates/")
async def get_visualization_templates():
    """
    Get available visualization templates
    """
    templates = [
        {
            "id": "hand_tracking",
            "name": "Hand Movement Tracking",
            "description": "Visualizes hand movements with trails",
            "parameters": {
                "trail_length": {"type": "int", "default": 10, "min": 1, "max": 30},
                "color": {"type": "string", "default": "red"}
            }
        },
        {
            "id": "object_highlight",
            "name": "Object Highlighting",
            "description": "Highlights detected objects with bounding boxes",
            "parameters": {
                "highlight_color": {"type": "string", "default": "blue"},
                "label_size": {"type": "float", "default": 1.0, "min": 0.5, "max": 2.0}
            }
        },
        {
            "id": "motion_heatmap",
            "name": "Motion Heatmap",
            "description": "Creates a heatmap of motion intensity",
            "parameters": {
                "opacity": {"type": "float", "default": 0.5, "min": 0.1, "max": 0.9},
                "colormap": {"type": "string", "default": "jet", "options": ["jet", "plasma", "viridis"]}
            }
        },
        {
            "id": "gesture_annotation",
            "name": "Gesture Annotation",
            "description": "Adds textual annotations for detected gestures",
            "parameters": {
                "font_size": {"type": "float", "default": 1.0, "min": 0.5, "max": 2.0},
                "position": {"type": "string", "default": "top", "options": ["top", "bottom"]}
            }
        }
    ]
    
    return {"templates": templates} 