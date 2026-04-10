"""
Test 3: AI Service — Response Processing & Validation
Tests the AI service's response cleaning, JSON validation, and
input guards. Uses mocks to avoid real API calls.
"""

import sys
import json
from pathlib import Path
from unittest.mock import patch, MagicMock

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))


class TestAIResponseCleaning:
    """Test markdown cleanup and response validation"""
    
    def _get_ai_service(self):
        """Create AIService with mocked API key"""
        with patch("src.utils.ai_service.GROK_API_KEY", "test-key-123"):
            from src.utils.ai_service import AIService
            return AIService()
    
    def test_clean_bold_markdown(self):
        """Verify **bold** markers are stripped from AI output"""
        ai = self._get_ai_service()
        result = ai._clean_markdown("This is **important** text")
        assert result == "This is important text"
    
    def test_clean_italic_markdown(self):
        """Verify *italic* markers are stripped"""
        ai = self._get_ai_service()
        result = ai._clean_markdown("This is *emphasized* text")
        assert result == "This is emphasized text"
    
    def test_convert_bullet_points(self):
        """Verify - and * bullets are converted to • symbol"""
        ai = self._get_ai_service()
        
        text = "Key points:\n- First point\n- Second point\n* Third point"
        result = ai._clean_markdown(text)
        
        assert "• First point" in result
        assert "• Second point" in result
        assert "• Third point" in result
        assert "- " not in result
        assert "* " not in result
    
    def test_clean_markdown_headers(self):
        """Verify ### headers are stripped"""
        ai = self._get_ai_service()
        result = ai._clean_markdown("### Section Title\nSome content")
        assert "###" not in result
        assert "Section Title" in result
    
    def test_clean_code_backticks(self):
        """Verify inline `code` backticks are removed"""
        ai = self._get_ai_service()
        result = ai._clean_markdown("The `print()` function outputs text")
        assert result == "The print() function outputs text"
    
    def test_clean_none_input(self):
        """Verify None input is handled gracefully"""
        ai = self._get_ai_service()
        result = ai._clean_markdown(None)
        assert result is None
    
    def test_clean_empty_input(self):
        """Verify empty string returns empty"""
        ai = self._get_ai_service()
        result = ai._clean_markdown("")
        assert result == ""


class TestAIInputValidation:
    """Test input guards that prevent wasteful API calls"""
    
    def _get_ai_service(self):
        with patch("src.utils.ai_service.GROK_API_KEY", "test-key-123"):
            from src.utils.ai_service import AIService
            return AIService()
    
    def test_summary_rejects_short_text(self):
        """Verify summary generation rejects text under 50 characters"""
        ai = self._get_ai_service()
        result = ai.generate_summary("Too short")
        assert result == "Text is too short to summarize."
    
    def test_quiz_rejects_short_text(self):
        """Verify quiz generation returns None for text under 100 characters"""
        ai = self._get_ai_service()
        result = ai.generate_quiz_mcq("Short text")
        assert result is None
    
    def test_flashcard_rejects_short_text(self):
        """Verify flashcard generation returns None for text under 100 characters"""
        ai = self._get_ai_service()
        result = ai.generate_flashcards("Brief content")
        assert result is None


class TestAIJSONParsing:
    """Test JSON response handling for quiz and flashcard generation"""
    
    def _get_ai_service(self):
        with patch("src.utils.ai_service.GROK_API_KEY", "test-key-123"):
            from src.utils.ai_service import AIService
            return AIService()
    
    def test_parse_clean_json_quiz(self):
        """Verify clean JSON quiz response is parsed correctly"""
        ai = self._get_ai_service()
        
        mock_response = json.dumps([{
            "question": "What is photosynthesis?",
            "options": ["A process", "An animal", "A rock", "A planet"],
            "correct": 0,
            "explanation": "Photosynthesis is a process used by plants"
        }])
        
        with patch.object(ai, "_make_request", return_value=mock_response):
            result = ai.generate_quiz_mcq("x" * 200, num_questions=1)
        
        assert result is not None
        assert len(result) == 1
        assert result[0]["question"] == "What is photosynthesis?"
        assert result[0]["correct"] == 0
    
    def test_parse_markdown_wrapped_json(self):
        """Verify JSON wrapped in ```json code blocks is handled"""
        ai = self._get_ai_service()
        
        # LLMs often wrap JSON in markdown code fences
        mock_response = '```json\n[{"front": "Q1?", "back": "A1"}]\n```'
        
        with patch.object(ai, "_make_request", return_value=mock_response):
            result = ai.generate_flashcards("x" * 200, num_cards=1)
        
        assert result is not None
        assert len(result) == 1
        assert result[0]["front"] == "Q1?"
    
    def test_handle_invalid_json(self):
        """Verify invalid JSON response returns None without crashing"""
        ai = self._get_ai_service()
        
        with patch.object(ai, "_make_request", return_value="This is not JSON at all"):
            result = ai.generate_quiz_mcq("x" * 200, num_questions=1)
        
        assert result is None
    
    def test_handle_api_failure(self):
        """Verify API returning None is handled gracefully"""
        ai = self._get_ai_service()
        
        with patch.object(ai, "_make_request", return_value=None):
            result = ai.generate_flashcards("x" * 200)
        
        assert result is None
