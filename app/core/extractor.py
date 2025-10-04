"""
PDF text extraction module for the Build2Break (b2b) project.
Handles PDF upload, validation, and text extraction using PyMuPDF.
"""

import os
import uuid
from typing import Dict, Any, Optional
from fastapi import UploadFile, HTTPException

from app.config import settings
from app.core.utils import (
    generate_file_id, 
    validate_pdf_file, 
    extract_text_from_pdf, 
    save_text_file,
    clean_text,
    get_file_info
)


class PDFExtractor:
    """Handles PDF file processing and text extraction."""
    
    def __init__(self):
        """Initialize the PDF extractor."""
        self.upload_dir = settings.UPLOAD_DIR
        self.max_file_size = settings.MAX_FILE_SIZE
        self.allowed_extensions = settings.ALLOWED_EXTENSIONS
    
    async def upload_and_extract(self, file: UploadFile) -> Dict[str, Any]:
        """
        Upload a PDF file and extract its text content.
        
        Args:
            file: FastAPI UploadFile object
            
        Returns:
            Dictionary containing file_id, file_path, text_path, and metadata
            
        Raises:
            HTTPException: If file validation or extraction fails
        """
        try:
            # Generate unique file ID
            file_id = generate_file_id()
            
            # Validate file
            await self._validate_file(file)
            
            # Save uploaded file
            pdf_path = await self._save_uploaded_file(file, file_id)
            
            # Extract text from PDF
            raw_text = extract_text_from_pdf(pdf_path)
            cleaned_text = clean_text(raw_text)
            
            # Save extracted text
            text_path = save_text_file(cleaned_text, file_id, self.upload_dir)
            
            # Get file information
            file_info = get_file_info(pdf_path)
            
            return {
                "file_id": file_id,
                "file_name": file.filename,
                "pdf_path": pdf_path,
                "text_path": text_path,
                "text_length": len(cleaned_text),
                "file_info": file_info,
                "status": "success"
            }
            
        except Exception as e:
            raise HTTPException(
                status_code=400, 
                detail=f"Failed to process PDF: {str(e)}"
            )
    
    async def _validate_file(self, file: UploadFile) -> None:
        """
        Validate the uploaded file.
        
        Args:
            file: FastAPI UploadFile object
            
        Raises:
            HTTPException: If validation fails
        """
        # Check file size
        if file.size and file.size > self.max_file_size:
            raise HTTPException(
                status_code=413,
                detail=f"File too large. Maximum size is {self.max_file_size / (1024*1024):.1f}MB"
            )
        
        # Check file extension
        if not file.filename:
            raise HTTPException(status_code=400, detail="No filename provided")
        
        file_ext = os.path.splitext(file.filename)[1].lower()
        if file_ext not in self.allowed_extensions:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid file type. Allowed types: {', '.join(self.allowed_extensions)}"
            )
        
        # Check content type
        if file.content_type and not file.content_type.startswith('application/pdf'):
            raise HTTPException(
                status_code=400,
                detail="Invalid content type. Expected PDF file"
            )
    
    async def _save_uploaded_file(self, file: UploadFile, file_id: str) -> str:
        """
        Save the uploaded file to disk.
        
        Args:
            file: FastAPI UploadFile object
            file_id: Unique identifier for the file
            
        Returns:
            Path to the saved file
            
        Raises:
            HTTPException: If file saving fails
        """
        try:
            # Ensure upload directory exists
            os.makedirs(self.upload_dir, exist_ok=True)
            
            # Create file path
            file_path = os.path.join(self.upload_dir, f"{file_id}.pdf")
            
            # Read file content
            content = await file.read()
            
            # Save file
            with open(file_path, "wb") as f:
                f.write(content)
            
            # Validate the saved PDF
            if not validate_pdf_file(file_path):
                os.remove(file_path)  # Clean up invalid file
                raise HTTPException(
                    status_code=400,
                    detail="Invalid PDF file. File may be corrupted."
                )
            
            return file_path
            
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Failed to save uploaded file: {str(e)}"
            )
    
    def get_extracted_text(self, file_id: str) -> Optional[str]:
        """
        Retrieve extracted text for a given file ID.
        
        Args:
            file_id: Unique identifier for the file
            
        Returns:
            Extracted text content or None if not found
        """
        text_path = os.path.join(self.upload_dir, f"{file_id}.txt")
        
        if not os.path.exists(text_path):
            return None
        
        try:
            with open(text_path, "r", encoding="utf-8") as f:
                return f.read()
        except Exception:
            return None
    
    def delete_files(self, file_id: str) -> bool:
        """
        Delete all files associated with a file ID.
        
        Args:
            file_id: Unique identifier for the file
            
        Returns:
            True if files were deleted successfully, False otherwise
        """
        try:
            pdf_path = os.path.join(self.upload_dir, f"{file_id}.pdf")
            text_path = os.path.join(self.upload_dir, f"{file_id}.txt")
            
            deleted = False
            
            if os.path.exists(pdf_path):
                os.remove(pdf_path)
                deleted = True
            
            if os.path.exists(text_path):
                os.remove(text_path)
                deleted = True
            
            return deleted
            
        except Exception:
            return False


# Global extractor instance
pdf_extractor = PDFExtractor()
