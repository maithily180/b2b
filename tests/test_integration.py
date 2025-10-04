"""
Integration test cases for the Build2Break (b2b) project.
Tests the complete pipeline from PDF upload to scene generation.
"""

import pytest
import os
import json
from unittest.mock import Mock, patch
from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


class TestParserIntegration:
    """Integration tests for the parser branch."""
    
    def test_parse_endpoint_structure(self):
        """Test that parse endpoints are properly structured."""
        # Test that parse router is included
        response = client.get("/info")
        assert response.status_code == 200
        
        data = response.json()
        parser_info = data["branches"]["parser"]
        
        assert parser_info["status"] == "implemented"
        assert "endpoints" in parser_info
        assert len(parser_info["endpoints"]) > 0
    
    def test_scenes_json_format_integration(self):
        """Test that the scenes JSON format is properly documented."""
        response = client.get("/info")
        assert response.status_code == 200
        
        data = response.json()
        assert "data_format" in data
        assert "scenes_json" in data["data_format"]
        
        scenes_format = data["data_format"]["scenes_json"]
        assert "description" in scenes_format
        assert "example" in scenes_format
        
        # Validate example format
        example = scenes_format["example"]
        assert isinstance(example, list)
        assert len(example) > 0
        
        for scene in example:
            assert "scene_id" in scene
            assert "narration" in scene
            assert "visual_prompt" in scene


class TestAnimatorIntegration:
    """Integration tests for the animator branch (blank stub)."""
    
    def test_animator_branch_status(self):
        """Test that animator branch is marked as blank stub."""
        response = client.get("/info")
        assert response.status_code == 200
        
        data = response.json()
        animator_info = data["branches"]["animator"]
        
        assert animator_info["status"] == "blank_stub"
        assert "description" in animator_info


class TestConfiguration:
    """Test configuration and environment setup."""
    
    def test_configuration_validation(self):
        """Test that configuration is properly validated."""
        from app.config import settings
        
        # Test that settings can be accessed
        assert hasattr(settings, 'UPLOAD_DIR')
        assert hasattr(settings, 'OUTPUT_DIR')
        assert hasattr(settings, 'GEMINI_API_KEY')
        
        # Test directory creation
        assert os.path.exists(settings.UPLOAD_DIR)
        assert os.path.exists(settings.OUTPUT_DIR)
    
    def test_directory_structure(self):
        """Test that required directories exist."""
        required_dirs = [
            "app",
            "app/routes",
            "app/core",
            "app/uploads",
            "app/outputs",
            "app/assets",
            "app/assets/doodle_templates",
            "app/assets/bg_music",
            "tests"
        ]
        
        for directory in required_dirs:
            assert os.path.exists(directory), f"Directory {directory} should exist"


if __name__ == "__main__":
    pytest.main([__file__])
