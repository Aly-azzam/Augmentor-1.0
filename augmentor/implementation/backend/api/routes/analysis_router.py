from fastapi import APIRouter, BackgroundTasks, HTTPException, Path
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import os
from pathlib import Path as FilePath
import json

from cv.hand_detector import HandDetector
from cv.object_detector import ObjectDetector
from cv.motion_analyzer import MotionAnalyzer

# Directory for analysis results
ANALYSIS_DIR = FilePath("analysis_results")
ANALYSIS_DIR.mkdir(exist_ok=True)

UPLOAD_DIR = FilePath("uploads")

router = APIRouter()

class AnalysisRequest(BaseModel):
    video_id: str
    analyzers: List[str]  # hand, object, motion, all

class AnalysisResult(BaseModel):
    analysis_id: str
    video_id: str
    status: str
    progress: Optional[float] = 0.0
    results: Optional[Dict[str, Any]] = None

# In-memory storage for analysis jobs status
analysis_jobs = {}

@router.post("/start/", response_model=AnalysisResult)
async def start_analysis(request: AnalysisRequest, background_tasks: BackgroundTasks):
    """
    Start analyzing a video with specified analyzers.
    Returns an analysis ID to track the job progress.
    """
    video_path = UPLOAD_DIR / request.video_id
    
    if not video_path.exists():
        raise HTTPException(status_code=404, detail="Video not found")
    
    # Generate unique analysis ID based on video ID
    analysis_id = f"analysis_{request.video_id}"
    
    # Create a results directory for this analysis
    result_dir = ANALYSIS_DIR / analysis_id
    result_dir.mkdir(exist_ok=True)
    
    # Initialize analysis job status
    analysis_jobs[analysis_id] = {
        "status": "started",
        "progress": 0.0,
        "video_id": request.video_id,
        "analyzers": request.analyzers
    }
    
    # Start analysis in background
    background_tasks.add_task(
        perform_analysis, 
        analysis_id=analysis_id, 
        video_path=str(video_path), 
        analyzers=request.analyzers,
        result_dir=str(result_dir)
    )
    
    return AnalysisResult(
        analysis_id=analysis_id,
        video_id=request.video_id,
        status="started",
        progress=0.0
    )

def perform_analysis(analysis_id: str, video_path: str, analyzers: List[str], result_dir: str):
    """
    Background task to perform video analysis
    """
    try:
        analysis_jobs[analysis_id]["status"] = "processing"
        
        results = {}
        
        # Initialize analyzers
        if "hand" in analyzers or "all" in analyzers:
            hand_detector = HandDetector()
            results["hands"] = hand_detector.analyze(video_path)
            analysis_jobs[analysis_id]["progress"] = 0.25
        
        if "object" in analyzers or "all" in analyzers:
            object_detector = ObjectDetector()
            results["objects"] = object_detector.analyze(video_path)
            analysis_jobs[analysis_id]["progress"] = 0.5
        
        if "motion" in analyzers or "all" in analyzers:
            motion_analyzer = MotionAnalyzer()
            results["motion"] = motion_analyzer.analyze(video_path)
            analysis_jobs[analysis_id]["progress"] = 0.75
        
        # Save results to disk
        result_file = os.path.join(result_dir, "analysis_results.json")
        with open(result_file, "w") as f:
            json.dump(results, f, indent=2)
        
        # Update job status
        analysis_jobs[analysis_id]["status"] = "completed"
        analysis_jobs[analysis_id]["progress"] = 1.0
        analysis_jobs[analysis_id]["results"] = results
        
    except Exception as e:
        # Update job status on error
        analysis_jobs[analysis_id]["status"] = "failed"
        analysis_jobs[analysis_id]["error"] = str(e)

@router.get("/status/{analysis_id}", response_model=AnalysisResult)
async def get_analysis_status(analysis_id: str = Path(...)):
    """
    Get the status of an analysis job
    """
    if analysis_id not in analysis_jobs:
        raise HTTPException(status_code=404, detail="Analysis job not found")
    
    job = analysis_jobs[analysis_id]
    
    return AnalysisResult(
        analysis_id=analysis_id,
        video_id=job["video_id"],
        status=job["status"],
        progress=job["progress"],
        results=job.get("results")
    )

@router.get("/results/{analysis_id}")
async def get_analysis_results(analysis_id: str = Path(...)):
    """
    Get the results of a completed analysis job
    """
    if analysis_id not in analysis_jobs:
        raise HTTPException(status_code=404, detail="Analysis job not found")
    
    job = analysis_jobs[analysis_id]
    
    if job["status"] != "completed":
        raise HTTPException(status_code=400, detail=f"Analysis job is not completed. Current status: {job['status']}")
    
    # Load results from file
    result_dir = ANALYSIS_DIR / analysis_id
    result_file = result_dir / "analysis_results.json"
    
    if not result_file.exists():
        raise HTTPException(status_code=404, detail="Analysis results file not found")
    
    with open(result_file, "r") as f:
        results = json.load(f)
    
    return results 