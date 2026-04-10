"""
Main app window — sets up the shell (sidebar, topbar, content area)
and handles screen switching.
"""

import customtkinter as ctk
from typing import Optional

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
from config import (
    Colors, Fonts, APP_NAME, 
    WINDOW_WIDTH, WINDOW_HEIGHT, 
    MIN_WINDOW_WIDTH, MIN_WINDOW_HEIGHT
)
from src.ui.components.top_bar import TopBar
from src.ui.components.side_navigation import SideNavigation
from src.ui.screens.dashboard import DashboardScreen
from src.ui.screens.subjects import SubjectsScreen
from src.ui.screens.progress import ProgressScreen
from src.ui.screens.settings import SettingsScreen
from src.ui.screens.library import LibraryScreen
from src.ui.screens.quizzes import QuizzesScreen
from src.ui.screens.flashcards import FlashcardsScreen
from src.ui.screens.revision import RevisionScreen
from src.ui.screens.insights import InsightsScreen
from src.ui.screens.help import HelpScreen
from src.database.models import NoteModel, SubjectModel


class StudyScanApp(ctk.CTk):
    """Root window with sidebar nav and swappable content area."""
    
    def __init__(self):
        super().__init__()
        
        # Basic window setup
        self.title(APP_NAME)
        self.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
        self.minsize(MIN_WINDOW_WIDTH, MIN_WINDOW_HEIGHT)
        
        # App icon + Windows taskbar ID so it groups correctly
        icon_path = Path(__file__).parent / "media" / "StudyScan_Logo.ico"
        if icon_path.exists():
            # Without this, Windows shows the Python icon in taskbar
            try:
                import ctypes
                ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID('studyscan.app')
            except:
                pass
            self.iconbitmap(str(icon_path))
        
        # Restore the user's last-used theme
        saved_theme = "dark"
        try:
            from config import DATA_DIR, set_theme
            theme_file = DATA_DIR / "theme.txt"
            if theme_file.exists():
                saved_theme = theme_file.read_text().strip()
        except:
            pass
        
        # Apply theme to CustomTkinter
        ctk.set_appearance_mode(saved_theme)
        ctk.set_default_color_theme("blue")
        
        # Update our Colors class with the right palette
        from config import set_theme
        set_theme(saved_theme)
        
        # Window bg color
        self.configure(fg_color=Colors.BG_PRIMARY)
        
        # All screens are pre-created and shown/hidden on navigate
        self.screens: dict = {}
        self.current_screen: Optional[str] = None
        
        # Build the shell
        self._create_layout()
        
        # Start on dashboard
        self.navigate_to("dashboard")
        
        # Show note/subject counts in sidebar
        self._refresh_sidebar_stats()
    
    def _create_layout(self):
        """Build topbar, sidebar, and content area."""
        
        # Grid: row 0 = topbar (fixed), row 1 = content (stretches)
        # Col 0 = sidebar (fixed), col 1 = content (stretches)
        self.grid_rowconfigure(0, weight=0)
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=0)
        self.grid_columnconfigure(1, weight=1)
        
        # Top bar (search + new note button)
        self.top_bar = TopBar(
            self,
            on_new_note=self._on_new_note,
            on_search=self._on_search
        )
        self.top_bar.grid(row=0, column=0, columnspan=2, sticky="nsew")
        
        # Sidebar navigation
        self.sidebar = SideNavigation(
            self,
            on_navigate=self.navigate_to
        )
        self.sidebar.grid(row=1, column=0, sticky="nsew")
        
        # Main content area where screens are shown
        self.content_area = ctk.CTkFrame(
            self,
            fg_color=Colors.BG_PRIMARY,
            corner_radius=0
        )
        self.content_area.grid(row=1, column=1, sticky="nsew")
        
        # Pre-create all screens
        self._init_screens()
    
    def _init_screens(self):
        """Create all screen objects and hide them."""
        
        self.screens = {
            "dashboard": DashboardScreen(
                self.content_area,
                on_navigate=self.navigate_to,
                on_view_note=self._on_view_note,
                on_new_note=self._on_new_note
            ),
            "library": LibraryScreen(
                self.content_area,
                on_refresh_sidebar=self._refresh_sidebar_stats
            ),
            "subjects": SubjectsScreen(
                self.content_area,
                on_refresh_sidebar=self._refresh_sidebar_stats
            ),
            "quizzes": QuizzesScreen(self.content_area),
            "flashcards": FlashcardsScreen(self.content_area),
            "revision": RevisionScreen(self.content_area, on_navigate=self.navigate_to),
            "progress": ProgressScreen(self.content_area),
            "insights": InsightsScreen(self.content_area),
            "help": HelpScreen(self.content_area),
            "settings": SettingsScreen(self.content_area),
        }
        
        # Everything starts hidden
        for screen in self.screens.values():
            screen.pack_forget()
    
    def navigate_to(self, screen_id: str):
        """Switch to a different screen."""
        
        if screen_id == "notes":
            screen_id = "library"
            
        if screen_id not in self.screens:
            print(f"Unknown screen: {screen_id}")
            return
        
        # Swap screens
        if self.current_screen and self.current_screen in self.screens:
            self.screens[self.current_screen].pack_forget()
        

        self.current_screen = screen_id
        self.screens[screen_id].pack(fill="both", expand=True)
        
        # Highlight active nav button
        self.sidebar.set_active(screen_id)
        
        # Let the screen reload its data
        self._refresh_screen(screen_id)
    
    def _refresh_screen(self, screen_id: str):
        """Call the screen's refresh method if it has one."""
        screen = self.screens.get(screen_id)
        
        if hasattr(screen, 'refresh_data'):
            screen.refresh_data()
        elif hasattr(screen, 'refresh'):
            screen.refresh()
        elif hasattr(screen, 'refresh_notes'):
            screen.refresh_notes()
        elif hasattr(screen, 'refresh_subjects'):
            screen.refresh_subjects()
        elif hasattr(screen, 'refresh_stats'):
            screen.refresh_stats()
    
    def _refresh_sidebar_stats(self):
        """Update note/subject counts in the sidebar."""
        notes_count = NoteModel.get_count()
        subjects_count = SubjectModel.get_count()
        self.sidebar.update_stats(notes_count, subjects_count)
        
        # Dashboard shows these counts too
        if self.current_screen == "dashboard":
            self.screens["dashboard"].refresh_data()
        
        # Library needs updated subject filter list
        if "library" in self.screens:
            self.screens["library"].update_filters()
    
    def _on_new_note(self):
        """New note button pressed — jump to library and open upload dialog."""
        self.navigate_to("library")
        self.screens["library"]._show_upload_dialog()
    
    def _on_search(self, query: str):
        """Search from topbar — redirect to library with the query."""
        self.navigate_to("library")
        library_screen = self.screens["library"]
        library_screen.search_entry.delete(0, "end")
        library_screen.search_entry.insert(0, query)
        library_screen._on_search()
    
    def _on_view_note(self, note_id: int):
        """Open a specific note in the viewer."""
        self.navigate_to("library")
        self.screens["library"]._show_note_viewer(note_id)

    def reload_ui(self):
        """Tear down and rebuild the whole UI (used after theme change or data import)."""
        current_screen_id = self.current_screen
        
        # Destroy everything
        if hasattr(self, 'top_bar'):
            self.top_bar.destroy()
        if hasattr(self, 'sidebar'):
            self.sidebar.destroy()
        if hasattr(self, 'content_area'):
            self.content_area.destroy()
            
        # Rebuild from scratch
        self.configure(fg_color=Colors.BG_PRIMARY)
        self._create_layout()
        
        # Go back to where we were
        if current_screen_id:
            self.navigate_to(current_screen_id)
        else:
            self.navigate_to("dashboard")
        
        # Flush pending UI changes
        self.update()


def run_app():
    """Create the app window and start the event loop."""
    app = StudyScanApp()
    app.mainloop()


if __name__ == "__main__":
    run_app()
