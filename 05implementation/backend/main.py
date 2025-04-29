from fastapi import FastAPI, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os
import shutil
from pathlib import Path

from api.routes import video_router, analysis_router, visualization_router

# Create uploads directory if it doesn't exist
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

app = FastAPI(
    title="AugMentor API",
    description="API for analyzing and augmenting egocentric videos of craft professions",
    version="0.1.0"
)

# CORS settings
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with actual frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files directory for uploaded videos
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

# Include routers
app.include_router(video_router.router, prefix="/api/videos", tags=["videos"])
app.include_router(analysis_router.router, prefix="/api/analysis", tags=["analysis"])
app.include_router(visualization_router.router, prefix="/api/visualization", tags=["visualization"])

@app.get("/")
async def root():
    return {"message": "Welcome to AugMentor API", "status": "ok"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True) 