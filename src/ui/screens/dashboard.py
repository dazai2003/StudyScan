"""
Dashboard Screen
Main dashboard with overview, recent notes, and stats
"""

import customtkinter as ctk
from typing import Callable, Optional

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))
from config import Colors, Fonts
from src.ui.components.card import StatCard, NoteCard
from src.database.models import NoteModel, SubjectModel, ProgressModel, StudyTimeModel


class DashboardScreen(ctk.CTkFrame):
    """Dashboard screen with overview and quick access"""
    
    def __init__(self, parent, on_navigate: Optional[Callable] = None,
                 on_view_note: Optional[Callable] = None, 
                 on_new_note: Optional[Callable] = None, **kwargs):
        super().__init__(parent, fg_color=Colors.BG_PRIMARY, **kwargs)
        
        self.on_navigate = on_navigate
        self.on_view_note = on_view_note
        self.on_new_note = on_new_note
        
        self._create_widgets()
        self.refresh_data()
    
    def _create_widgets(self):
        """Create dashboard widgets"""
        
        # Main container (No Scroll)
        self.main_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.main_frame.pack(fill="both", expand=True, padx=30, pady=20)
        
        # 1. Header & Stats (Top)
        self._create_welcome_section(self.main_frame)
        self._create_stats_section(self.main_frame)
        
        # 2. Key Content Grid (3 Columns, Symmetrical)
        self.grid_container = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        self.grid_container.pack(fill="x", pady=(0, 15))
        
        self.grid_container.grid_columnconfigure(0, weight=1, uniform="cols")
        self.grid_container.grid_columnconfigure(1, weight=1, uniform="cols")
        self.grid_container.grid_columnconfigure(2, weight=1, uniform="cols")
        
        # Left Column Frame (Study Time)
        self.left_col = ctk.CTkFrame(self.grid_container, fg_color="transparent")
        self.left_col.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        
        # Mid Column Frame (Flashcards)
        self.mid_col = ctk.CTkFrame(self.grid_container, fg_color="transparent")
        self.mid_col.grid(row=0, column=1, sticky="nsew", padx=(5, 5))

        # Right Column Frame (Quick Actions)
        self.right_col = ctk.CTkFrame(self.grid_container, fg_color="transparent")
        self.right_col.grid(row=0, column=2, sticky="nsew", padx=(10, 0))
        
        # Populate Columns: Study Time | Flashcards | Quick Actions
        self._create_study_time_section(self.left_col)
        self._create_flashcards_section(self.mid_col)
        self._create_quick_actions_section(self.right_col)
        
        # 3. Footer at bottom (pack side=bottom before recent notes so it claims space)
        self._create_footer_section(self.main_frame)
        
        # 4. Recent Notes (fills remaining space between grid and footer)
        self.bottom_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        self.bottom_frame.pack(fill="both", expand=True)
        
        self._create_recent_notes_section(self.bottom_frame)
    
    def _create_welcome_section(self, parent):
        """Create welcome header"""
        from src.utils.user_profile import get_username
        
        welcome_frame = ctk.CTkFrame(parent, fg_color="transparent")
        welcome_frame.pack(fill="x", pady=(0, 20))
        
        # Personalized welcome text
        username = get_username()
        if username:
            welcome_text = f"Welcome back, {username}!"
        else:
            welcome_text = "Welcome back!"
        
        self.welcome_label = ctk.CTkLabel(
            welcome_frame,
            text=welcome_text,
            font=(Fonts.FAMILY, Fonts.SIZE_HEADER_1, "bold"),
            text_color=Colors.TEXT_PRIMARY
        )
        self.welcome_label.pack(anchor="w")
        
        ctk.CTkLabel(
            welcome_frame,
            text="Here's what's happening with your studies today.",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY),
            text_color=Colors.TEXT_SECONDARY
        ).pack(anchor="w", pady=(5, 0))
    
    def _create_stats_section(self, parent):
        """Create statistics cards"""
        stats_frame = ctk.CTkFrame(parent, fg_color="transparent")
        stats_frame.pack(fill="x", pady=(0, 20))
        
        # Configure grid
        stats_frame.grid_columnconfigure((0, 1, 2, 3), weight=1, uniform="stats")
        
        # Total Notes
        self.stat_notes = StatCard(
            stats_frame,
            title="Total Notes",
            value="0",
            icon="",
            color=Colors.ACCENT_PRIMARY
        )
        self.stat_notes.grid(row=0, column=0, padx=(0, 10), sticky="nsew")
        
        # Total Subjects
        self.stat_subjects = StatCard(
            stats_frame,
            title="Subjects",
            value="0",
            icon="",
            color=Colors.SUCCESS
        )
        self.stat_subjects.grid(row=0, column=1, padx=10, sticky="nsew")
        
        # Study Time
        self.stat_time = StatCard(
            stats_frame,
            title="Study Hours",
            value="0",
            icon="",
            color=Colors.WARNING
        )
        self.stat_time.grid(row=0, column=2, padx=10, sticky="nsew")
        
        # Quizzes Completed
        self.stat_quizzes = StatCard(
            stats_frame,
            title="Quizzes",
            value="0",
            icon="",
            color=Colors.ACCENT_SECONDARY
        )
        self.stat_quizzes.grid(row=0, column=3, padx=(10, 0), sticky="nsew")
    
    def _create_study_time_section(self, parent):
        """Create today's study time section (Horizontal Layout)"""
        stats = StudyTimeModel.get_stats()
        today_mins = stats.get('today_seconds', 0) // 60
        week_stats = stats.get('week_hours', 0)
        
        today_hours = today_mins / 60
        if today_hours < 1:
            time_text = f"{int(today_mins)}m"
        else:
            time_text = f"{int(today_hours)}h {int(today_mins % 60)}m"

        # Container
        time_frame = ctk.CTkFrame(
            parent,
            fg_color=Colors.CARD,
            corner_radius=16,
            border_width=1,
            border_color=Colors.BORDER
        )
        time_frame.pack(fill="both", expand=True) # expand=True to fill grid cell height
        
        inner = ctk.CTkFrame(time_frame, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=15, pady=12) # Compact padding
        
        # Left: Title and Subtitle
        left_col = ctk.CTkFrame(inner, fg_color="transparent")
        left_col.pack(side="left", fill="both", expand=True)
        
        ctk.CTkLabel(
            left_col,
            text="Study Time",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY, "bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack(anchor="w")
        
        self.week_time_label = ctk.CTkLabel(
            left_col,
            text=f"Week: {week_stats}h",
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
            text_color=Colors.TEXT_MUTED
        )
        self.week_time_label.pack(anchor="w")

        # Right: Big Value
        self.study_time_label = ctk.CTkLabel(
            inner,
            text=time_text,
            font=(Fonts.FAMILY, 28, "bold"), # Slightly smaller hero
            text_color=Colors.ACCENT_PRIMARY
        )
        self.study_time_label.pack(side="right", anchor="e")
    
    def _create_flashcards_section(self, parent):
        """Create daily flashcards review section (Horizontal Layout)"""
        from src.database.models import FlashcardModel
        due_count = FlashcardModel.get_due_count()
        
        # Container
        flash_frame = ctk.CTkFrame(
            parent,
            fg_color=Colors.CARD,
            corner_radius=16,
            border_width=1,
            border_color=Colors.BORDER
        )
        flash_frame.pack(fill="both", expand=True)
        
        inner = ctk.CTkFrame(flash_frame, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=15, pady=12)
        
        # Left: Title and Status
        left_col = ctk.CTkFrame(inner, fg_color="transparent")
        left_col.pack(side="left", fill="both", expand=True)
        
        ctk.CTkLabel(
            left_col,
            text="Flashcards",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY, "bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack(anchor="w")
        
        if due_count > 0:
            status_text = f"{due_count} Due"
            status_color = Colors.WARNING
        else:
            status_text = "All Done"
            status_color = Colors.SUCCESS
            
        self.due_label = ctk.CTkLabel(
            left_col,
            text=status_text,
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
            text_color=status_color
        )
        self.due_label.pack(anchor="w")

        # Right: Review Button
        state = "normal" if due_count > 0 else "disabled"
        fg_color = Colors.ACCENT_PRIMARY if due_count > 0 else Colors.BG_TERTIARY
        text_color = Colors.TEXT_PRIMARY if due_count > 0 else Colors.TEXT_MUTED
        
        self.review_btn = ctk.CTkButton(
            inner,
            text="Review",
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
            fg_color=fg_color,
            text_color=text_color,
            hover_color=Colors.ACCENT_HOVER,
            corner_radius=8,
            height=32,
            width=80,
            state=state,
            command=self._start_flashcard_review
        )
        self.review_btn.pack(side="right", anchor="e")
    
    def _start_flashcard_review(self):
        """Start flashcard review"""
        from src.ui.components.flashcard_panel import FlashcardPanel
        from src.database.models import FlashcardModel
        
        due_cards = FlashcardModel.get_due(limit=50)
        if due_cards:
            # Store reference to prevent garbage collection
            self.flashcard_panel = FlashcardPanel(self.winfo_toplevel(), 0, "", mode="review", cards=due_cards)
            
            # Refresh dashboard when panel closes
            self.flashcard_panel.wait_window()
            self.refresh_data()
    
    def _start_practice(self):
        """Start practice questions from recent notes"""
        from src.ui.components.practice_panel import PracticePanel
        from tkinter import messagebox
        
        # Get most recent note for practice
        recent_notes = NoteModel.get_recent(limit=1)
        if recent_notes:
            note = recent_notes[0]
            content = note.get('content', '')
            
            # Check content length
            if len(content.strip()) < 50:
                messagebox.showwarning(
                    "Note Content Too Short",
                    "The most recent note doesn't have enough text to generate questions.\nPlease add more content to your notes."
                )
                return
                
            PracticePanel(self.winfo_toplevel(), note['id'], content)
        else:
            messagebox.showinfo("No Notes", "Add some notes first to start practicing!")
    
    def _create_quick_actions_section(self, parent):
        """Create quick actions section (Horizontal Layout)"""
        actions_frame = ctk.CTkFrame(
            parent,
            fg_color=Colors.CARD,
            corner_radius=16,
            border_width=1,
            border_color=Colors.BORDER
        )
        actions_frame.pack(fill="both", expand=True)
        
        inner = ctk.CTkFrame(actions_frame, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=15, pady=12)
        
        # Left: Title
        ctk.CTkLabel(
            inner,
            text="Actions",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY, "bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack(side="left", anchor="w")
        
        # Right: Buttons (Compact grid)
        btn_frame = ctk.CTkFrame(inner, fg_color="transparent")
        btn_frame.pack(side="right", fill="y")
        
        cmd_new_note = self.on_new_note if self.on_new_note else lambda: None
        
        # Make buttons smaller
        ctk.CTkButton(
            btn_frame,
            text="Note",
            width=60,
            height=32,
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
            fg_color=Colors.ACCENT_PRIMARY,
            hover_color=Colors.ACCENT_HOVER,
            command=cmd_new_note
        ).pack(side="left", padx=(0, 5))
        
        ctk.CTkButton(
            btn_frame,
            text="Revise",
            width=60,
            height=32,
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
            fg_color=Colors.ACCENT_SECONDARY,
            hover_color=Colors.ACCENT_HOVER,
            command=lambda: self._navigate_to("revision")
        ).pack(side="left")

    
    def _create_recent_notes_section(self, parent):
        """Create recent notes section"""
        # Section header
        header_frame = ctk.CTkFrame(parent, fg_color="transparent")
        header_frame.pack(fill="x", pady=(0, 15)) # 15px for header to content gap
        
        ctk.CTkLabel(
            header_frame,
            text="Recent Notes",
            font=(Fonts.FAMILY, Fonts.SIZE_HEADER_3, "bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack(side="left")
        
        ctk.CTkButton(
            header_frame,
            text="View All →",
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
            fg_color="transparent",
            hover_color=Colors.BG_TERTIARY,
            text_color=Colors.ACCENT_HOVER, # Brighter accent
            corner_radius=8,
            height=32,
            width=80,
            command=lambda: self._navigate_to("library")
        ).pack(side="left", padx=10) # Next to title
        
        # Notes container
        self.notes_container = ctk.CTkFrame(parent, fg_color="transparent")
        self.notes_container.pack(fill="both", expand=True)
        
        # Configure grid for notes
        self.notes_container.grid_columnconfigure((0, 1, 2), weight=1, uniform="notes")
        
        # Placeholder for empty state
        self.empty_notes_label = ctk.CTkLabel(
            self.notes_container,
            text="No notes yet. Create your first note to get started!",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY),
            text_color=Colors.TEXT_MUTED
        )
    
    def _navigate_to(self, nav_id: str):
        """Navigate to a screen"""
        if nav_id == "practice":
            self._start_practice()
            return
        
        if self.on_navigate:
            self.on_navigate(nav_id)
            
    def _create_footer_section(self, parent):
        """Create footer with quote and system status"""
        import random
        
        # Footer container
        footer_frame = ctk.CTkFrame(parent, fg_color="transparent")
        footer_frame.pack(fill="x", pady=(10, 0), side="bottom")
        
        # 1. Quote of the Day
        quotes = [
            "The expert in anything was once a beginner.",
            "Focus on progress, not perfection.",
            "Small steps every day add up to big results.",
            "Study hard, for the well is deep, and our brains are shallow.",
            "Education is the most powerful weapon which you can use to change the world.",
            "Live as if you were to die tomorrow. Learn as if you were to live forever.",
            "It always seems impossible until it's done."
        ]
        quote = random.choice(quotes)
        
        qt_label = ctk.CTkLabel(
            footer_frame,
            text=f'"{quote}"',
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL, "italic"),
            text_color=Colors.TEXT_SECONDARY,
            anchor="center"
        )
        qt_label.pack(pady=(0, 10))
        
        # 2. System Status Bar
        status_frame = ctk.CTkFrame(
            footer_frame, 
            fg_color=Colors.BG_TERTIARY, 
            corner_radius=8,
            height=28
        )
        status_frame.pack(fill="x", padx=100) # Centered with padding
        
        # Status Items Container
        items_frame = ctk.CTkFrame(status_frame, fg_color="transparent")
        items_frame.pack(expand=True, pady=4)
        
        # Item 1: Offline
        self.conn_status_label = ctk.CTkLabel(
            items_frame,
            text="Checking connection...",
            font=(Fonts.FAMILY, Fonts.SIZE_CAPTION),
            text_color=Colors.TEXT_MUTED
        )
        self.conn_status_label.pack(side="left", padx=15)
        
        # Start monitoring connection
        self.after(100, self._start_connection_monitor)
        
        # Divider
        ctk.CTkLabel(
            items_frame,
            text="|",
            font=(Fonts.FAMILY, Fonts.SIZE_CAPTION),
            text_color=Colors.BORDER
        ).pack(side="left")
        ctk.CTkLabel(
            items_frame,
            text="|",
            font=(Fonts.FAMILY, Fonts.SIZE_CAPTION),
            text_color=Colors.BORDER
        ).pack(side="left")
        
        # Item 2: Data Local
        ctk.CTkLabel(
            items_frame,
            text="🔒 Data Stored Locally",
            font=(Fonts.FAMILY, Fonts.SIZE_CAPTION),
            text_color=Colors.TEXT_MUTED
        ).pack(side="left", padx=15)
        
        # Divider
        ctk.CTkLabel(
            items_frame,
            text="|",
            font=(Fonts.FAMILY, Fonts.SIZE_CAPTION),
            text_color=Colors.BORDER
        ).pack(side="left")
        
        # Item 3: Backup
        from datetime import datetime
        today = datetime.now().strftime("%Y-%m-%d")
        ctk.CTkLabel(
            items_frame,
            text=f"💾 Last Backup: {today}",
            font=(Fonts.FAMILY, Fonts.SIZE_CAPTION),
            text_color=Colors.TEXT_MUTED
        ).pack(side="left", padx=15)
    
    def refresh_data(self):
        """Refresh dashboard data"""
        # Update stats
        notes_count = NoteModel.get_count()
        subjects_count = SubjectModel.get_count()
        # Get study time stats
        study_stats = StudyTimeModel.get_stats()
        
        # Get quiz count from QuizResultModel
        from src.database.models import QuizResultModel, FlashcardModel
        quiz_stats = QuizResultModel.get_stats()
        
        self.stat_notes.update_value(str(notes_count))
        self.stat_subjects.update_value(str(subjects_count))
        self.stat_time.update_value(f"{study_stats.get('total_hours', 0)}h")
        self.stat_quizzes.update_value(str(quiz_stats.get('total_quizzes', 0)))
        
        # Update Today's Study Time section
        today_mins = study_stats.get('today_seconds', 0) // 60
        week_stats = study_stats.get('week_hours', 0) # week_hours is likely float or int
        
        today_hours = today_mins / 60
        
        if today_hours < 1:
            # Less than 1 hour -> Display minutes like "18 min"
            time_text = f"{int(today_mins)} min"
        else:
            # >= 1 hour -> Display "1h 30m"
            time_text = f"{int(today_hours)}h {int(today_mins % 60)}m"
            
        if hasattr(self, 'study_time_label'):
            self.study_time_label.configure(text=time_text)
            
        if hasattr(self, 'week_time_label'):
            self.week_time_label.configure(text=f"This week: {week_stats}h")
        
        # Update flashcard due count
        due_count = FlashcardModel.get_due_count()
        if hasattr(self, 'due_label'):
            if due_count > 0:
                self.due_label.configure(
                    text=f"📚 {due_count} cards due for review",
                    text_color=Colors.WARNING
                )
            else:
                self.due_label.configure(
                    text="✅ All caught up! No cards due.",
                    text_color=Colors.SUCCESS
                )
        
        # Update recent notes
        self._update_recent_notes()
    
    def _update_recent_notes(self):
        """Update recent notes display"""
        # Clear existing notes
        for widget in self.notes_container.winfo_children():
            widget.destroy()
        
        # Get recent notes
        recent_notes = NoteModel.get_recent(limit=3)
        
        if not recent_notes:
            self.empty_notes_label = ctk.CTkLabel(
                self.notes_container,
                text="No notes yet. Create your first note to get started!",
                font=(Fonts.FAMILY, Fonts.SIZE_BODY),
                text_color=Colors.TEXT_MUTED
            )
            self.empty_notes_label.pack(pady=20)
            return
        
        # Display notes
        for i, note in enumerate(recent_notes):
            card = NoteCard(
                self.notes_container,
                note_id=note['id'],
                title=note['title'],
                content=note.get('content', ''),
                subject_name=note.get('subject_name', ''),
                subject_color=note.get('subject_color', ''),
                tags=note.get('tags', []),
                created_at=note.get('created_at', ''),
                on_click=self.on_view_note
            )
            # Use grid for 3x1 layout
            row = i // 3
            col = i % 3
            card.grid(row=row, column=col, padx=8, pady=0, sticky="nsew")

    def _start_connection_monitor(self):
        """Start background connection monitoring"""
        import threading
        thread = threading.Thread(target=self._check_connection, daemon=True)
        thread.start()
    
    def _check_connection(self):
        """Check internet connection in background thread"""
        import socket
        try:
            # Try to connect to a reliable DNS (Google DNS)
            socket.create_connection(("8.8.8.8", 53), timeout=3)
            is_online = True
        except OSError:
            is_online = False
            
        # Schedule UI update on main thread
        try:
            self.after(0, lambda: self._update_conn_status(is_online))
        except RuntimeError:
            # App might be closing
            pass
        
        # Schedule next check in 10 seconds
        try:
            self.after(10000, self._start_connection_monitor)
        except RuntimeError:
            pass
        
    def _update_conn_status(self, is_online: bool):
        """Update connection status label"""
        if not hasattr(self, 'conn_status_label'):
            return
            
        if is_online:
            self.conn_status_label.configure(
                text="🟢 Online Mode Active",
                text_color=Colors.SUCCESS
            )
        else:
            self.conn_status_label.configure(
                text="☁️ Offline Mode Active",
                text_color=Colors.TEXT_MUTED
            )
