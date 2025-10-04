"""
Content summarization module for the Build2Break (b2b) project.
Uses Gemini API to convert PDF text into structured scenes for video generation.
"""

import json
import os
from typing import Dict, List, Any, Optional
from llama_index.llms.gemini import Gemini
from llama_index.core.settings import Settings

from app.config import settings
from app.core.utils import save_json_file, validate_scenes_json


class ContentSummarizer:
    """Handles content summarization and scene generation using Gemini API."""
    
    def __init__(self):
        """Initialize the summarizer with Gemini API."""
        self.gemini_api_key = settings.GEMINI_API_KEY
        self.target_duration = settings.TARGET_VIDEO_DURATION
        self.min_scenes, self.max_scenes = settings.SCENES_COUNT
        
        # Initialize Gemini LLM
        if not self.gemini_api_key:
            raise ValueError("GEMINI_API_KEY is required for summarization")
        
        self.llm = Gemini(api_key=self.gemini_api_key)
        Settings.llm = self.llm
    
    def summarize_to_scenes(self, text_content: str, file_name: str = "PDF") -> Dict[str, Any]:
        """
        Convert PDF text content into structured scenes for video generation.
        
        Args:
            text_content: Extracted text from PDF
            file_name: Name of the source file for context
            
        Returns:
            Dictionary containing scenes data and metadata
            
        Raises:
            Exception: If summarization fails
        """
        try:
            # Create the prompt for Gemini
            prompt = self._create_summarization_prompt(text_content, file_name)
            
            # Get response from Gemini
            response = self.llm.complete(prompt)
            scenes_text = str(response)
            
            # Parse the response into structured data
            scenes_data = self._parse_gemini_response(scenes_text)
            
            # Validate the scenes data
            if not validate_scenes_json(scenes_data):
                raise Exception("Generated scenes data is invalid")
            
            # Create the final result
            result = {
                "scenes": scenes_data,
                "metadata": {
                    "source_file": file_name,
                    "total_scenes": len(scenes_data),
                    "target_duration": self.target_duration,
                    "generated_at": self._get_current_timestamp()
                }
            }
            
            return result
            
        except Exception as e:
            raise Exception(f"Failed to summarize content: {str(e)}")
    
    def _create_summarization_prompt(self, text_content: str, file_name: str) -> str:
        """
        Create a detailed prompt for Gemini to summarize content into scenes.
        
        Args:
            text_content: The text content to summarize
            file_name: Name of the source file
            
        Returns:
            Formatted prompt string
        """
        # Truncate text if too long (Gemini has token limits)
        max_chars = 8000  # Conservative limit
        if len(text_content) > max_chars:
            text_content = text_content[:max_chars] + "... [Content truncated]"
        
        prompt = f"""
You are an expert educational content creator specializing in creating engaging, short-form educational videos.

TASK: Convert the following PDF content into a {self.target_duration}-second educational video script with {self.min_scenes}-{self.max_scenes} short scenes.

SOURCE: {file_name}

CONTENT TO SUMMARIZE:
{text_content}

REQUIREMENTS:
1. Create {self.min_scenes}-{self.max_scenes} scenes that can fit in {self.target_duration} seconds total
2. Each scene should be 8-12 seconds long
3. Focus on the most important and engaging concepts
4. Use simple, clear language suitable for educational content
5. Make it engaging and easy to understand

OUTPUT FORMAT:
Return ONLY a valid JSON array with this exact structure:
[
  {{
    "scene_id": 1,
    "narration": "Brief, clear narration text for this scene (8-12 seconds)",
    "visual_prompt": "Simple doodle-style visual description for this scene"
  }},
  {{
    "scene_id": 2,
    "narration": "Brief, clear narration text for this scene (8-12 seconds)",
    "visual_prompt": "Simple doodle-style visual description for this scene"
  }}
]

VISUAL PROMPT GUIDELINES:
- Use simple, doodle-style descriptions
- Focus on basic shapes, symbols, and concepts
- Avoid complex details or realistic imagery
- Examples: "A simple sun with rays", "A basic house shape", "Arrows showing flow", "Simple stick figures"

NARRATION GUIDELINES:
- Keep each narration under 20 words
- Use active voice and simple sentences
- Make it conversational and engaging
- Avoid jargon or complex terms

IMPORTANT: Return ONLY the JSON array, no additional text or explanations.
"""
        return prompt
    
    def _parse_gemini_response(self, response_text: str) -> List[Dict[str, Any]]:
        """
        Parse Gemini's response into structured scenes data.
        
        Args:
            response_text: Raw response from Gemini
            
        Returns:
            List of scene dictionaries
            
        Raises:
            Exception: If parsing fails
        """
        try:
            # Clean the response text
            cleaned_text = response_text.strip()
            
            # Remove any markdown formatting if present
            if cleaned_text.startswith("```json"):
                cleaned_text = cleaned_text[7:]
            if cleaned_text.endswith("```"):
                cleaned_text = cleaned_text[:-3]
            
            # Parse JSON
            scenes_data = json.loads(cleaned_text)
            
            # Validate structure
            if not isinstance(scenes_data, list):
                raise Exception("Response is not a list")
            
            # Ensure each scene has required fields
            for i, scene in enumerate(scenes_data):
                if not isinstance(scene, dict):
                    raise Exception(f"Scene {i+1} is not a dictionary")
                
                required_fields = ["scene_id", "narration", "visual_prompt"]
                for field in required_fields:
                    if field not in scene:
                        raise Exception(f"Scene {i+1} missing required field: {field}")
                
                # Ensure scene_id is an integer
                if not isinstance(scene["scene_id"], int):
                    scene["scene_id"] = i + 1
            
            return scenes_data
            
        except json.JSONDecodeError as e:
            raise Exception(f"Failed to parse JSON response: {str(e)}")
        except Exception as e:
            raise Exception(f"Failed to parse scenes data: {str(e)}")
    
    def save_scenes_to_file(self, scenes_data: Dict[str, Any], file_id: str) -> str:
        """
        Save scenes data to a JSON file.
        
        Args:
            scenes_data: Scenes data dictionary
            file_id: Unique identifier for the file
            
        Returns:
            Path to the saved JSON file
        """
        return save_json_file(scenes_data, file_id, settings.OUTPUT_DIR)
    
    def _get_current_timestamp(self) -> str:
        """Get current timestamp in ISO format."""
        from datetime import datetime
        return datetime.utcnow().isoformat()
    
    def get_scenes_from_file(self, file_id: str) -> Optional[Dict[str, Any]]:
        """
        Load scenes data from a JSON file.
        
        Args:
            file_id: Unique identifier for the file
            
        Returns:
            Scenes data dictionary or None if not found
        """
        try:
            file_path = os.path.join(settings.OUTPUT_DIR, f"{file_id}.json")
            
            if not os.path.exists(file_path):
                return None
            
            with open(file_path, "r", encoding="utf-8") as f:
                return json.load(f)
                
        except Exception:
            return None


# Global summarizer instance
content_summarizer = ContentSummarizer()
