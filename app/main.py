"""
Main FastAPI application for the Build2Break (b2b) project.
Integrates PDF parsing and scene generation functionality.

This is the updated main.py that combines the existing PDF-QA backend
with the new parser branch functionality.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

from app.config import settings
from app.routes.parse_route import router as parse_router

# Validate settings
try:
    settings.validate()
except ValueError as e:
    print(f"Configuration error: {e}")
    print("Please check your .env file and ensure GEMINI_API_KEY is set")
    exit(1)

# Create FastAPI application
app = FastAPI(
    title="Build2Break (b2b) - PDF to Video Converter",
    description="AI pipeline that converts PDFs into short, doodle-style educational videos",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(parse_router)

# Note: generate_route is blank stub for animator branch
# When animator team implements it, they can uncomment this:
# app.include_router(generate_router)


@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "message": "Build2Break (b2b) - PDF to Video Converter API",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "parse": "/parse/",
            "generate": "/generate/",
            "docs": "/docs",
            "health": "/health"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "message": "API is running successfully",
        "configuration": {
            "upload_dir": settings.UPLOAD_DIR,
            "output_dir": settings.OUTPUT_DIR,
            "gemini_configured": bool(settings.GEMINI_API_KEY)
        }
    }


@app.get("/info")
async def get_info():
    """Get detailed API information."""
    return {
        "project": "Build2Break (b2b)",
        "description": "AI pipeline that converts PDFs into short, doodle-style educational videos",
        "branches": {
            "parser": {
                "status": "implemented",
                "description": "PDF text extraction and scene generation using Gemini AI",
                "endpoints": [
                    "POST /parse/pdf/ - Parse PDF and generate scenes",
                    "GET /parse/scenes/{file_id} - Get generated scenes",
                    "GET /parse/status/{file_id} - Get processing status",
                    "DELETE /parse/cleanup/{file_id} - Clean up files"
                ]
            },
            "animator": {
                "status": "blank_stub",
                "description": "Video generation from scenes (blank files ready for implementation)",
                "files": [
                    "app/core/visuals.py - Visual generation (blank)",
                    "app/core/narrator.py - Audio generation (blank)",
                    "app/routes/generate_route.py - Video endpoints (blank)"
                ]
            }
        },
        "data_format": {
            "scenes_json": {
                "description": "Shared data format between parser and animator branches",
                "example": [
                    {
                        "scene_id": 1,
                        "narration": "The sun heats up the Earth.",
                        "visual_prompt": "A simple doodle of the sun shining over the globe."
                    }
                ]
            }
        }
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
