"""
Utility functions for the Build2Break (b2b) project.
Contains helper functions for file operations, validation, and data processing.
"""

import os
import uuid
import json
from typing import Dict, List, Any, Optional
from datetime import datetime
import fitz  # PyMuPDF

from app.config import settings


def generate_file_id() -> str:
    """Generate a unique file ID using UUID."""
    return str(uuid.uuid4())


def validate_pdf_file(file_path: str) -> bool:
    """Validate that the file is a valid PDF."""
    try:
        # Check file extension
        if not file_path.lower().endswith('.pdf'):
            return False
        
        # Check if file exists
        if not os.path.exists(file_path):
            return False
        
        # Try to open with PyMuPDF to validate PDF structure
        doc = fitz.open(file_path)
        doc.close()
        return True
        
    except Exception:
        return False


def extract_text_from_pdf(file_path: str) -> str:
    """
    Extract text content from a PDF file using PyMuPDF.
    
    Args:
        file_path: Path to the PDF file
        
    Returns:
        Extracted text content as a string
        
    Raises:
        Exception: If PDF cannot be opened or text extraction fails
    """
    try:
        doc = fitz.open(file_path)
        text_content = []
        
        for page_num in range(len(doc)):
            page = doc.load_page(page_num)
            text_content.append(page.get_text())
        
        doc.close()
        return "\n".join(text_content)
        
    except Exception as e:
        raise Exception(f"Failed to extract text from PDF: {str(e)}")


def save_text_file(content: str, file_id: str, directory: str = None) -> str:
    """
    Save text content to a file.
    
    Args:
        content: Text content to save
        file_id: Unique identifier for the file
        directory: Directory to save in (defaults to uploads)
        
    Returns:
        Path to the saved file
    """
    if directory is None:
        directory = settings.UPLOAD_DIR
    
    os.makedirs(directory, exist_ok=True)
    file_path = os.path.join(directory, f"{file_id}.txt")
    
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(content)
    
    return file_path


def save_json_file(data: Dict[str, Any], file_id: str, directory: str = None) -> str:
    """
    Save data as JSON file.
    
    Args:
        data: Data to save as JSON
        file_id: Unique identifier for the file
        directory: Directory to save in (defaults to outputs)
        
    Returns:
        Path to the saved JSON file
    """
    if directory is None:
        directory = settings.OUTPUT_DIR
    
    os.makedirs(directory, exist_ok=True)
    file_path = os.path.join(directory, f"{file_id}.json")
    
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    
    return file_path


def load_json_file(file_path: str) -> Dict[str, Any]:
    """
    Load data from a JSON file.
    
    Args:
        file_path: Path to the JSON file
        
    Returns:
        Loaded data as dictionary
        
    Raises:
        Exception: If file cannot be read or parsed
    """
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        raise Exception(f"Failed to load JSON file {file_path}: {str(e)}")


def validate_scenes_json(scenes_data: List[Dict[str, Any]]) -> bool:
    """
    Validate that scenes data has the correct structure.
    
    Args:
        scenes_data: List of scene dictionaries
        
    Returns:
        True if valid, False otherwise
    """
    if not isinstance(scenes_data, list):
        return False
    
    for scene in scenes_data:
        if not isinstance(scene, dict):
            return False
        
        required_fields = ["scene_id", "narration", "visual_prompt"]
        if not all(field in scene for field in required_fields):
            return False
        
        # Validate field types
        if not isinstance(scene["scene_id"], int):
            return False
        if not isinstance(scene["narration"], str) or not scene["narration"].strip():
            return False
        if not isinstance(scene["visual_prompt"], str) or not scene["visual_prompt"].strip():
            return False
    
    return True


def get_file_info(file_path: str) -> Dict[str, Any]:
    """
    Get information about a file.
    
    Args:
        file_path: Path to the file
        
    Returns:
        Dictionary with file information
    """
    if not os.path.exists(file_path):
        return {"exists": False}
    
    stat = os.stat(file_path)
    return {
        "exists": True,
        "size": stat.st_size,
        "created": datetime.fromtimestamp(stat.st_ctime).isoformat(),
        "modified": datetime.fromtimestamp(stat.st_mtime).isoformat(),
        "filename": os.path.basename(file_path)
    }


def clean_text(text: str) -> str:
    """
    Clean extracted text by removing extra whitespace and normalizing.
    
    Args:
        text: Raw text content
        
    Returns:
        Cleaned text content
    """
    # Remove excessive whitespace
    lines = text.split('\n')
    cleaned_lines = []
    
    for line in lines:
        cleaned_line = line.strip()
        if cleaned_line:  # Only add non-empty lines
            cleaned_lines.append(cleaned_line)
    
    return '\n'.join(cleaned_lines)
