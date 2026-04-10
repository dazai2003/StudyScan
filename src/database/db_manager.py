"""
DB manager — single shared SQLite connection for the whole app.
Uses singleton pattern so there's only ever one instance.
"""

import sqlite3
from pathlib import Path
from typing import Optional
import threading

# Grab paths from config
import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from config import DATABASE_PATH, DATA_DIR


class DatabaseManager:
    """Singleton DB connection. Only one of these ever exists."""
    
    _instance: Optional['DatabaseManager'] = None
    _lock = threading.Lock()
    
    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        
        self._initialized = True
        self._connection: Optional[sqlite3.Connection] = None
        self._ensure_data_directory()
        self._init_database()
    
    def _ensure_data_directory(self):
        """Make sure data/ folder exists."""
        DATA_DIR.mkdir(parents=True, exist_ok=True)
    
    def _init_database(self):
        """Set up tables on first run."""
        self._create_tables()
    
    def get_connection(self) -> sqlite3.Connection:
        """Get the shared DB connection (lazy-created)."""
        if self._connection is None:
            self._connection = sqlite3.connect(
                str(DATABASE_PATH),
                check_same_thread=False  # multiple threads share this connection
            )
            self._connection.row_factory = sqlite3.Row
            # SQLite has FK enforcement off by default, we need it on
            self._connection.execute("PRAGMA foreign_keys = ON")
        return self._connection
    
    def _create_tables(self):
        """Create all tables if they don't exist yet."""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # --- Subjects ---
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS subjects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                color TEXT DEFAULT '#3B82F6',
                icon TEXT DEFAULT '📚',
                description TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # --- Tags ---
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS tags (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                color TEXT DEFAULT '#6B7280',
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # --- Notes (core content) ---
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                content TEXT,
                subject_id INTEGER,
                file_path TEXT,
                is_favorite INTEGER DEFAULT 0,
                note_type TEXT DEFAULT 'text',
                thumbnail_path TEXT,
                original_file_path TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (subject_id) REFERENCES subjects(id) ON DELETE SET NULL
            )
        """)
        
        # --- Note-Tag links (many-to-many) ---
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS note_tags (
                note_id INTEGER,
                tag_id INTEGER,
                PRIMARY KEY (note_id, tag_id),
                FOREIGN KEY (note_id) REFERENCES notes(id) ON DELETE CASCADE,
                FOREIGN KEY (tag_id) REFERENCES tags(id) ON DELETE CASCADE
            )
        """)
        
        # --- Study progress log ---
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS progress_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                note_id INTEGER,
                subject_id INTEGER,
                activity_type TEXT NOT NULL,
                duration_minutes INTEGER DEFAULT 0,
                score REAL,
                details TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (note_id) REFERENCES notes(id) ON DELETE SET NULL,
                FOREIGN KEY (subject_id) REFERENCES subjects(id) ON DELETE SET NULL
            )
        """)
        
        # --- Saved scroll positions per note ---
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS reading_positions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                note_id INTEGER UNIQUE,
                scroll_position REAL DEFAULT 0,
                zoom_level REAL DEFAULT 1.0,
                last_read_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (note_id) REFERENCES notes(id) ON DELETE CASCADE
            )
        """)
        
        # --- Highlights and margin notes ---
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS annotations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                note_id INTEGER NOT NULL,
                type TEXT NOT NULL,
                start_pos INTEGER,
                end_pos INTEGER,
                color TEXT,
                content TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (note_id) REFERENCES notes(id) ON DELETE CASCADE
            )
        """)
        
        # --- AI-generated summaries ---
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS summaries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                note_id INTEGER NOT NULL,
                summary_type TEXT NOT NULL,
                content TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (note_id) REFERENCES notes(id) ON DELETE CASCADE
            )
        """)
        
        # --- AI question-answer pairs ---
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS qa_pairs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                note_id INTEGER NOT NULL,
                question TEXT NOT NULL,
                answer TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (note_id) REFERENCES notes(id) ON DELETE CASCADE
            )
        """)
        
        # --- Quiz definitions ---
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS quizzes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                note_id INTEGER NOT NULL,
                quiz_type TEXT NOT NULL,
                questions_json TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (note_id) REFERENCES notes(id) ON DELETE CASCADE
            )
        """)
        
        # --- Quiz results/scores ---
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS quiz_results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                quiz_id INTEGER,
                note_id INTEGER NOT NULL,
                score INTEGER,
                total_questions INTEGER,
                time_taken INTEGER,
                answers_json TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (note_id) REFERENCES notes(id) ON DELETE CASCADE
            )
        """)
        
        # --- Flashcards with spaced repetition fields ---
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS flashcards (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                note_id INTEGER NOT NULL,
                front TEXT NOT NULL,
                back TEXT NOT NULL,
                difficulty INTEGER DEFAULT 0,
                next_review DATETIME DEFAULT CURRENT_TIMESTAMP,
                review_count INTEGER DEFAULT 0,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (note_id) REFERENCES notes(id) ON DELETE CASCADE
            )
        """)
        

        
        # --- Practice sessions ---
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS practice_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                note_id INTEGER,
                total_questions INTEGER DEFAULT 0,
                correct_answers INTEGER DEFAULT 0,
                score INTEGER DEFAULT 0,
                time_spent INTEGER DEFAULT 0,
                timed_mode INTEGER DEFAULT 0,
                questions_json TEXT,
                answers_json TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (note_id) REFERENCES notes(id) ON DELETE CASCADE
            )
        """)
        
        # --- Weak topics (tracks what the student gets wrong) ---
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS weak_topics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                note_id INTEGER,
                topic TEXT,
                incorrect_count INTEGER DEFAULT 1,
                last_tested DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (note_id) REFERENCES notes(id) ON DELETE CASCADE
            )
        """)
        
        # --- Study time tracking ---
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS study_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                subject_id INTEGER,
                activity_type TEXT DEFAULT 'reading',
                duration_seconds INTEGER DEFAULT 0,
                started_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                ended_at DATETIME,
                date TEXT DEFAULT (date('now')),
                FOREIGN KEY (subject_id) REFERENCES subjects(id) ON DELETE SET NULL
            )
        """)
        
        # --- Revision sessions ---
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS revision_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                subject_id INTEGER,
                duration_planned INTEGER DEFAULT 30,
                duration_actual INTEGER DEFAULT 0,
                items_reviewed INTEGER DEFAULT 0,
                items_correct INTEGER DEFAULT 0,
                accuracy REAL DEFAULT 0.0,
                weak_areas_json TEXT,
                started_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                completed_at DATETIME,
                FOREIGN KEY (subject_id) REFERENCES subjects(id) ON DELETE SET NULL
            )
        """)
        
        # --- Per-item difficulty scores within revision ---
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS revision_item_scores (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id INTEGER,
                item_type TEXT NOT NULL,
                item_id INTEGER NOT NULL,
                difficulty_rating INTEGER DEFAULT 2,
                time_spent INTEGER DEFAULT 0,
                was_correct INTEGER DEFAULT 1,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (session_id) REFERENCES revision_sessions(id) ON DELETE CASCADE
            )
        """)
        
        # Apply any schema changes for existing DBs
        self._run_migrations(cursor)
        
        # Indexes to speed up common queries
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_notes_subject 
            ON notes(subject_id)
        """)
        
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_notes_created 
            ON notes(created_at DESC)
        """)
        
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_progress_created 
            ON progress_records(created_at DESC)
        """)
        
        conn.commit()
        print(f"[OK] Database initialized at {DATABASE_PATH}")
    
    def execute(self, query: str, params: tuple = ()) -> sqlite3.Cursor:
        """Run a query and return the cursor."""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(query, params)
        return cursor
    
    def execute_many(self, query: str, params_list: list) -> sqlite3.Cursor:
        """Run the same query with a list of different params."""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.executemany(query, params_list)
        return cursor
    
    def commit(self):
        """Save pending changes."""
        if self._connection:
            self._connection.commit()
    
    def close(self):
        """Shut down the DB connection."""
        if self._connection:
            self._connection.close()
            self._connection = None
    
    def _run_migrations(self, cursor):
        """Add missing columns to existing databases (backward compat)."""
        # Check what columns already exist in notes
        cursor.execute("PRAGMA table_info(notes)")
        existing_columns = {row[1] for row in cursor.fetchall()}
        
        # Columns that may be missing from older versions
        notes_migrations = [
            ("note_type", "TEXT DEFAULT 'text'"),
            ("thumbnail_path", "TEXT"),
            ("original_file_path", "TEXT"),
        ]
        
        for column_name, column_def in notes_migrations:
            if column_name not in existing_columns:
                try:
                    cursor.execute(f"ALTER TABLE notes ADD COLUMN {column_name} {column_def}")
                    print(f"  ✓ Added column to notes: {column_name}")
                except Exception as e:
                    pass  # already exists, ignore
        
        # Same thing for revision_sessions
        cursor.execute("PRAGMA table_info(revision_sessions)")
        revision_columns = {row[1] for row in cursor.fetchall()}
        
        revision_migrations = [
            ("notes_json", "TEXT"),
            ("time_on_notes", "INTEGER DEFAULT 0"),
            ("time_on_summaries", "INTEGER DEFAULT 0"),
            ("time_on_quizzes", "INTEGER DEFAULT 0"),
            ("time_on_flashcards", "INTEGER DEFAULT 0"),
            ("quiz_accuracy", "REAL DEFAULT 0.0"),
            ("avg_quiz_time", "REAL DEFAULT 0.0"),
            ("flashcard_improvement", "REAL DEFAULT 0.0"),
            ("total_questions", "INTEGER DEFAULT 0"),
            ("correct_answers", "INTEGER DEFAULT 0"),
        ]
        
        for column_name, column_def in revision_migrations:
            if column_name not in revision_columns:
                try:
                    cursor.execute(f"ALTER TABLE revision_sessions ADD COLUMN {column_name} {column_def}")
                    print(f"  ✓ Added column to revision_sessions: {column_name}")
                except Exception as e:
                    pass
        




# Shortcut to grab the DB instance
def get_db() -> DatabaseManager:
    """Get the singleton instance."""
    return DatabaseManager()
