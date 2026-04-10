"""
StudyScan — main entry point.
"""

import sys
from pathlib import Path

# Make sure imports resolve from project root
sys.path.insert(0, str(Path(__file__).parent))

# DB must be available before anything else
from src.database.db_manager import DatabaseManager

def main():
    """Boot up the app: init DB, set up files, launch UI."""
    print("=" * 50)
    print("  StudyScan - Your Intelligent Study Companion")
    print("=" * 50)
    print()
    
    # Set up database (creates tables on first run)
    print("Initializing database...")
    db = DatabaseManager()
    
    # Create attachment/thumbnail directories if missing
    print("Setting up file storage...")
    from src.utils.file_manager import FileManager
    fm = FileManager()
    
    # Launch the GUI
    print("Starting application...")
    print()
    
    from src.app import run_app
    run_app()


if __name__ == "__main__":
    main()
