from fastapi import APIRouter, File, UploadFile, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse
from pathlib import Path
import os
import shutil
import uuid
from typing import List

# Create uploads directory if it doesn't exist
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

router = APIRouter()

@router.post("/upload/")
async def upload_video(file: UploadFile = File(...)):
    """
    Upload a new video file for analysis.
    Returns a unique identifier for the uploaded video.
    """
    if not file.filename.lower().endswith(('.mp4', '.avi', '.mov', '.webm')):
        raise HTTPException(status_code=400, detail="Unsupported file format. Please upload MP4, AVI, MOV, or WEBM files.")
    
    # Generate a unique filename
    file_extension = file.filename.split('.')[-1]
    unique_filename = f"{uuid.uuid4()}.{file_extension}"
    file_path = UPLOAD_DIR / unique_filename
    
    # Save the uploaded file
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    return {"file_id": unique_filename, "original_filename": file.filename, "status": "uploaded"}

@router.get("/list/")
async def list_videos():
    """
    List all uploaded videos
    """
    videos = []
    for file in UPLOAD_DIR.glob("*"):
        if file.suffix.lower() in ['.mp4', '.avi', '.mov', '.webm']:
            videos.append({
                "file_id": file.name,
                "file_size": file.stat().st_size,
                "upload_date": file.stat().st_ctime,
            })
    
    return {"videos": videos}

@router.get("/{file_id}")
async def get_video_info(file_id: str):
    """
    Get information about a specific video
    """
    file_path = UPLOAD_DIR / file_id
    
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Video not found")
    
    return {
        "file_id": file_id,
        "file_size": file_path.stat().st_size,
        "upload_date": file_path.stat().st_ctime,
        "url": f"/uploads/{file_id}"
    }

@router.delete("/{file_id}")
async def delete_video(file_id: str):
    """
    Delete a specific video
    """
    file_path = UPLOAD_DIR / file_id
    
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Video not found")
    
    os.remove(file_path)
    
    return {"status": "deleted", "file_id": file_id} 