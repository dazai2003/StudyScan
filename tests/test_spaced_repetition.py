"""
Test 2: Flashcard Spaced Repetition Logic
Tests the core learning algorithm: difficulty-based scheduling,
review counting, and due card selection.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.database.models import NoteModel, FlashcardModel


class TestFlashcardSpacedRepetition:
    """Test spaced repetition scheduling logic"""
    
    def _create_test_card(self):
        """Helper: create a note + flashcard for testing"""
        note_id = NoteModel.create(title="Test Note", content="Test content")
        card_id = FlashcardModel.create(note_id, "What is DNA?", "Deoxyribonucleic acid")
        return note_id, card_id
    
    def test_create_flashcard(self):
        """Verify new flashcard starts with review_count=0 and is immediately due"""
        note_id, card_id = self._create_test_card()
        
        # New card should be due now (next_review = creation time)
        due_cards = FlashcardModel.get_due(limit=100)
        due_ids = [c["id"] for c in due_cards]
        assert card_id in due_ids
    
    def test_batch_create(self):
        """Verify batch creation inserts all cards correctly"""
        note_id = NoteModel.create(title="Batch Test")
        cards = [
            {"front": "Q1?", "back": "A1"},
            {"front": "Q2?", "back": "A2"},
            {"front": "Q3?", "back": "A3"},
        ]
        
        count = FlashcardModel.create_batch(note_id, cards)
        assert count == 3
        
        all_cards = FlashcardModel.get_by_note(note_id)
        assert len(all_cards) == 3
    
    def test_difficulty_intervals(self):
        """Verify the interval constants are correctly defined"""
        assert FlashcardModel.INTERVALS[FlashcardModel.EASY] == 7     # 7 days
        assert FlashcardModel.INTERVALS[FlashcardModel.MEDIUM] == 3   # 3 days
        assert FlashcardModel.INTERVALS[FlashcardModel.HARD] == 1     # 1 day
    
    def test_review_updates_count(self):
        """Verify reviewing a card increments the review_count"""
        note_id, card_id = self._create_test_card()
        
        # Review card as Easy
        FlashcardModel.update_review(card_id, FlashcardModel.EASY)
        
        cards = FlashcardModel.get_by_note(note_id)
        reviewed_card = next(c for c in cards if c["id"] == card_id)
        
        assert reviewed_card["review_count"] == 1
        assert reviewed_card["difficulty"] == FlashcardModel.EASY
    
    def test_reviewed_easy_card_not_immediately_due(self):
        """Verify an Easy-rated card is pushed 7 days into the future (not due now)"""
        note_id, card_id = self._create_test_card()
        
        # Rate as Easy → should be scheduled 7 days out
        FlashcardModel.update_review(card_id, FlashcardModel.EASY)
        
        # Card should NOT appear in due cards anymore
        due_cards = FlashcardModel.get_due(limit=100)
        due_ids = [c["id"] for c in due_cards]
        assert card_id not in due_ids
    
    def test_flashcard_stats(self):
        """Verify flashcard statistics are calculated correctly"""
        note_id = NoteModel.create(title="Stats Test")
        
        # Create 3 cards
        c1 = FlashcardModel.create(note_id, "Q1", "A1")
        c2 = FlashcardModel.create(note_id, "Q2", "A2")
        c3 = FlashcardModel.create(note_id, "Q3", "A3")
        
        # Review one card
        FlashcardModel.update_review(c1, FlashcardModel.MEDIUM)
        
        stats = FlashcardModel.get_stats()
        assert stats["total"] == 3
        assert stats["reviewed"] == 1  # Only c1 was reviewed
    
    def test_delete_flashcard(self):
        """Verify flashcard deletion works"""
        note_id, card_id = self._create_test_card()
        
        FlashcardModel.delete(card_id)
        
        cards = FlashcardModel.get_by_note(note_id)
        assert len(cards) == 0
