"""
Test cases for the parser branch functionality.
Tests PDF extraction, summarization, and scene generation.
"""

import pytest
import os
import json
from unittest.mock import Mock, patch
from fastapi.testclient import TestClient

from app.main import app
from app.core.extractor import PDFExtractor
from app.core.summarizer import ContentSummarizer
from app.core.utils import validate_scenes_json


client = TestClient(app)


class TestPDFExtractor:
    """Test cases for PDF extraction functionality."""
    
    def test_generate_file_id(self):
        """Test file ID generation."""
        from app.core.utils import generate_file_id
        file_id = generate_file_id()
        assert isinstance(file_id, str)
        assert len(file_id) > 0
    
    def test_validate_scenes_json(self):
        """Test scenes JSON validation."""
        # Valid scenes data
        valid_scenes = [
            {
                "scene_id": 1,
                "narration": "Test narration",
                "visual_prompt": "Test visual prompt"
            }
        ]
        assert validate_scenes_json(valid_scenes) == True
        
        # Invalid scenes data
        invalid_scenes = [
            {
                "scene_id": "1",  # Should be int
                "narration": "Test narration",
                "visual_prompt": "Test visual prompt"
            }
        ]
        assert validate_scenes_json(invalid_scenes) == False


class TestContentSummarizer:
    """Test cases for content summarization."""
    
    @patch('app.core.summarizer.Gemini')
    def test_summarizer_initialization(self, mock_gemini):
        """Test summarizer initialization."""
        mock_gemini.return_value = Mock()
        
        summarizer = ContentSummarizer()
        assert summarizer is not None
        assert summarizer.target_duration == 60
        assert summarizer.min_scenes == 4
        assert summarizer.max_scenes == 6


class TestParseRoute:
    """Test cases for parse route endpoints."""
    
    def test_root_endpoint(self):
        """Test root endpoint."""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "version" in data
    
    def test_health_check(self):
        """Test health check endpoint."""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
    
    def test_info_endpoint(self):
        """Test info endpoint."""
        response = client.get("/info")
        assert response.status_code == 200
        data = response.json()
        assert "project" in data
        assert "branches" in data
        assert "parser" in data["branches"]
        assert "animator" in data["branches"]


class TestIntegration:
    """Integration test cases."""
    
    def test_scenes_json_format(self):
        """Test that scenes JSON follows the expected format."""
        example_scenes = [
            {
                "scene_id": 1,
                "narration": "The sun heats up the Earth.",
                "visual_prompt": "A simple doodle of the sun shining over the globe."
            },
            {
                "scene_id": 2,
                "narration": "Greenhouse gases trap heat.",
                "visual_prompt": "A sketch of Earth wrapped in a blanket."
            }
        ]
        
        assert validate_scenes_json(example_scenes) == True
        
        # Test that each scene has required fields
        for scene in example_scenes:
            assert "scene_id" in scene
            assert "narration" in scene
            assert "visual_prompt" in scene
            assert isinstance(scene["scene_id"], int)
            assert isinstance(scene["narration"], str)
            assert isinstance(scene["visual_prompt"], str)


if __name__ == "__main__":
    pytest.main([__file__])
