"""
Models — all database read/write logic lives here.
Each class wraps one table (or a group of related tables).
"""

from typing import List, Optional, Dict, Any
from datetime import datetime
from .db_manager import get_db


class SubjectModel:
    """CRUD for the subjects table."""
    
    @staticmethod
    def create(name: str, color: str = "#3B82F6", icon: str = "📚", description: str = "") -> int:
        """Insert a subject, return its new ID."""
        db = get_db()
        cursor = db.execute(
            """
            INSERT INTO subjects (name, color, icon, description)
            VALUES (?, ?, ?, ?)
            """,
            (name, color, icon, description)
        )
        db.commit()
        return cursor.lastrowid
    
    @staticmethod
    def get_all() -> List[Dict[str, Any]]:
        """List all subjects with their note counts."""
        db = get_db()
        cursor = db.execute(
            """
            SELECT s.*, 
                   (SELECT COUNT(*) FROM notes WHERE subject_id = s.id) as note_count
            FROM subjects s
            ORDER BY s.name
            """
        )
        return [dict(row) for row in cursor.fetchall()]
    
    @staticmethod
    def get_by_id(subject_id: int) -> Optional[Dict[str, Any]]:
        """Fetch one subject by ID."""
        db = get_db()
        cursor = db.execute(
            """
            SELECT s.*, 
                   (SELECT COUNT(*) FROM notes WHERE subject_id = s.id) as note_count
            FROM subjects s
            WHERE s.id = ?
            """,
            (subject_id,)
        )
        row = cursor.fetchone()
        return dict(row) if row else None
    
    @staticmethod
    def update(subject_id: int, **kwargs) -> bool:
        """Update whichever fields are passed in."""
        if not kwargs:
            return False
        
        allowed_fields = {'name', 'color', 'icon', 'description'}
        fields = {k: v for k, v in kwargs.items() if k in allowed_fields}
        
        if not fields:
            return False
        
        fields['updated_at'] = datetime.now().isoformat()
        
        set_clause = ", ".join(f"{k} = ?" for k in fields.keys())
        values = list(fields.values()) + [subject_id]
        
        db = get_db()
        db.execute(f"UPDATE subjects SET {set_clause} WHERE id = ?", tuple(values))
        db.commit()
        return True
    
    @staticmethod
    def delete(subject_id: int) -> bool:
        """Remove a subject. Notes keep their content (FK is SET NULL)."""
        db = get_db()
        db.execute("DELETE FROM subjects WHERE id = ?", (subject_id,))
        db.commit()
        return True
    
    @staticmethod
    def get_count() -> int:
        """How many subjects exist."""
        db = get_db()
        cursor = db.execute("SELECT COUNT(*) FROM subjects")
        return cursor.fetchone()[0]


class TagModel:
    """CRUD for tags + the get-or-create pattern."""
    
    @staticmethod
    def create(name: str, color: str = "#6B7280") -> int:
        """Insert a new tag."""
        db = get_db()
        cursor = db.execute(
            "INSERT INTO tags (name, color) VALUES (?, ?)",
            (name, color)
        )
        db.commit()
        return cursor.lastrowid
    
    @staticmethod
    def get_all() -> List[Dict[str, Any]]:
        """List all tags."""
        db = get_db()
        cursor = db.execute("SELECT * FROM tags ORDER BY name")
        return [dict(row) for row in cursor.fetchall()]
    
    @staticmethod
    def get_by_id(tag_id: int) -> Optional[Dict[str, Any]]:
        """Fetch one tag by ID."""
        db = get_db()
        cursor = db.execute("SELECT * FROM tags WHERE id = ?", (tag_id,))
        row = cursor.fetchone()
        return dict(row) if row else None
    
    @staticmethod
    def get_or_create(name: str, color: str = "#6B7280") -> int:
        """Find an existing tag by name, or create it if missing."""
        db = get_db()
        cursor = db.execute("SELECT id FROM tags WHERE name = ?", (name,))
        row = cursor.fetchone()
        
        if row:
            return row[0]
        return TagModel.create(name, color)
    
    @staticmethod
    def delete(tag_id: int) -> bool:
        """Remove a tag."""
        db = get_db()
        db.execute("DELETE FROM tags WHERE id = ?", (tag_id,))
        db.commit()
        return True


class NoteModel:
    """CRUD for notes, including tag relationships."""
    
    @staticmethod
    def create(title: str, content: str = "", subject_id: Optional[int] = None,
               file_path: Optional[str] = None, tags: List[str] = None,
               note_type: str = "text", thumbnail_path: Optional[str] = None,
               original_file_path: Optional[str] = None) -> int:
        """Insert a note, wire up tags, return the new ID."""
        db = get_db()
        cursor = db.execute(
            """
            INSERT INTO notes (title, content, subject_id, file_path, note_type, thumbnail_path, original_file_path)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (title, content, subject_id, file_path, note_type, thumbnail_path, original_file_path)
        )
        note_id = cursor.lastrowid
        
        # Link tags through the junction table
        if tags:
            for tag_name in tags:
                tag_id = TagModel.get_or_create(tag_name)
                db.execute(
                    "INSERT OR IGNORE INTO note_tags (note_id, tag_id) VALUES (?, ?)",
                    (note_id, tag_id)
                )
        
        db.commit()
        return note_id
    
    @staticmethod
    def get_all(subject_id: Optional[int] = None, search: str = "",
                limit: int = 100, offset: int = 0) -> List[Dict[str, Any]]:
        """List notes with optional subject filter and search."""
        db = get_db()
        
        query = """
            SELECT n.*, s.name as subject_name, s.color as subject_color
            FROM notes n
            LEFT JOIN subjects s ON n.subject_id = s.id
            WHERE 1=1
        """
        params = []
        
        if subject_id:
            query += " AND n.subject_id = ?"
            params.append(subject_id)
        
        if search:
            query += " AND (n.title LIKE ? OR n.content LIKE ?)"
            search_pattern = f"%{search}%"
            params.extend([search_pattern, search_pattern])
        
        query += " ORDER BY n.updated_at DESC LIMIT ? OFFSET ?"
        params.extend([limit, offset])
        
        cursor = db.execute(query, tuple(params))
        notes = [dict(row) for row in cursor.fetchall()]
        
        # Attach tags to each note
        for note in notes:
            note['tags'] = NoteModel._get_note_tags(note['id'])
        
        return notes
    
    @staticmethod
    def _get_note_tags(note_id: int) -> List[Dict[str, Any]]:
        """Get tags linked to a specific note."""
        db = get_db()
        cursor = db.execute(
            """
            SELECT t.* FROM tags t
            JOIN note_tags nt ON t.id = nt.tag_id
            WHERE nt.note_id = ?
            """,
            (note_id,)
        )
        return [dict(row) for row in cursor.fetchall()]
    
    @staticmethod
    def get_by_id(note_id: int) -> Optional[Dict[str, Any]]:
        """Fetch a single note with its subject info and tags."""
        db = get_db()
        cursor = db.execute(
            """
            SELECT n.*, s.name as subject_name, s.color as subject_color
            FROM notes n
            LEFT JOIN subjects s ON n.subject_id = s.id
            WHERE n.id = ?
            """,
            (note_id,)
        )
        row = cursor.fetchone()
        
        if row:
            note = dict(row)
            note['tags'] = NoteModel._get_note_tags(note_id)
            return note
        return None
    
    @staticmethod
    def get_recent(limit: int = 5) -> List[Dict[str, Any]]:
        """Get the N most recently updated notes."""
        return NoteModel.get_all(limit=limit)
    
    @staticmethod
    def update(note_id: int, tags: List[str] = None, **kwargs) -> bool:
        """Update a note's fields and optionally replace its tags."""
        db = get_db()
        
        allowed_fields = {'title', 'content', 'subject_id', 'file_path', 'is_favorite', 
                          'note_type', 'thumbnail_path', 'original_file_path'}
        fields = {k: v for k, v in kwargs.items() if k in allowed_fields}
        
        if fields:
            fields['updated_at'] = datetime.now().isoformat()
            set_clause = ", ".join(f"{k} = ?" for k in fields.keys())
            values = list(fields.values()) + [note_id]
            try:
                db.execute(f"UPDATE notes SET {set_clause} WHERE id = ?", tuple(values))
            except Exception as e:
                print(f"Database error in NoteModel.update: {e}")
                # Swallow DB errors so UI callbacks don't crash
                return False
        
        # Replace tags: clear old ones, insert new ones
        if tags is not None:
            db.execute("DELETE FROM note_tags WHERE note_id = ?", (note_id,))
            
            for tag_name in tags:
                tag_id = TagModel.get_or_create(tag_name)
                db.execute(
                    "INSERT OR IGNORE INTO note_tags (note_id, tag_id) VALUES (?, ?)",
                    (note_id, tag_id)
                )
        
        db.commit()
        return True
    
    @staticmethod
    def delete(note_id: int) -> bool:
        """Delete a note. Flashcards/quizzes/summaries cascade."""
        db = get_db()
        db.execute("DELETE FROM notes WHERE id = ?", (note_id,))
        db.commit()
        return True
    
    @staticmethod
    def get_count(subject_id: Optional[int] = None) -> int:
        """Count notes, optionally filtered by subject."""
        db = get_db()
        
        if subject_id:
            cursor = db.execute(
                "SELECT COUNT(*) FROM notes WHERE subject_id = ?",
                (subject_id,)
            )
        else:
            cursor = db.execute("SELECT COUNT(*) FROM notes")
        
        return cursor.fetchone()[0]
    
    @staticmethod
    def toggle_favorite(note_id: int) -> bool:
        """Flip the is_favorite flag."""
        db = get_db()
        db.execute(
            "UPDATE notes SET is_favorite = NOT is_favorite WHERE id = ?",
            (note_id,)
        )
        db.commit()
        return True
    
    @staticmethod
    def update_content(note_id: int, content: str) -> bool:
        """Replace note content (None-safe)."""
        # Content is a string
        if content is None:
            content = ""
        return NoteModel.update(note_id, content=str(content))
    
    @staticmethod
    def update_last_accessed(note_id: int) -> bool:
        """Bump the updated_at timestamp."""
        db = get_db()
        db.execute(
            "UPDATE notes SET updated_at = ? WHERE id = ?",
            (datetime.now().isoformat(), note_id)
        )
        db.commit()
        return True
    
    @staticmethod
    def add_tag(note_id: int, tag_id: int) -> bool:
        """Link a tag to a note."""
        db = get_db()
        try:
            db.execute(
                "INSERT OR IGNORE INTO note_tags (note_id, tag_id) VALUES (?, ?)",
                (note_id, tag_id)
            )
            db.commit()
            return True
        except:
            return False


class ProgressModel:
    """Study activity log — tracks what the student did and for how long."""
    
    @staticmethod
    def create(activity_type: str, note_id: Optional[int] = None,
               subject_id: Optional[int] = None, duration_minutes: int = 0,
               score: Optional[float] = None, details: str = "") -> int:
        """Log a study activity."""
        db = get_db()
        cursor = db.execute(
            """
            INSERT INTO progress_records 
            (note_id, subject_id, activity_type, duration_minutes, score, details)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (note_id, subject_id, activity_type, duration_minutes, score, details)
        )
        db.commit()
        return cursor.lastrowid
    
    @staticmethod
    def get_all(subject_id: Optional[int] = None, activity_type: Optional[str] = None,
                limit: int = 100) -> List[Dict[str, Any]]:
        """List progress records with optional filters."""
        db = get_db()
        
        query = """
            SELECT pr.*, n.title as note_title, s.name as subject_name
            FROM progress_records pr
            LEFT JOIN notes n ON pr.note_id = n.id
            LEFT JOIN subjects s ON pr.subject_id = s.id
            WHERE 1=1
        """
        params = []
        
        if subject_id:
            query += " AND pr.subject_id = ?"
            params.append(subject_id)
        
        if activity_type:
            query += " AND pr.activity_type = ?"
            params.append(activity_type)
        
        query += " ORDER BY pr.created_at DESC LIMIT ?"
        params.append(limit)
        
        cursor = db.execute(query, tuple(params))
        return [dict(row) for row in cursor.fetchall()]
    
    @staticmethod
    def get_stats() -> Dict[str, Any]:
        """Aggregate stats: total time, activity breakdown, avg quiz score."""
        db = get_db()
        
        # Sum up all study time
        cursor = db.execute(
            "SELECT COALESCE(SUM(duration_minutes), 0) FROM progress_records"
        )
        total_minutes = cursor.fetchone()[0]
        
        # Count each activity type
        cursor = db.execute(
            """
            SELECT activity_type, COUNT(*) as count
            FROM progress_records
            GROUP BY activity_type
            """
        )
        activities = {row[0]: row[1] for row in cursor.fetchall()}
        
        # Average score for quizzes only
        cursor = db.execute(
            """
            SELECT AVG(score) FROM progress_records
            WHERE activity_type = 'quiz' AND score IS NOT NULL
            """
        )
        avg_score = cursor.fetchone()[0]
        
        return {
            'total_study_minutes': total_minutes,
            'total_study_hours': round(total_minutes / 60, 1),
            'activities': activities,
            'average_quiz_score': round(avg_score, 1) if avg_score else 0
        }
    
    @staticmethod
    def get_recent_activity(limit: int = 10) -> List[Dict[str, Any]]:
        """Recent activity for the dashboard."""
        return ProgressModel.get_all(limit=limit)


class ReadingPositionModel:
    """Saves where the user left off reading each note."""
    
    @staticmethod
    def save_position(note_id: int, scroll_position: float = 0, 
                      zoom_level: float = 1.0) -> bool:
        """Save scroll position (upserts — creates or updates)."""
        db = get_db()
        
        db.execute(
            """
            INSERT INTO reading_positions (note_id, scroll_position, zoom_level, last_read_at)
            VALUES (?, ?, ?, CURRENT_TIMESTAMP)
            ON CONFLICT(note_id) DO UPDATE SET
                scroll_position = excluded.scroll_position,
                zoom_level = excluded.zoom_level,
                last_read_at = CURRENT_TIMESTAMP
            """,
            (note_id, scroll_position, zoom_level)
        )
        db.commit()
        return True
    
    @staticmethod
    def get_position(note_id: int) -> Optional[Dict[str, Any]]:
        """Get saved scroll position for a note."""
        db = get_db()
        cursor = db.execute(
            "SELECT * FROM reading_positions WHERE note_id = ?",
            (note_id,)
        )
        row = cursor.fetchone()
        return dict(row) if row else None
    
    @staticmethod
    def delete_position(note_id: int) -> bool:
        """Clear saved position for a note."""
        db = get_db()
        db.execute("DELETE FROM reading_positions WHERE note_id = ?", (note_id,))
        db.commit()
        return True
    
    @staticmethod
    def get_recently_read(limit: int = 10) -> List[Dict[str, Any]]:
        """Notes the user read most recently."""
        db = get_db()
        cursor = db.execute(
            """
            SELECT rp.*, n.title, n.subject_id, s.name as subject_name
            FROM reading_positions rp
            JOIN notes n ON rp.note_id = n.id
            LEFT JOIN subjects s ON n.subject_id = s.id
            ORDER BY rp.last_read_at DESC
            LIMIT ?
            """,
            (limit,)
        )
        return [dict(row) for row in cursor.fetchall()]


class AnnotationModel:
    """Highlights, margin notes, and markers on notes."""
    
    # Types of annotations
    TYPE_HIGHLIGHT = "highlight"
    TYPE_NOTE = "note"
    TYPE_MARKER = "marker"
    
    # Highlight color options
    COLORS = {
        "yellow": "#FEF08A",
        "green": "#BBF7D0",
        "blue": "#BFDBFE",
        "pink": "#FBCFE8"
    }
    
    @staticmethod
    def create(note_id: int, anno_type: str, start_pos: int = None, 
               end_pos: int = None, color: str = None, content: str = None) -> int:
        """Add an annotation and return its ID."""
        db = get_db()
        cursor = db.execute(
            """
            INSERT INTO annotations (note_id, type, start_pos, end_pos, color, content)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (note_id, anno_type, start_pos, end_pos, color, content)
        )
        db.commit()
        return cursor.lastrowid
    
    @staticmethod
    def get_by_note(note_id: int) -> List[Dict[str, Any]]:
        """All annotations on a note, ordered by position."""
        db = get_db()
        cursor = db.execute(
            """
            SELECT * FROM annotations 
            WHERE note_id = ?
            ORDER BY start_pos, created_at
            """,
            (note_id,)
        )
        return [dict(row) for row in cursor.fetchall()]
    
    @staticmethod
    def get_by_type(note_id: int, anno_type: str) -> List[Dict[str, Any]]:
        """Filter annotations by type (highlight, note, marker)."""
        db = get_db()
        cursor = db.execute(
            """
            SELECT * FROM annotations 
            WHERE note_id = ? AND type = ?
            ORDER BY start_pos, created_at
            """,
            (note_id, anno_type)
        )
        return [dict(row) for row in cursor.fetchall()]
    
    @staticmethod
    def get_by_id(annotation_id: int) -> Optional[Dict[str, Any]]:
        """Fetch one annotation."""
        db = get_db()
        cursor = db.execute(
            "SELECT * FROM annotations WHERE id = ?",
            (annotation_id,)
        )
        row = cursor.fetchone()
        return dict(row) if row else None
    
    @staticmethod
    def update(annotation_id: int, **kwargs) -> bool:
        """Update an annotation's color, content, or position."""
        allowed_fields = {'color', 'content', 'start_pos', 'end_pos'}
        updates = {k: v for k, v in kwargs.items() if k in allowed_fields}
        
        if not updates:
            return False
        
        set_clause = ", ".join([f"{k} = ?" for k in updates.keys()])
        values = list(updates.values()) + [annotation_id]
        
        db = get_db()
        db.execute(
            f"UPDATE annotations SET {set_clause} WHERE id = ?",
            tuple(values)
        )
        db.commit()
        return True
    
    @staticmethod
    def delete(annotation_id: int) -> bool:
        """Remove one annotation."""
        db = get_db()
        db.execute("DELETE FROM annotations WHERE id = ?", (annotation_id,))
        db.commit()
        return True
    
    @staticmethod
    def delete_by_note(note_id: int) -> int:
        """Remove all annotations on a note. Returns how many were deleted."""
        db = get_db()
        cursor = db.execute(
            "DELETE FROM annotations WHERE note_id = ?",
            (note_id,)
        )
        db.commit()
        return cursor.rowcount
    
    @staticmethod
    def count_by_note(note_id: int) -> Dict[str, int]:
        """Count annotations grouped by type."""
        db = get_db()
        cursor = db.execute(
            """
            SELECT type, COUNT(*) as count
            FROM annotations 
            WHERE note_id = ?
            GROUP BY type
            """,
            (note_id,)
        )
        result = {"highlight": 0, "note": 0, "marker": 0}
        for row in cursor.fetchall():
            result[row['type']] = row['count']
        return result


class SummaryModel:
    """Stores AI-generated summaries of notes."""
    
    # Summary styles
    TYPE_FULL = "full"
    TYPE_SELECTION = "selection"
    TYPE_KEY_POINTS = "key_points"
    
    @staticmethod
    def create(note_id: int, summary_type: str, content: str) -> int:
        """Save a generated summary."""
        db = get_db()
        cursor = db.execute(
            """
            INSERT INTO summaries (note_id, summary_type, content)
            VALUES (?, ?, ?)
            """,
            (note_id, summary_type, content)
        )
        db.commit()
        return cursor.lastrowid
    
    @staticmethod
    def get_by_note(note_id: int, summary_type: str = None) -> List[Dict[str, Any]]:
        """Get summaries for a note, optionally by type."""
        db = get_db()
        
        if summary_type:
            cursor = db.execute(
                "SELECT * FROM summaries WHERE note_id = ? AND summary_type = ? ORDER BY created_at DESC",
                (note_id, summary_type)
            )
        else:
            cursor = db.execute(
                "SELECT * FROM summaries WHERE note_id = ? ORDER BY created_at DESC",
                (note_id,)
            )
        return [dict(row) for row in cursor.fetchall()]
    
    @staticmethod
    def get_latest(note_id: int, summary_type: str) -> Optional[Dict[str, Any]]:
        """Get the newest summary of a particular type."""
        db = get_db()
        cursor = db.execute(
            """
            SELECT * FROM summaries 
            WHERE note_id = ? AND summary_type = ?
            ORDER BY created_at DESC LIMIT 1
            """,
            (note_id, summary_type)
        )
        row = cursor.fetchone()
        return dict(row) if row else None
    
    @staticmethod
    def delete(summary_id: int) -> bool:
        """Remove one summary."""
        db = get_db()
        db.execute("DELETE FROM summaries WHERE id = ?", (summary_id,))
        db.commit()
        return True
    
    @staticmethod
    def delete_by_note(note_id: int) -> int:
        """Remove all summaries for a note."""
        db = get_db()
        cursor = db.execute("DELETE FROM summaries WHERE note_id = ?", (note_id,))
        db.commit()
        return cursor.rowcount


class QAPairModel:
    """Question-answer pairs generated from notes."""
    
    @staticmethod
    def create(note_id: int, question: str, answer: str) -> int:
        """Save a Q&A pair."""
        db = get_db()
        cursor = db.execute(
            """
            INSERT INTO qa_pairs (note_id, question, answer)
            VALUES (?, ?, ?)
            """,
            (note_id, question, answer)
        )
        db.commit()
        return cursor.lastrowid
    
    @staticmethod
    def get_by_note(note_id: int, limit: int = 50) -> List[Dict[str, Any]]:
        """All Q&A pairs for a note."""
        db = get_db()
        cursor = db.execute(
            """
            SELECT * FROM qa_pairs 
            WHERE note_id = ?
            ORDER BY created_at DESC
            LIMIT ?
            """,
            (note_id, limit)
        )
        return [dict(row) for row in cursor.fetchall()]
    
    @staticmethod
    def get_by_id(qa_id: int) -> Optional[Dict[str, Any]]:
        """Fetch one Q&A pair."""
        db = get_db()
        cursor = db.execute(
            "SELECT * FROM qa_pairs WHERE id = ?",
            (qa_id,)
        )
        row = cursor.fetchone()
        return dict(row) if row else None
    
    @staticmethod
    def delete(qa_id: int) -> bool:
        """Remove one Q&A pair."""
        db = get_db()
        db.execute("DELETE FROM qa_pairs WHERE id = ?", (qa_id,))
        db.commit()
        return True
    
    @staticmethod
    def get_recent(limit: int = 20) -> List[Dict[str, Any]]:
        """Recent Q&A pairs across all notes."""
        db = get_db()
        cursor = db.execute(
            """
            SELECT qa.*, n.title as note_title
            FROM qa_pairs qa
            JOIN notes n ON qa.note_id = n.id
            ORDER BY qa.created_at DESC
            LIMIT ?
            """,
            (limit,)
        )
        return [dict(row) for row in cursor.fetchall()]


class QuizModel:
    """Quiz definitions (questions stored as JSON)."""
    
    TYPE_MCQ = "mcq"
    TYPE_SHORT = "short"
    
    @staticmethod
    def create(note_id: int, quiz_type: str, questions_json: str) -> int:
        """Save a quiz definition."""
        db = get_db()
        cursor = db.execute(
            """
            INSERT INTO quizzes (note_id, quiz_type, questions_json)
            VALUES (?, ?, ?)
            """,
            (note_id, quiz_type, questions_json)
        )
        db.commit()
        return cursor.lastrowid
    
    @staticmethod
    def get_by_id(quiz_id: int) -> Optional[Dict[str, Any]]:
        """Fetch one quiz."""
        db = get_db()
        cursor = db.execute(
            "SELECT * FROM quizzes WHERE id = ?",
            (quiz_id,)
        )
        row = cursor.fetchone()
        return dict(row) if row else None
    
    @staticmethod
    def get_by_note(note_id: int, limit: int = 10) -> List[Dict[str, Any]]:
        """Quizzes for a specific note."""
        db = get_db()
        cursor = db.execute(
            """
            SELECT * FROM quizzes 
            WHERE note_id = ?
            ORDER BY created_at DESC
            LIMIT ?
            """,
            (note_id, limit)
        )
        return [dict(row) for row in cursor.fetchall()]


class QuizResultModel:
    """Stores quiz attempts and scores."""
    
    @staticmethod
    def create(quiz_id: int, note_id: int, score: int, 
               total_questions: int, time_taken: int, answers_json: str) -> int:
        """Record a completed quiz attempt."""
        db = get_db()
        cursor = db.execute(
            """
            INSERT INTO quiz_results (quiz_id, note_id, score, total_questions, time_taken, answers_json)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (quiz_id, note_id, score, total_questions, time_taken, answers_json)
        )
        db.commit()
        return cursor.lastrowid
    
    @staticmethod
    def get_by_note(note_id: int, limit: int = 20) -> List[Dict[str, Any]]:
        """Quiz results for a note."""
        db = get_db()
        cursor = db.execute(
            """
            SELECT * FROM quiz_results 
            WHERE note_id = ?
            ORDER BY created_at DESC
            LIMIT ?
            """,
            (note_id, limit)
        )
        return [dict(row) for row in cursor.fetchall()]
    
    @staticmethod
    def get_stats(note_id: int = None) -> Dict[str, Any]:
        """Quiz stats: count, avg score, total time."""
        db = get_db()
        
        if note_id:
            cursor = db.execute(
                """
                SELECT 
                    COUNT(*) as total_quizzes,
                    AVG(score * 100.0 / total_questions) as avg_score,
                    SUM(time_taken) as total_time
                FROM quiz_results WHERE note_id = ?
                """,
                (note_id,)
            )
        else:
            cursor = db.execute(
                """
                SELECT 
                    COUNT(*) as total_quizzes,
                    AVG(score * 100.0 / total_questions) as avg_score,
                    SUM(time_taken) as total_time
                FROM quiz_results
                """
            )
        
        row = cursor.fetchone()
        return {
            "total_quizzes": row['total_quizzes'] or 0,
            "avg_score": round(row['avg_score'] or 0, 1),
            "total_time": row['total_time'] or 0
        }


class FlashcardModel:
    """Flashcards with spaced repetition scheduling."""
    
    # Difficulty levels
    EASY = 1
    MEDIUM = 2
    HARD = 3
    
    # How many days until next review, by difficulty
    INTERVALS = {
        EASY: 7,      # Easy = 7 days
        MEDIUM: 3,    # Medium = 3 days
        HARD: 1       # Hard = tomorrow
    }
    
    @staticmethod
    def create(note_id: int, front: str, back: str) -> int:
        """Add a flashcard, immediately due for first review."""
        db = get_db()
        cursor = db.execute(
            """
            INSERT INTO flashcards (note_id, front, back, next_review)
            VALUES (?, ?, ?, datetime('now'))
            """,
            (note_id, front, back)
        )
        db.commit()
        return cursor.lastrowid
    
    @staticmethod
    def create_batch(note_id: int, cards: List[Dict]) -> int:
        """Insert multiple flashcards at once."""
        db = get_db()
        count = 0
        for card in cards:
            db.execute(
                """
                INSERT INTO flashcards (note_id, front, back, next_review)
                VALUES (?, ?, ?, datetime('now'))
                """,
                (note_id, card.get('front', ''), card.get('back', ''))
            )
            count += 1
        db.commit()
        return count
    
    @staticmethod
    def get_by_note(note_id: int) -> List[Dict[str, Any]]:
        """All flashcards for a note."""
        db = get_db()
        cursor = db.execute(
            "SELECT * FROM flashcards WHERE note_id = ? ORDER BY created_at",
            (note_id,)
        )
        return [dict(row) for row in cursor.fetchall()]
    
    @staticmethod
    def get_due(limit: int = 20) -> List[Dict[str, Any]]:
        """Cards where next_review is in the past (due now)."""
        db = get_db()
        cursor = db.execute(
            """
            SELECT f.*, n.title as note_title
            FROM flashcards f
            JOIN notes n ON f.note_id = n.id
            WHERE f.next_review <= datetime('now')
            ORDER BY f.next_review ASC
            LIMIT ?
            """,
            (limit,)
        )
        return [dict(row) for row in cursor.fetchall()]
    
    @staticmethod
    def get_due_count() -> int:
        """How many cards are due right now."""
        db = get_db()
        cursor = db.execute(
            "SELECT COUNT(*) as count FROM flashcards WHERE next_review <= datetime('now')"
        )
        return cursor.fetchone()['count']
    
    @staticmethod
    def get_total_count() -> int:
        """Total number of flashcards."""
        db = get_db()
        cursor = db.execute("SELECT COUNT(*) as count FROM flashcards")
        return cursor.fetchone()['count']
    
    @staticmethod
    def update_review(card_id: int, difficulty: int):
        """Update next review date based on difficulty rating."""
        days = FlashcardModel.INTERVALS.get(difficulty, 1)
        
        db = get_db()
        db.execute(
            """
            UPDATE flashcards 
            SET difficulty = ?,
                next_review = datetime('now', '+' || ? || ' days'),
                review_count = review_count + 1
            WHERE id = ?
            """,
            (difficulty, days, card_id)
        )
        db.commit()
    
    @staticmethod
    def delete(card_id: int) -> bool:
        """Remove a flashcard."""
        db = get_db()
        db.execute("DELETE FROM flashcards WHERE id = ?", (card_id,))
        db.commit()
        return True
    
    @staticmethod
    def get_stats() -> Dict[str, Any]:
        """Counts: total, due, reviewed at least once."""
        db = get_db()
        
        total = db.execute("SELECT COUNT(*) as c FROM flashcards").fetchone()['c']
        due = db.execute(
            "SELECT COUNT(*) as c FROM flashcards WHERE next_review <= datetime('now')"
        ).fetchone()['c']
        reviewed = db.execute(
            "SELECT COUNT(*) as c FROM flashcards WHERE review_count > 0"
        ).fetchone()['c']
        
        return {
            "total": total,
            "due": due,
            "reviewed": reviewed
        }


class RevisionSessionModel:
    """Revision study sessions with topic tracking."""
    
    STATUS_ACTIVE = 'active'
    STATUS_PAUSED = 'paused'
    STATUS_COMPLETED = 'completed'
    
    @staticmethod
    def create(subject_id: int, topics: List[Dict], total_time: int) -> int:
        """Start a new revision session."""
        import json
        db = get_db()
        cursor = db.execute(
            """
            INSERT INTO revision_sessions (subject_id, topics_json, total_time, status)
            VALUES (?, ?, ?, ?)
            """,
            (subject_id, json.dumps(topics), total_time, RevisionSessionModel.STATUS_ACTIVE)
        )
        db.commit()
        return cursor.lastrowid
    
    @staticmethod
    def get_by_id(session_id: int) -> Optional[Dict[str, Any]]:
        """Fetch one session."""
        db = get_db()
        cursor = db.execute(
            """
            SELECT rs.*, s.name as subject_name, s.color as subject_color
            FROM revision_sessions rs
            LEFT JOIN subjects s ON rs.subject_id = s.id
            WHERE rs.id = ?
            """,
            (session_id,)
        )
        row = cursor.fetchone()
        return dict(row) if row else None
    
    @staticmethod
    def get_active() -> Optional[Dict[str, Any]]:
        """Find the currently running session (if any)."""
        db = get_db()
        cursor = db.execute(
            """
            SELECT rs.*, s.name as subject_name
            FROM revision_sessions rs
            LEFT JOIN subjects s ON rs.subject_id = s.id
            WHERE rs.status = ?
            ORDER BY rs.started_at DESC
            LIMIT 1
            """,
            (RevisionSessionModel.STATUS_ACTIVE,)
        )
        row = cursor.fetchone()
        return dict(row) if row else None
    
    @staticmethod
    def update_progress(session_id: int, time_spent: int, completed_topics: List[int]):
        """Save progress mid-session."""
        import json
        db = get_db()
        db.execute(
            """
            UPDATE revision_sessions 
            SET time_spent = ?, completed_topics = ?
            WHERE id = ?
            """,
            (time_spent, json.dumps(completed_topics), session_id)
        )
        db.commit()
    
    @staticmethod
    def pause(session_id: int):
        """Pause a running session."""
        db = get_db()
        db.execute(
            "UPDATE revision_sessions SET status = ? WHERE id = ?",
            (RevisionSessionModel.STATUS_PAUSED, session_id)
        )
        db.commit()
    
    @staticmethod
    def resume(session_id: int):
        """Unpause a session."""
        db = get_db()
        db.execute(
            "UPDATE revision_sessions SET status = ? WHERE id = ?",
            (RevisionSessionModel.STATUS_ACTIVE, session_id)
        )
        db.commit()
    
    @staticmethod
    def complete(session_id: int, time_spent: int, completed_topics: List[int]):
        """Mark session done."""
        import json
        db = get_db()
        db.execute(
            """
            UPDATE revision_sessions 
            SET status = ?, time_spent = ?, completed_topics = ?, completed_at = datetime('now')
            WHERE id = ?
            """,
            (RevisionSessionModel.STATUS_COMPLETED, time_spent, json.dumps(completed_topics), session_id)
        )
        db.commit()
    
    @staticmethod
    def get_recent(limit: int = 10) -> List[Dict[str, Any]]:
        """Most recent sessions."""
        db = get_db()
        cursor = db.execute(
            """
            SELECT rs.*, s.name as subject_name
            FROM revision_sessions rs
            LEFT JOIN subjects s ON rs.subject_id = s.id
            ORDER BY rs.started_at DESC
            LIMIT ?
            """,
            (limit,)
        )
        return [dict(row) for row in cursor.fetchall()]
    
    @staticmethod
    def get_stats() -> Dict[str, Any]:
        """Revision stats: total, completed, time spent."""
        db = get_db()
        
        total = db.execute("SELECT COUNT(*) as c FROM revision_sessions").fetchone()['c']
        completed = db.execute(
            "SELECT COUNT(*) as c FROM revision_sessions WHERE status = ?",
            (RevisionSessionModel.STATUS_COMPLETED,)
        ).fetchone()['c']
        total_time = db.execute(
            "SELECT COALESCE(SUM(time_spent), 0) as t FROM revision_sessions"
        ).fetchone()['t']
        
        return {
            "total_sessions": total,
            "completed": completed,
            "total_time": total_time
        }


class PracticeSessionModel:
    """Practice quiz sessions with scoring."""
    
    @staticmethod
    def create(note_id: int, questions: List[Dict], timed_mode: bool = False) -> int:
        """Start a practice session."""
        import json
        db = get_db()
        cursor = db.execute(
            """
            INSERT INTO practice_sessions (note_id, total_questions, questions_json, timed_mode)
            VALUES (?, ?, ?, ?)
            """,
            (note_id, len(questions), json.dumps(questions), 1 if timed_mode else 0)
        )
        db.commit()
        return cursor.lastrowid
    
    @staticmethod
    def complete(session_id: int, correct: int, total: int, time_spent: int, answers: List[Dict]):
        """Save results when practice is finished."""
        import json
        score = int((correct / total) * 100) if total > 0 else 0
        
        db = get_db()
        db.execute(
            """
            UPDATE practice_sessions 
            SET correct_answers = ?, score = ?, time_spent = ?, answers_json = ?
            WHERE id = ?
            """,
            (correct, score, time_spent, json.dumps(answers), session_id)
        )
        db.commit()
    
    @staticmethod
    def get_by_id(session_id: int) -> Optional[Dict[str, Any]]:
        """Fetch one session."""
        db = get_db()
        cursor = db.execute(
            """
            SELECT ps.*, n.title as note_title
            FROM practice_sessions ps
            LEFT JOIN notes n ON ps.note_id = n.id
            WHERE ps.id = ?
            """,
            (session_id,)
        )
        row = cursor.fetchone()
        return dict(row) if row else None
    
    @staticmethod
    def get_recent(limit: int = 10) -> List[Dict[str, Any]]:
        """Recent practice sessions."""
        db = get_db()
        cursor = db.execute(
            """
            SELECT ps.*, n.title as note_title
            FROM practice_sessions ps
            LEFT JOIN notes n ON ps.note_id = n.id
            ORDER BY ps.created_at DESC
            LIMIT ?
            """,
            (limit,)
        )
        return [dict(row) for row in cursor.fetchall()]
    
    @staticmethod
    def get_stats() -> Dict[str, Any]:
        """Practice stats: sessions, avg score, questions attempted."""
        db = get_db()
        
        total = db.execute("SELECT COUNT(*) as c FROM practice_sessions").fetchone()['c']
        avg_score = db.execute(
            "SELECT COALESCE(AVG(score), 0) as avg FROM practice_sessions"
        ).fetchone()['avg']
        total_questions = db.execute(
            "SELECT COALESCE(SUM(total_questions), 0) as t FROM practice_sessions"
        ).fetchone()['t']
        
        return {
            "total_sessions": total,
            "avg_score": int(avg_score),
            "total_questions": total_questions
        }


class WeakTopicModel:
    """Tracks topics the student keeps getting wrong."""
    
    @staticmethod
    def record_incorrect(note_id: int, topic: str):
        """Bump the incorrect count for a topic (or create it)."""
        db = get_db()
        
        # Upsert: increment if exists, insert if new
        existing = db.execute(
            "SELECT id, incorrect_count FROM weak_topics WHERE note_id = ? AND topic = ?",
            (note_id, topic)
        ).fetchone()
        
        if existing:
            db.execute(
                "UPDATE weak_topics SET incorrect_count = ?, last_tested = datetime('now') WHERE id = ?",
                (existing['incorrect_count'] + 1, existing['id'])
            )
        else:
            db.execute(
                "INSERT INTO weak_topics (note_id, topic) VALUES (?, ?)",
                (note_id, topic)
            )
        db.commit()
    
    @staticmethod
    def get_weak_topics(limit: int = 10) -> List[Dict[str, Any]]:
        """Worst topics first (most wrong answers)."""
        db = get_db()
        cursor = db.execute(
            """
            SELECT wt.*, n.title as note_title
            FROM weak_topics wt
            LEFT JOIN notes n ON wt.note_id = n.id
            ORDER BY wt.incorrect_count DESC, wt.last_tested DESC
            LIMIT ?
            """,
            (limit,)
        )
        return [dict(row) for row in cursor.fetchall()]
    
    @staticmethod
    def get_by_note(note_id: int) -> List[Dict[str, Any]]:
        """Weak topics for one note."""
        db = get_db()
        cursor = db.execute(
            "SELECT * FROM weak_topics WHERE note_id = ? ORDER BY incorrect_count DESC",
            (note_id,)
        )
        return [dict(row) for row in cursor.fetchall()]
    
    @staticmethod
    def clear_topic(note_id: int, topic: str):
        """Remove a topic when the student has mastered it."""
        db = get_db()
        db.execute(
            "DELETE FROM weak_topics WHERE note_id = ? AND topic = ?",
            (note_id, topic)
        )
        db.commit()


class StudyTimeModel:
    """Study session time tracking."""
    
    # What the student was doing
    READING = 'reading'
    FLASHCARDS = 'flashcards'
    QUIZ = 'quiz'
    PRACTICE = 'practice'
    REVISION = 'revision'
    
    @staticmethod
    def start_session(subject_id: int = None, activity_type: str = 'reading') -> int:
        """Create a session row when studying starts."""
        db = get_db()
        cursor = db.execute(
            """
            INSERT INTO study_sessions (subject_id, activity_type)
            VALUES (?, ?)
            """,
            (subject_id, activity_type)
        )
        db.commit()
        return cursor.lastrowid
    
    @staticmethod
    def end_session(session_id: int, duration_seconds: int):
        """Set duration and end timestamp."""
        db = get_db()
        db.execute(
            """
            UPDATE study_sessions 
            SET duration_seconds = ?, ended_at = datetime('now')
            WHERE id = ?
            """,
            (duration_seconds, session_id)
        )
        db.commit()
    
    @staticmethod
    def log_time(note_id: int, activity_type: str, duration_seconds: int):
        """Quick log for a finished session (no start/stop needed)."""
        db = get_db()
        
        # Look up the subject from the note
        cursor = db.execute("SELECT subject_id FROM notes WHERE id = ?", (note_id,))
        row = cursor.fetchone()
        subject_id = row['subject_id'] if row else None
        
        db.execute(
            """
            INSERT INTO study_sessions (subject_id, activity_type, duration_seconds, date, ended_at)
            VALUES (?, ?, ?, date('now'), datetime('now'))
            """,
            (subject_id, activity_type, duration_seconds)
        )
        db.commit()
    
    @staticmethod
    def get_today_total() -> int:
        """Total seconds studied today."""
        db = get_db()
        cursor = db.execute(
            "SELECT COALESCE(SUM(duration_seconds), 0) as total FROM study_sessions WHERE date = date('now')"
        )
        return cursor.fetchone()['total']
    
    @staticmethod
    def get_week_total() -> int:
        """Total seconds studied in the last 7 days."""
        db = get_db()
        cursor = db.execute(
            """
            SELECT COALESCE(SUM(duration_seconds), 0) as total 
            FROM study_sessions 
            WHERE date >= date('now', '-7 days')
            """
        )
        return cursor.fetchone()['total']
    
    @staticmethod
    def get_by_subject() -> List[Dict[str, Any]]:
        """Time spent per subject."""
        db = get_db()
        cursor = db.execute(
            """
            SELECT s.name as subject_name, s.color as subject_color,
                   COALESCE(SUM(ss.duration_seconds), 0) as total_seconds
            FROM study_sessions ss
            LEFT JOIN subjects s ON ss.subject_id = s.id
            GROUP BY ss.subject_id
            ORDER BY total_seconds DESC
            """
        )
        return [dict(row) for row in cursor.fetchall()]
    
    @staticmethod
    def get_by_activity() -> List[Dict[str, Any]]:
        """Time spent per activity type."""
        db = get_db()
        cursor = db.execute(
            """
            SELECT activity_type, COALESCE(SUM(duration_seconds), 0) as total_seconds
            FROM study_sessions
            GROUP BY activity_type
            ORDER BY total_seconds DESC
            """
        )
        return [dict(row) for row in cursor.fetchall()]
    
    @staticmethod
    def get_daily_breakdown(days: int = 7) -> List[Dict[str, Any]]:
        """Daily totals for the last N days."""
        db = get_db()
        cursor = db.execute(
            """
            SELECT date, COALESCE(SUM(duration_seconds), 0) as total_seconds
            FROM study_sessions
            WHERE date >= date('now', '-' || ? || ' days')
            GROUP BY date
            ORDER BY date DESC
            """,
            (days,)
        )
        return [dict(row) for row in cursor.fetchall()]
    
    @staticmethod
    def get_stats() -> Dict[str, Any]:
        """All-up study time stats."""
        db = get_db()
        
        today = StudyTimeModel.get_today_total()
        week = StudyTimeModel.get_week_total()
        
        total = db.execute(
            "SELECT COALESCE(SUM(duration_seconds), 0) as t FROM study_sessions"
        ).fetchone()['t']
        
        sessions = db.execute(
            "SELECT COUNT(*) as c FROM study_sessions"
        ).fetchone()['c']
        
        return {
            "today_seconds": today,
            "week_seconds": week,
            "total_seconds": total,
            "total_sessions": sessions,
            "today_hours": round(today / 3600, 1),
            "week_hours": round(week / 3600, 1),
            "total_hours": round(total / 3600, 1)
        }


class PerformanceModel:
    """Aggregated accuracy and progress metrics."""
    
    @staticmethod
    def get_overall_accuracy() -> float:
        """Combine quiz + practice accuracy into one number."""
        db = get_db()
        
        # Quizzes: score = correct count, total_questions = total
        quiz_data = db.execute("""
            SELECT COALESCE(SUM(score), 0) as total_correct,
                   COALESCE(SUM(total_questions), 0) as total
            FROM quiz_results
        """).fetchone()
        
        # Practice sessions
        practice_data = db.execute("""
            SELECT COALESCE(SUM(correct_answers), 0) as correct,
                   COALESCE(SUM(total_questions), 0) as total
            FROM practice_sessions
        """).fetchone()
        
        total_correct = quiz_data['total_correct'] + practice_data['correct']
        total_questions = quiz_data['total'] + practice_data['total']
        
        if total_questions == 0:
            return 0.0
        
        return round((total_correct / total_questions) * 100, 1)
    
    @staticmethod
    def get_subject_mastery() -> List[Dict[str, Any]]:
        """Per-subject mastery scores."""
        db = get_db()
        
        cursor = db.execute("""
            SELECT 
                s.id as subject_id,
                s.name as subject_name,
                s.color as subject_color,
                COALESCE(AVG(qr.score), 0) as avg_quiz_score,
                COUNT(DISTINCT qr.id) as quiz_count,
                COUNT(DISTINCT f.id) as flashcard_count,
                COALESCE(AVG(CASE WHEN f.difficulty = 1 THEN 100 
                                  WHEN f.difficulty = 2 THEN 60 
                                  WHEN f.difficulty = 3 THEN 30 
                                  ELSE 50 END), 50) as flashcard_score
            FROM subjects s
            LEFT JOIN notes n ON n.subject_id = s.id
            LEFT JOIN quiz_results qr ON qr.note_id = n.id
            LEFT JOIN flashcards f ON f.note_id = n.id
            GROUP BY s.id
            ORDER BY s.name
        """)
        
        results = []
        for row in cursor.fetchall():
            row_dict = dict(row)
            # Calculate mastery as weighted average
            quiz_weight = min(row_dict['quiz_count'] * 10, 50)  # Max 50% from quizzes
            flashcard_weight = min(row_dict['flashcard_count'] * 2, 50)  # Max 50% from flashcards
            
            if quiz_weight + flashcard_weight > 0:
                mastery = (row_dict['avg_quiz_score'] * quiz_weight + 
                          row_dict['flashcard_score'] * flashcard_weight) / (quiz_weight + flashcard_weight)
            else:
                mastery = 0
            
            row_dict['mastery'] = round(mastery, 1)
            results.append(row_dict)
        
        return results
    
    @staticmethod
    def get_weekly_trend() -> List[Dict[str, Any]]:
        """Get performance trend for last 7 days"""
        db = get_db()
        
        cursor = db.execute("""
            SELECT 
                date(created_at) as date,
                AVG(score) as avg_score,
                COUNT(*) as count
            FROM quiz_results
            WHERE created_at >= date('now', '-7 days')
            GROUP BY date(created_at)
            ORDER BY date
        """)
        
        return [dict(row) for row in cursor.fetchall()]
    
    @staticmethod
    def get_weak_areas(limit: int = 5) -> List[Dict[str, Any]]:
        """Get weak areas from multiple sources: quizzes, flashcards, weak_topics"""
        db = get_db()
        weak_areas = []
        seen = set()
        
        # Source 1: Subjects with low quiz scores (below 60%)
        try:
            low_quiz_subjects = db.execute("""
                SELECT s.name as topic, 
                       ROUND(SUM(qr.score) * 100.0 / NULLIF(SUM(qr.total_questions), 0), 1) as avg_score,
                       COUNT(qr.id) as attempt_count,
                       n.title as note_title
                FROM quiz_results qr
                JOIN notes n ON qr.note_id = n.id
                LEFT JOIN subjects s ON n.subject_id = s.id
                GROUP BY n.subject_id
                HAVING (SUM(qr.score) * 100.0 / NULLIF(SUM(qr.total_questions), 0)) < 60 AND COUNT(qr.id) >= 1
                ORDER BY avg_score ASC
            """).fetchall()
            
            for row in low_quiz_subjects:
                topic = row['topic'] or row['note_title'] or 'Unknown'
                key = f"quiz_{topic}"
                if key not in seen:
                    seen.add(key)
                    weakness = max(0, 100 - (row['avg_score'] or 0))
                    weak_areas.append({
                        'topic': topic,
                        'note_title': row['note_title'] or topic,
                        'source': 'Quiz Performance',
                        'detail': f"Avg score: {row['avg_score']:.0f}%",
                        'incorrect_count': int(weakness),
                        'weakness_score': weakness
                    })
        except Exception:
            pass
        
        # Source 2: Notes with many hard-rated flashcards
        try:
            hard_flashcards = db.execute("""
                SELECT n.title as note_title,
                       COALESCE(s.name, n.title) as topic,
                       COUNT(*) as total_cards,
                       SUM(CASE WHEN f.difficulty = 3 THEN 1 ELSE 0 END) as hard_count,
                       ROUND(SUM(CASE WHEN f.difficulty = 3 THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 1) as hard_pct
                FROM flashcards f
                JOIN notes n ON f.note_id = n.id
                LEFT JOIN subjects s ON n.subject_id = s.id
                WHERE f.review_count > 0
                GROUP BY f.note_id
                HAVING hard_count >= 1 AND hard_pct > 30
                ORDER BY hard_pct DESC
            """).fetchall()
            
            for row in hard_flashcards:
                topic = row['topic'] or 'Unknown'
                key = f"flash_{topic}"
                if key not in seen:
                    seen.add(key)
                    weakness = row['hard_pct'] or 0
                    weak_areas.append({
                        'topic': topic,
                        'note_title': row['note_title'] or topic,
                        'source': 'Flashcard Difficulty',
                        'detail': f"{row['hard_count']}/{row['total_cards']} cards rated hard",
                        'incorrect_count': int(row['hard_count']),
                        'weakness_score': weakness
                    })
        except Exception:
            pass
        
        # Source 3: Notes with overdue flashcards (not reviewed)
        try:
            overdue_cards = db.execute("""
                SELECT COALESCE(s.name, n.title) as topic,
                       n.title as note_title,
                       COUNT(*) as overdue_count
                FROM flashcards f
                JOIN notes n ON f.note_id = n.id
                LEFT JOIN subjects s ON n.subject_id = s.id
                WHERE f.next_review <= datetime('now') AND f.review_count > 0
                GROUP BY f.note_id
                HAVING overdue_count >= 3
                ORDER BY overdue_count DESC
            """).fetchall()
            
            for row in overdue_cards:
                topic = row['topic'] or 'Unknown'
                key = f"overdue_{topic}"
                if key not in seen:
                    seen.add(key)
                    weak_areas.append({
                        'topic': topic,
                        'note_title': row['note_title'] or topic,
                        'source': 'Overdue Review',
                        'detail': f"{row['overdue_count']} cards overdue",
                        'incorrect_count': int(row['overdue_count']),
                        'weakness_score': min(row['overdue_count'] * 10, 80)
                    })
        except Exception:
            pass
        
        # Source 4: Explicit weak topics from quiz wrong answers
        try:
            explicit_weak = db.execute("""
                SELECT wt.topic, wt.incorrect_count, n.title as note_title
                FROM weak_topics wt
                JOIN notes n ON wt.note_id = n.id
                ORDER BY wt.incorrect_count DESC
                LIMIT ?
            """, (limit,)).fetchall()
            
            for row in explicit_weak:
                topic = row['topic'] or 'Unknown'
                key = f"explicit_{topic}"
                if key not in seen:
                    seen.add(key)
                    weak_areas.append({
                        'topic': topic,
                        'note_title': row['note_title'] or 'Unknown',
                        'source': 'Repeated Mistakes',
                        'detail': f"{row['incorrect_count']} wrong answers",
                        'incorrect_count': int(row['incorrect_count']),
                        'weakness_score': min(row['incorrect_count'] * 15, 100)
                    })
        except Exception:
            pass
        
        # Sort by weakness_score descending and limit
        weak_areas.sort(key=lambda x: x.get('weakness_score', 0), reverse=True)
        return weak_areas[:limit]
    
    @staticmethod
    def get_improvement_rate() -> float:
        """Calculate improvement rate comparing recent vs older performance"""
        db = get_db()
        
        # Recent (last 7 days) - calculate percentage per result
        recent_data = db.execute("""
            SELECT COALESCE(SUM(score), 0) as correct,
                   COALESCE(SUM(total_questions), 0) as total
            FROM quiz_results
            WHERE created_at >= date('now', '-7 days')
        """).fetchone()
        recent = (recent_data['correct'] * 100.0 / recent_data['total']) if recent_data['total'] > 0 else 0
        
        # Older (8-30 days ago)
        older_data = db.execute("""
            SELECT COALESCE(SUM(score), 0) as correct,
                   COALESCE(SUM(total_questions), 0) as total
            FROM quiz_results
            WHERE created_at >= date('now', '-30 days')
            AND created_at < date('now', '-7 days')
        """).fetchone()
        older = (older_data['correct'] * 100.0 / older_data['total']) if older_data['total'] > 0 else 0
        
        if older == 0:
            return 0.0
        
        return round(((recent - older) / older) * 100, 1)
    
    @staticmethod
    def get_full_stats() -> Dict[str, Any]:
        """Get comprehensive performance statistics"""
        return {
            "overall_accuracy": PerformanceModel.get_overall_accuracy(),
            "subject_mastery": PerformanceModel.get_subject_mastery(),
            "weekly_trend": PerformanceModel.get_weekly_trend(),
            "weak_areas": PerformanceModel.get_weak_areas(),
            "improvement_rate": PerformanceModel.get_improvement_rate()
        }


class RevisionSessionModel:
    """Extended revision session tracking with detailed phase timings."""
    
    @staticmethod
    def create(subject_id: int = None, duration_planned: int = 30, note_ids: List[int] = None) -> int:
        """Start a revision session."""
        import json
        db = get_db()
        cursor = db.execute(
            """
            INSERT INTO revision_sessions (subject_id, duration_planned, notes_json, started_at)
            VALUES (?, ?, ?, ?)
            """,
            (subject_id, duration_planned, json.dumps(note_ids) if note_ids else None, datetime.now().isoformat())
        )
        db.commit()
        return cursor.lastrowid
    
    @staticmethod
    def update_time_tracking(session_id: int, time_on_notes: int = 0, time_on_summaries: int = 0,
                              time_on_quizzes: int = 0, time_on_flashcards: int = 0) -> bool:
        """Save time spent on each revision phase."""
        db = get_db()
        db.execute(
            """
            UPDATE revision_sessions 
            SET time_on_notes = ?, time_on_summaries = ?, 
                time_on_quizzes = ?, time_on_flashcards = ?
            WHERE id = ?
            """,
            (time_on_notes, time_on_summaries, time_on_quizzes, time_on_flashcards, session_id)
        )
        db.commit()
        return True
    
    @staticmethod
    def update_quiz_stats(session_id: int, total_questions: int, correct_answers: int, avg_time: float) -> bool:
        """Save quiz performance numbers."""
        db = get_db()
        accuracy = (correct_answers / total_questions * 100) if total_questions > 0 else 0
        db.execute(
            """
            UPDATE revision_sessions 
            SET total_questions = ?, correct_answers = ?, quiz_accuracy = ?, avg_quiz_time = ?
            WHERE id = ?
            """,
            (total_questions, correct_answers, round(accuracy, 1), round(avg_time, 1), session_id)
        )
        db.commit()
        return True
    
    @staticmethod
    def complete(session_id: int, items_reviewed: int, items_correct: int, 
                 weak_areas: List[Dict] = None) -> bool:
        """Finish a session and save final stats."""
        import json
        db = get_db()
        
        # Calculate how long the session actually took
        session = db.execute(
            "SELECT started_at FROM revision_sessions WHERE id = ?",
            (session_id,)
        ).fetchone()
        
        if not session:
            return False
        
        started_at = datetime.fromisoformat(session['started_at'])
        duration_actual = int((datetime.now() - started_at).total_seconds() // 60)
        accuracy = (items_correct / items_reviewed * 100) if items_reviewed > 0 else 0.0
        
        db.execute(
            """
            UPDATE revision_sessions 
            SET completed_at = ?, duration_actual = ?, items_reviewed = ?, 
                items_correct = ?, accuracy = ?, weak_areas_json = ?
            WHERE id = ?
            """,
            (
                datetime.now().isoformat(),
                duration_actual,
                items_reviewed,
                items_correct,
                round(accuracy, 1),
                json.dumps(weak_areas) if weak_areas else None,
                session_id
            )
        )
        db.commit()
        return True
    
    @staticmethod
    def get_by_id(session_id: int) -> Optional[Dict[str, Any]]:
        """Fetch one revision session."""
        db = get_db()
        cursor = db.execute(
            """
            SELECT rs.*, s.name as subject_name, s.icon as subject_icon
            FROM revision_sessions rs
            LEFT JOIN subjects s ON rs.subject_id = s.id
            WHERE rs.id = ?
            """,
            (session_id,)
        )
        row = cursor.fetchone()
        return dict(row) if row else None
    
    @staticmethod
    def get_history(limit: int = 20) -> List[Dict[str, Any]]:
        """Past completed sessions."""
        db = get_db()
        cursor = db.execute(
            """
            SELECT rs.*, s.name as subject_name, s.icon as subject_icon, s.color as subject_color
            FROM revision_sessions rs
            LEFT JOIN subjects s ON rs.subject_id = s.id
            WHERE rs.completed_at IS NOT NULL
            ORDER BY rs.started_at DESC
            LIMIT ?
            """,
            (limit,)
        )
        return [dict(row) for row in cursor.fetchall()]
    
    @staticmethod
    def get_stats() -> Dict[str, Any]:
        """Revision stats: sessions, time, accuracy, items."""
        db = get_db()
        
        # Total sessions
        total = db.execute(
            "SELECT COUNT(*) as count FROM revision_sessions WHERE completed_at IS NOT NULL"
        ).fetchone()['count']
        
        # Total time
        total_time = db.execute(
            "SELECT COALESCE(SUM(duration_actual), 0) as total FROM revision_sessions WHERE completed_at IS NOT NULL"
        ).fetchone()['total']
        
        # Average accuracy
        avg_accuracy = db.execute(
            "SELECT COALESCE(AVG(accuracy), 0) as avg FROM revision_sessions WHERE completed_at IS NOT NULL"
        ).fetchone()['avg']
        
        # Items reviewed
        items_reviewed = db.execute(
            "SELECT COALESCE(SUM(items_reviewed), 0) as total FROM revision_sessions WHERE completed_at IS NOT NULL"
        ).fetchone()['total']
        
        return {
            "total_sessions": total,
            "total_minutes": total_time,
            "average_accuracy": round(avg_accuracy, 1),
            "items_reviewed": items_reviewed
        }
    
    @staticmethod
    def record_item_score(session_id: int, item_type: str, item_id: int,
                          difficulty_rating: int, time_spent: int = 0, 
                          was_correct: bool = True) -> int:
        """Log how well the student did on one item."""
        db = get_db()
        cursor = db.execute(
            """
            INSERT INTO revision_item_scores 
            (session_id, item_type, item_id, difficulty_rating, time_spent, was_correct)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (session_id, item_type, item_id, difficulty_rating, time_spent, 1 if was_correct else 0)
        )
        db.commit()
        return cursor.lastrowid
    
    @staticmethod
    def get_items_by_difficulty(subject_id: int = None) -> Dict[str, List[Dict]]:
        """Group flashcards and quizzes by difficulty for smarter review."""
        db = get_db()
        
        # Flashcards with their average difficulty
        flashcard_query = """
            SELECT f.id, f.front, f.back, f.note_id, n.title as note_title,
                   COALESCE(AVG(ris.difficulty_rating), 2) as avg_difficulty
            FROM flashcards f
            JOIN notes n ON f.note_id = n.id
            LEFT JOIN revision_item_scores ris ON ris.item_id = f.id AND ris.item_type = 'flashcard'
        """
        params = []
        if subject_id:
            flashcard_query += " WHERE n.subject_id = ?"
            params.append(subject_id)
        flashcard_query += " GROUP BY f.id ORDER BY avg_difficulty DESC"
        
        flashcards = [dict(row) for row in db.execute(flashcard_query, params).fetchall()]
        
        # Quizzes with their average difficulty
        quiz_query = """
            SELECT q.id, q.questions_json, q.note_id, n.title as note_title,
                   COALESCE(AVG(ris.difficulty_rating), 2) as avg_difficulty
            FROM quizzes q
            JOIN notes n ON q.note_id = n.id
            LEFT JOIN revision_item_scores ris ON ris.item_id = q.id AND ris.item_type = 'quiz'
        """
        params = []
        if subject_id:
            quiz_query += " WHERE n.subject_id = ?"
            params.append(subject_id)
        quiz_query += " GROUP BY q.id ORDER BY avg_difficulty DESC"
        
        quizzes = [dict(row) for row in db.execute(quiz_query, params).fetchall()]
        
        return {
            "flashcards": flashcards,
            "quizzes": quizzes,
            "hard": [f for f in flashcards if f.get('avg_difficulty', 2) >= 3] + 
                    [q for q in quizzes if q.get('avg_difficulty', 2) >= 3],
            "medium": [f for f in flashcards if 1 < f.get('avg_difficulty', 2) < 3] +
                      [q for q in quizzes if 1 < q.get('avg_difficulty', 2) < 3],
            "easy": [f for f in flashcards if f.get('avg_difficulty', 2) <= 1] +
                    [q for q in quizzes if q.get('avg_difficulty', 2) <= 1]
        }

