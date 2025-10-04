"""
Parse route for the Build2Break (b2b) project.
Handles PDF parsing and scene generation endpoints.
"""

from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from fastapi.responses import JSONResponse
from typing import Dict, Any, Optional

from app.core.extractor import pdf_extractor
from app.core.summarizer import content_summarizer
from app.core.utils import generate_file_id


# Create router for parse-related endpoints
router = APIRouter(prefix="/parse", tags=["parse"])


@router.post("/pdf/")
async def parse_pdf(file: UploadFile = File(...)) -> Dict[str, Any]:
    """
    Parse a PDF file and generate scenes for video creation.
    
    This endpoint:
    1. Uploads and validates the PDF file
    2. Extracts text content from the PDF
    3. Uses Gemini AI to summarize content into scenes
    4. Saves the scenes as JSON for the animator branch
    
    Args:
        file: PDF file to parse
        
    Returns:
        Dictionary containing:
        - file_id: Unique identifier for the processed file
        - scenes_file_path: Path to the generated scenes JSON
        - metadata: Information about the processing
        - status: Processing status
        
    Raises:
        HTTPException: If processing fails at any step
    """
    try:
        # Step 1: Upload and extract text from PDF
        extraction_result = await pdf_extractor.upload_and_extract(file)
        file_id = extraction_result["file_id"]
        file_name = extraction_result["file_name"]
        
        # Step 2: Get extracted text
        text_content = pdf_extractor.get_extracted_text(file_id)
        if not text_content:
            raise HTTPException(
                status_code=500,
                detail="Failed to retrieve extracted text"
            )
        
        # Step 3: Summarize content into scenes using Gemini
        scenes_data = content_summarizer.summarize_to_scenes(
            text_content=text_content,
            file_name=file_name
        )
        
        # Step 4: Save scenes to JSON file
        scenes_file_path = content_summarizer.save_scenes_to_file(scenes_data, file_id)
        
        # Step 5: Return success response
        return {
            "file_id": file_id,
            "file_name": file_name,
            "scenes_file_path": scenes_file_path,
            "scenes_count": scenes_data["metadata"]["total_scenes"],
            "text_length": extraction_result["text_length"],
            "status": "success",
            "message": "PDF parsed successfully and scenes generated",
            "metadata": {
                "processing_steps": [
                    "PDF upload and validation",
                    "Text extraction",
                    "Content summarization with Gemini AI",
                    "Scenes JSON generation"
                ],
                "ready_for_animation": True
            }
        }
        
    except HTTPException:
        # Re-raise HTTP exceptions as-is
        raise
    except Exception as e:
        # Handle any other exceptions
        raise HTTPException(
            status_code=500,
            detail=f"Failed to parse PDF: {str(e)}"
        )


@router.get("/scenes/{file_id}")
async def get_scenes(file_id: str) -> Dict[str, Any]:
    """
    Retrieve generated scenes for a processed PDF.
    
    Args:
        file_id: Unique identifier for the processed file
        
    Returns:
        Dictionary containing scenes data and metadata
        
    Raises:
        HTTPException: If scenes not found
    """
    try:
        scenes_data = content_summarizer.get_scenes_from_file(file_id)
        
        if not scenes_data:
            raise HTTPException(
                status_code=404,
                detail=f"No scenes found for file_id: {file_id}"
            )
        
        return {
            "file_id": file_id,
            "scenes": scenes_data["scenes"],
            "metadata": scenes_data["metadata"],
            "status": "success"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve scenes: {str(e)}"
        )


@router.get("/status/{file_id}")
async def get_processing_status(file_id: str) -> Dict[str, Any]:
    """
    Get the processing status for a file.
    
    Args:
        file_id: Unique identifier for the file
        
    Returns:
        Dictionary containing processing status and file information
    """
    try:
        # Check if scenes file exists
        scenes_data = content_summarizer.get_scenes_from_file(file_id)
        
        # Check if text file exists
        text_content = pdf_extractor.get_extracted_text(file_id)
        
        status = "processing"
        if scenes_data and text_content:
            status = "completed"
        elif text_content:
            status = "text_extracted"
        else:
            status = "not_found"
        
        return {
            "file_id": file_id,
            "status": status,
            "has_text": text_content is not None,
            "has_scenes": scenes_data is not None,
            "scenes_count": scenes_data["metadata"]["total_scenes"] if scenes_data else 0
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get processing status: {str(e)}"
        )


@router.delete("/cleanup/{file_id}")
async def cleanup_files(file_id: str) -> Dict[str, Any]:
    """
    Clean up all files associated with a file_id.
    
    Args:
        file_id: Unique identifier for the file
        
    Returns:
        Dictionary confirming cleanup status
    """
    try:
        # Delete PDF and text files
        pdf_deleted = pdf_extractor.delete_files(file_id)
        
        # Delete scenes JSON file
        import os
        scenes_file_path = os.path.join("app/outputs", f"{file_id}.json")
        scenes_deleted = False
        if os.path.exists(scenes_file_path):
            os.remove(scenes_file_path)
            scenes_deleted = True
        
        return {
            "file_id": file_id,
            "pdf_deleted": pdf_deleted,
            "scenes_deleted": scenes_deleted,
            "status": "cleanup_completed"
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to cleanup files: {str(e)}"
        )
