"""
Test 5: Study Tracker — Timer & Idle Detection
Tests the background study timer's core logic: timing, pause/resume,
idle detection threshold, and session management.
"""

import sys
import time
from pathlib import Path
from unittest.mock import patch, MagicMock

sys.path.insert(0, str(Path(__file__).parent.parent))


class TestStudyTrackerLogic:
    """Test study tracker core mechanics (without actual threading)"""
    
    def _create_tracker(self):
        """Create a fresh StudyTracker instance with mocked DB"""
        from src.utils import study_tracker as st_module
        
        # Reset singleton so each test gets a fresh instance
        st_module.StudyTracker._instance = None
        st_module._tracker = None
        
        # Replace the real StudyTimeModel with a mock
        mock_model = MagicMock()
        mock_model.start_session.return_value = 1  # Fake session ID
        mock_model.end_session.return_value = None
        
        # Patch at the module level where it's actually used
        original = st_module.StudyTimeModel
        st_module.StudyTimeModel = mock_model
        
        tracker = st_module.StudyTracker()
        return tracker, mock_model, st_module, original
    
    def _cleanup(self, st_module, original):
        """Restore the original StudyTimeModel"""
        st_module.StudyTimeModel = original
    
    def test_initial_state(self):
        """Verify tracker starts in idle state"""
        tracker, mock, st_module, original = self._create_tracker()
        
        assert tracker.is_running is False
        assert tracker.is_paused is False
        assert tracker.elapsed_seconds == 0
        assert tracker.session_id is None
        
        self._cleanup(st_module, original)
    
    def test_start_session(self):
        """Verify starting a session sets correct state"""
        tracker, mock_model, st_module, original = self._create_tracker()
        
        tracker.start(subject_id=1, activity_type="reading")
        
        assert tracker.is_running is True
        assert tracker.is_paused is False
        assert tracker.subject_id == 1
        assert tracker.activity_type == "reading"
        assert tracker.session_id == 1
        mock_model.start_session.assert_called_once_with(1, "reading")
        
        # Cleanup: stop the timer thread
        tracker.is_running = False
        self._cleanup(st_module, original)
    
    def test_stop_saves_session(self):
        """Verify stopping a session saves elapsed time to database"""
        tracker, mock_model, st_module, original = self._create_tracker()
        
        # Manually set state (avoid starting a real thread)
        tracker.session_id = 1
        tracker.is_running = True
        tracker.elapsed_seconds = 120  # 2 minutes
        
        tracker.stop()
        
        assert tracker.is_running is False
        assert tracker.session_id is None
        mock_model.end_session.assert_called_once_with(1, 120)
        
        self._cleanup(st_module, original)
    
    def test_stop_ignores_zero_time(self):
        """Verify stopping with 0 seconds doesn't save to database"""
        tracker, mock_model, st_module, original = self._create_tracker()
        
        tracker.session_id = 1
        tracker.is_running = True
        tracker.elapsed_seconds = 0
        
        tracker.stop()
        
        mock_model.end_session.assert_not_called()
        
        self._cleanup(st_module, original)
    
    def test_pause_and_resume(self):
        """Verify pause/resume cycle works correctly"""
        tracker, _, st_module, original = self._create_tracker()
        
        tracker.is_running = True
        
        tracker.pause()
        assert tracker.is_paused is True
        
        tracker.resume()
        assert tracker.is_paused is False
        
        self._cleanup(st_module, original)
    
    def test_idle_detection_threshold(self):
        """Verify idle threshold is set to 120 seconds (2 minutes)"""
        tracker, _, st_module, original = self._create_tracker()
        assert tracker.idle_threshold == 120
        self._cleanup(st_module, original)
    
    def test_record_activity_resets_idle(self):
        """Verify user activity resets the idle timer and resumes if paused"""
        tracker, _, st_module, original = self._create_tracker()
        
        tracker.is_running = True
        tracker.is_paused = True
        tracker.idle_seconds = 100
        
        tracker.record_activity()
        
        assert tracker.is_paused is False
        assert tracker.idle_seconds == 0
        
        self._cleanup(st_module, original)
    
    def test_format_time_minutes(self):
        """Verify time formatting for less than an hour"""
        tracker, _, st_module, original = self._create_tracker()
        
        assert tracker.format_time(0) == "0:00"
        assert tracker.format_time(30) == "0:30"
        assert tracker.format_time(90) == "1:30"
        assert tracker.format_time(600) == "10:00"
        
        self._cleanup(st_module, original)
    
    def test_format_time_hours(self):
        """Verify time formatting when time exceeds one hour"""
        tracker, _, st_module, original = self._create_tracker()
        
        assert tracker.format_time(3600) == "1:00:00"
        assert tracker.format_time(3661) == "1:01:01"
        assert tracker.format_time(7200) == "2:00:00"
        
        self._cleanup(st_module, original)
