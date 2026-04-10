"""
Test 1: Database Models — CRUD Operations
Covers creating, reading, updating, and deleting subjects, notes, and tags.
Makes sure the basic data operations work correctly.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.database.models import SubjectModel, NoteModel, TagModel


class TestSubjectModel:
    """Test Subject CRUD operations"""
    
    def test_create_subject(self):
        """Verify creating a subject returns a valid ID and stores correct data"""
        subject_id = SubjectModel.create(
            name="Mathematics",
            color="#EF4444",
            icon="📐",
            description="Algebra and calculus"
        )
        
        assert subject_id is not None
        assert isinstance(subject_id, int)
        assert subject_id > 0
    
    def test_get_subject_by_id(self):
        """Verify we can retrieve a subject with all its fields intact"""
        subject_id = SubjectModel.create(name="Physics", color="#3B82F6", icon="⚛️")
        
        subject = SubjectModel.get_by_id(subject_id)
        
        assert subject is not None
        assert subject["name"] == "Physics"
        assert subject["color"] == "#3B82F6"
        assert subject["icon"] == "⚛️"
    
    def test_get_all_subjects(self):
        """Verify listing returns all created subjects"""
        SubjectModel.create(name="Biology")
        SubjectModel.create(name="Chemistry")
        SubjectModel.create(name="History")
        
        subjects = SubjectModel.get_all()
        
        assert len(subjects) == 3
        names = [s["name"] for s in subjects]
        assert "Biology" in names
        assert "Chemistry" in names
        assert "History" in names
    
    def test_delete_subject(self):
        """Verify deleting a subject removes it from the database"""
        subject_id = SubjectModel.create(name="Temporary Subject")
        
        SubjectModel.delete(subject_id)
        
        subject = SubjectModel.get_by_id(subject_id)
        assert subject is None


class TestNoteModel:
    """Test Note CRUD with tag relationships"""
    
    def test_create_note_basic(self):
        """Verify creating a basic note stores title and content"""
        note_id = NoteModel.create(
            title="Photosynthesis Notes",
            content="Plants convert sunlight into energy..."
        )
        
        assert note_id > 0
        
        note = NoteModel.get_by_id(note_id)
        assert note["title"] == "Photosynthesis Notes"
        assert "Plants convert" in note["content"]
    
    def test_create_note_with_subject(self):
        """Verify foreign key relationship between note and subject"""
        subject_id = SubjectModel.create(name="Biology")
        note_id = NoteModel.create(
            title="Cell Division",
            content="Mitosis has four phases...",
            subject_id=subject_id
        )
        
        note = NoteModel.get_by_id(note_id)
        assert note["subject_id"] == subject_id
    
    def test_create_note_with_tags(self):
        """Verify many-to-many tag relationship works correctly"""
        note_id = NoteModel.create(
            title="Newton's Laws",
            content="First law: inertia...",
            tags=["physics", "mechanics", "exam-prep"]
        )
        
        # Verify tags were created
        all_tags = TagModel.get_all()
        tag_names = [t["name"] for t in all_tags]
        assert "physics" in tag_names
        assert "mechanics" in tag_names
        assert "exam-prep" in tag_names
    
    def test_delete_note(self):
        """Verify deleting a note removes it cleanly"""
        note_id = NoteModel.create(title="Temporary Note")
        NoteModel.delete(note_id)
        
        note = NoteModel.get_by_id(note_id)
        assert note is None
    
    def test_subject_deletion_nullifies_notes(self):
        """Verify deleting a subject sets associated notes' subject_id to NULL (ON DELETE SET NULL)"""
        subject_id = SubjectModel.create(name="Disposable Subject")
        note_id = NoteModel.create(
            title="Important Note",
            content="This should survive",
            subject_id=subject_id
        )
        
        # Delete the subject
        SubjectModel.delete(subject_id)
        
        # Note should still exist but with subject_id = None
        note = NoteModel.get_by_id(note_id)
        assert note is not None
        assert note["title"] == "Important Note"
        assert note["subject_id"] is None
