"""
Study tracker — runs a background timer while the student studies.
Pauses automatically after 2 minutes of no activity.
"""

import threading
import time
from typing import Optional, Callable
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from src.database.models import StudyTimeModel


class StudyTracker:
    """Tracks study time in the background. Auto-pauses if idle."""
    
    # Only one tracker running at a time
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        
        self._initialized = True
        self.session_id = None
        self.subject_id = None
        self.activity_type = 'reading'
        self.is_running = False
        self.is_paused = False
        self.elapsed_seconds = 0
        self.idle_seconds = 0
        self.idle_threshold = 120  # 2 min idle = auto-pause
        self.timer_thread = None
        self.last_activity = time.time()
        self.on_update: Optional[Callable[[int], None]] = None
    
    def start(self, subject_id: int = None, activity_type: str = 'reading'):
        """Start tracking. Stops any existing session first."""
        if self.is_running:
            self.stop()
        
        self.subject_id = subject_id
        self.activity_type = activity_type
        self.session_id = StudyTimeModel.start_session(subject_id, activity_type)
        self.elapsed_seconds = 0
        self.idle_seconds = 0
        self.is_running = True
        self.is_paused = False
        self.last_activity = time.time()
        
        # Timer runs in background so it doesn't block the UI
        self.timer_thread = threading.Thread(target=self._run_timer, daemon=True)
        self.timer_thread.start()
    
    def stop(self):
        """Stop tracking and save the session to DB."""
        if not self.is_running:
            return
        
        self.is_running = False
        
        # Write final duration to database
        if self.session_id and self.elapsed_seconds > 0:
            StudyTimeModel.end_session(self.session_id, self.elapsed_seconds)
        
        self.session_id = None
    
    def pause(self):
        """Pause the timer."""
        self.is_paused = True
    
    def resume(self):
        """Resume after pause."""
        self.is_paused = False
        self.last_activity = time.time()
        self.idle_seconds = 0
    
    def record_activity(self):
        """User did something — reset the idle counter."""
        self.last_activity = time.time()
        self.idle_seconds = 0
        
        if self.is_paused:
            self.resume()
    
    def _run_timer(self):
        """Tick every second in a background thread."""
        while self.is_running:
            time.sleep(1)
            
            if not self.is_paused:
                self.elapsed_seconds += 1
                
                # Auto-pause if user went AFK
                idle_time = time.time() - self.last_activity
                if idle_time >= self.idle_threshold:
                    self.is_paused = True
                
                # Save progress every minute in case the app crashes
                if self.elapsed_seconds % 60 == 0 and self.session_id:
                    StudyTimeModel.end_session(self.session_id, self.elapsed_seconds)
                
                # Let the UI know about the new time
                if self.on_update:
                    self.on_update(self.elapsed_seconds)
    
    def get_elapsed_time(self) -> int:
        """Current session time in seconds."""
        return self.elapsed_seconds
    
    def format_time(self, seconds: int = None) -> str:
        """Format seconds as H:MM:SS or M:SS."""
        if seconds is None:
            seconds = self.elapsed_seconds
        
        hours = seconds // 3600
        mins = (seconds % 3600) // 60
        secs = seconds % 60
        
        if hours > 0:
            return f"{hours}:{mins:02d}:{secs:02d}"
        return f"{mins}:{secs:02d}"


# Shared tracker instance
_tracker = None

def get_tracker() -> StudyTracker:
    """Get the shared tracker instance."""
    global _tracker
    if _tracker is None:
        _tracker = StudyTracker()
    return _tracker
