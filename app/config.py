"""
Configuration settings for the Build2Break (b2b) project.
Contains all environment variables and application settings.
"""

import os
from typing import Optional
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Settings:
    """Application settings and configuration."""
    
    # API Keys
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    
    # Directory paths
    UPLOAD_DIR: str = "app/uploads"
    OUTPUT_DIR: str = "app/outputs"
    ASSETS_DIR: str = "app/assets"
    
    # File settings
    MAX_FILE_SIZE: int = 50 * 1024 * 1024  # 50MB
    ALLOWED_EXTENSIONS: list = [".pdf"]
    
    # Video settings
    TARGET_VIDEO_DURATION: int = 60  # seconds
    SCENES_COUNT: tuple = (4, 6)  # min, max scenes
    
    # CORS settings
    CORS_ORIGINS: list = ["http://localhost:3000"]
    
    # Validation
    def validate(self) -> bool:
        """Validate that all required settings are present."""
        if not self.GEMINI_API_KEY:
            raise ValueError("GEMINI_API_KEY is required but not found in environment variables")
        
        # Create directories if they don't exist
        os.makedirs(self.UPLOAD_DIR, exist_ok=True)
        os.makedirs(self.OUTPUT_DIR, exist_ok=True)
        os.makedirs(self.ASSETS_DIR, exist_ok=True)
        
        return True

# Global settings instance
settings = Settings()
