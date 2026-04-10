"""
Test 4: Analytics & Performance Tracking
Tests the analytics engine: accuracy calculation, progress statistics,
and quiz result aggregation.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.database.models import (
    NoteModel, SubjectModel, ProgressModel, PerformanceModel
)


class TestPerformanceAccuracy:
    """Test overall accuracy calculation from quiz and practice results"""
    
    def _insert_quiz_result(self, db, note_id, score, total):
        """Helper: insert a quiz result directly into the database"""
        db.execute(
            "INSERT INTO quiz_results (note_id, score, total_questions) VALUES (?, ?, ?)",
            (note_id, score, total)
        )
        db.commit()
    
    def _insert_practice_session(self, db, note_id, correct, total):
        """Helper: insert a practice session directly"""
        db.execute(
            "INSERT INTO practice_sessions (note_id, correct_answers, total_questions) VALUES (?, ?, ?)",
            (note_id, correct, total)
        )
        db.commit()
    
    def test_accuracy_with_no_data(self, isolated_database):
        """Verify accuracy returns 0.0 when no quizzes or practice exist"""
        accuracy = PerformanceModel.get_overall_accuracy()
        assert accuracy == 0.0
    
    def test_accuracy_from_quizzes_only(self, isolated_database):
        """Verify accuracy calculation from quiz results: (correct/total) × 100"""
        note_id = NoteModel.create(title="Quiz Test Note")
        
        # Quiz 1: 4/5 correct, Quiz 2: 3/5 correct → 7/10 = 70%
        self._insert_quiz_result(isolated_database, note_id, score=4, total=5)
        self._insert_quiz_result(isolated_database, note_id, score=3, total=5)
        
        accuracy = PerformanceModel.get_overall_accuracy()
        assert accuracy == 70.0
    
    def test_accuracy_combined_quiz_and_practice(self, isolated_database):
        """Verify combined accuracy from both quizzes and practice sessions"""
        note_id = NoteModel.create(title="Combined Test")
        
        # Quiz: 8/10 correct
        self._insert_quiz_result(isolated_database, note_id, score=8, total=10)
        
        # Practice: 7/10 correct
        self._insert_practice_session(isolated_database, note_id, correct=7, total=10)
        
        # Total: 15/20 = 75%
        accuracy = PerformanceModel.get_overall_accuracy()
        assert accuracy == 75.0
    
    def test_perfect_score(self, isolated_database):
        """Verify 100% accuracy when all answers are correct"""
        note_id = NoteModel.create(title="Perfect Score")
        
        self._insert_quiz_result(isolated_database, note_id, score=10, total=10)
        
        accuracy = PerformanceModel.get_overall_accuracy()
        assert accuracy == 100.0


class TestProgressTracking:
    """Test progress record creation and statistics"""
    
    def test_create_progress_record(self):
        """Verify creating a study progress record"""
        record_id = ProgressModel.create(
            activity_type="quiz",
            duration_minutes=15,
            score=85.0,
            details="Chapter 3 quiz"
        )
        
        assert record_id > 0
    
    def test_progress_stats_total_time(self):
        """Verify total study time aggregation across all activities"""
        ProgressModel.create(activity_type="reading", duration_minutes=30)
        ProgressModel.create(activity_type="quiz", duration_minutes=15)
        ProgressModel.create(activity_type="flashcards", duration_minutes=10)
        
        stats = ProgressModel.get_stats()
        
        assert stats["total_study_minutes"] == 55  # 30 + 15 + 10
        assert stats["total_study_hours"] == 0.9    # 55/60 rounded to 1 decimal
    
    def test_progress_stats_activity_counts(self):
        """Verify activity type breakdown counts"""
        ProgressModel.create(activity_type="reading", duration_minutes=10)
        ProgressModel.create(activity_type="reading", duration_minutes=20)
        ProgressModel.create(activity_type="quiz", duration_minutes=15, score=80)
        
        stats = ProgressModel.get_stats()
        
        assert stats["activities"]["reading"] == 2
        assert stats["activities"]["quiz"] == 1
    
    def test_progress_stats_average_quiz_score(self):
        """Verify average quiz score calculation"""
        ProgressModel.create(activity_type="quiz", score=80.0)
        ProgressModel.create(activity_type="quiz", score=90.0)
        ProgressModel.create(activity_type="quiz", score=70.0)
        
        stats = ProgressModel.get_stats()
        
        # Average of 80, 90, 70 = 80.0
        assert stats["average_quiz_score"] == 80.0
    
    def test_progress_stats_empty(self):
        """Verify stats return zeros when no data exists"""
        stats = ProgressModel.get_stats()
        
        assert stats["total_study_minutes"] == 0
        assert stats["total_study_hours"] == 0.0
        assert stats["average_quiz_score"] == 0
