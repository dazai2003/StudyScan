"""
Revision Screen - Enhanced 7-Phase Workflow
Structured revision sessions: Selection → Notes → Summaries → Quiz → Flashcards → Report
"""

import customtkinter as ctk
from typing import Callable, Optional, List, Dict
from pathlib import Path
import json
import random
import time

import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))
from config import Colors, Fonts
from src.database.models import (
    RevisionSessionModel, SubjectModel, FlashcardModel, 
    QuizModel, SummaryModel, NoteModel
)


class RevisionScreen(ctk.CTkFrame):
    """Enhanced Revision screen with 7-phase structured workflow"""
    
    PHASES = ["selection", "notes", "summaries", "quiz", "flashcards", "report"]
    
    def __init__(self, parent, on_navigate: Optional[Callable] = None, **kwargs):
        super().__init__(parent, fg_color=Colors.BG_PRIMARY, corner_radius=0, **kwargs)
        self.on_navigate = on_navigate
        
        # Session state
        self.session_id = None
        self.subject_id = None
        self.selected_notes = []  # List of note dicts
        self.current_phase = "selection"
        self.current_note_index = 0
        
        # Time tracking
        self.phase_start_time = None
        self.time_on_notes = 0
        self.time_on_summaries = 0
        self.time_on_quizzes = 0
        self.time_on_flashcards = 0
        
        # Quiz state
        self.quiz_questions = []
        self.current_question_index = 0
        self.quiz_answers = []
        self.question_start_time = None
        self.question_times = []
        
        # Flashcard state
        self.flashcards = []
        self.current_flashcard_index = 0
        self.flashcard_ratings = []
        self.card_flipped = False
        
        self._create_ui()
        self._show_selection_phase()
    
    def _create_ui(self):
        """Create the main UI structure"""
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        
        # Header with phase indicator
        self._create_header()
        
        # Content container
        self.content_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.content_frame.grid(row=1, column=0, sticky="nsew", padx=40, pady=20)
        self.content_frame.grid_columnconfigure(0, weight=1)
        self.content_frame.grid_rowconfigure(0, weight=1)
    
    def _create_header(self):
        """Create the header with phase indicator"""
        header = ctk.CTkFrame(self, fg_color="transparent", height=80)
        header.grid(row=0, column=0, sticky="ew", padx=40, pady=(20, 0))
        header.grid_columnconfigure(0, weight=1)
        
        # Title row
        title_row = ctk.CTkFrame(header, fg_color="transparent")
        title_row.grid(row=0, column=0, sticky="ew")
        
        ctk.CTkLabel(
            title_row,
            text="Revision Session",
            font=ctk.CTkFont(family=Fonts.FAMILY, size=24, weight="bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack(side="left")
        
        # Phase indicator
        self.phase_frame = ctk.CTkFrame(header, fg_color="transparent")
        self.phase_frame.grid(row=1, column=0, sticky="w", pady=(10, 0))
        
        self._update_phase_indicator()
    
    def _update_phase_indicator(self):
        """Update the phase progress indicator"""
        for widget in self.phase_frame.winfo_children():
            widget.destroy()
        
        phase_labels = ["📚 Select", "📄 Notes", "📝 Summaries", "❓ Quiz", "🃏 Cards", "📊 Report"]
        
        for i, (phase, label) in enumerate(zip(self.PHASES, phase_labels)):
            is_current = phase == self.current_phase
            is_past = self.PHASES.index(phase) < self.PHASES.index(self.current_phase)
            
            if is_current:
                color = Colors.ACCENT_PRIMARY
                text = f"● {label}"
            elif is_past:
                color = Colors.SUCCESS
                text = f"✓ {label}"
            else:
                color = Colors.TEXT_MUTED
                text = f"○ {label}"
            
            ctk.CTkLabel(
                self.phase_frame,
                text=text,
                font=ctk.CTkFont(family=Fonts.FAMILY, size=11),
                text_color=color
            ).pack(side="left", padx=8)
    
    def _clear_content(self):
        """Clear the content frame"""
        for widget in self.content_frame.winfo_children():
            widget.destroy()
    
    def _start_phase_timer(self):
        """Start timing the current phase"""
        self.phase_start_time = time.time()
    
    def _end_phase_timer(self):
        """End timing and record the duration"""
        if self.phase_start_time:
            duration = int(time.time() - self.phase_start_time)
            if self.current_phase == "notes":
                self.time_on_notes += duration
            elif self.current_phase == "summaries":
                self.time_on_summaries += duration
            elif self.current_phase == "quiz":
                self.time_on_quizzes += duration
            elif self.current_phase == "flashcards":
                self.time_on_flashcards += duration
            self.phase_start_time = None
    
    # ==================== PHASE 1: SELECTION ====================
    
    def _show_selection_phase(self):
        """Phase 1: Subject and Note Selection"""
        self._clear_content()
        self.current_phase = "selection"
        self._update_phase_indicator()
        
        # Full-width container (not centered, uses full space)
        container = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        container.pack(fill="both", expand=True)
        container.grid_columnconfigure(0, weight=1)
        container.grid_rowconfigure(2, weight=1)  # Notes section expands
        
        # Header
        header = ctk.CTkFrame(container, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", pady=(0, 20))
        
        ctk.CTkLabel(
            header,
            text="Start Your Revision Session",
            font=ctk.CTkFont(family=Fonts.FAMILY, size=20, weight="bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack(anchor="w")
        
        ctk.CTkLabel(
            header,
            text="Select a subject and notes to begin structured revision",
            font=ctk.CTkFont(family=Fonts.FAMILY, size=13),
            text_color=Colors.TEXT_SECONDARY
        ).pack(anchor="w", pady=(5, 0))
        
        # Subject selection card
        subject_card = ctk.CTkFrame(container, fg_color=Colors.CARD, corner_radius=12)
        subject_card.grid(row=1, column=0, sticky="ew", pady=(0, 15))
        
        subject_inner = ctk.CTkFrame(subject_card, fg_color="transparent")
        subject_inner.pack(fill="x", padx=20, pady=15)
        
        ctk.CTkLabel(
            subject_inner,
            text="📚 Select Subject",
            font=ctk.CTkFont(family=Fonts.FAMILY, size=14, weight="bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack(side="left")
        
        # Get subjects
        subjects = SubjectModel.get_all()
        subject_options = ["All Subjects"] + [f"{s['icon']} {s['name']}" for s in subjects]
        self.subject_ids = [None] + [s['id'] for s in subjects]
        self.subjects_data = subjects  # Store for lookup
        
        self.subject_dropdown = ctk.CTkOptionMenu(
            subject_inner,
            values=subject_options,
            font=ctk.CTkFont(family=Fonts.FAMILY, size=13),
            fg_color=Colors.BG_SECONDARY,
            button_color=Colors.ACCENT_PRIMARY,
            button_hover_color=Colors.ACCENT_HOVER,
            dropdown_fg_color=Colors.CARD,
            width=300,
            command=self._on_subject_change
        )
        self.subject_dropdown.pack(side="right")
        
        # Notes selection card (expands to fill space)
        notes_card = ctk.CTkFrame(container, fg_color=Colors.CARD, corner_radius=12)
        notes_card.grid(row=2, column=0, sticky="nsew", pady=(0, 15))
        notes_card.grid_columnconfigure(0, weight=1)
        notes_card.grid_rowconfigure(1, weight=1)
        
        notes_header = ctk.CTkFrame(notes_card, fg_color="transparent")
        notes_header.grid(row=0, column=0, sticky="ew", padx=20, pady=(15, 10))
        
        ctk.CTkLabel(
            notes_header,
            text="📄 Select Notes to Revise",
            font=ctk.CTkFont(family=Fonts.FAMILY, size=14, weight="bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack(side="left")
        
        self.notes_count_label = ctk.CTkLabel(
            notes_header,
            text="",
            font=ctk.CTkFont(family=Fonts.FAMILY, size=12),
            text_color=Colors.TEXT_MUTED
        )
        self.notes_count_label.pack(side="right")
        
        # Scrollable notes list (takes remaining space)
        self.notes_scroll = ctk.CTkScrollableFrame(
            notes_card,
            fg_color="transparent"
        )
        self.notes_scroll.grid(row=1, column=0, sticky="nsew", padx=15, pady=(0, 15))
        
        self.note_checkboxes = {}
        self._load_notes_list()  # Load all notes initially
        
        # Bottom action bar
        action_bar = ctk.CTkFrame(container, fg_color="transparent")
        action_bar.grid(row=3, column=0, sticky="ew", pady=(10, 0))
        
        self.start_btn = ctk.CTkButton(
            action_bar,
            text="🚀 Start Revision",
            font=ctk.CTkFont(family=Fonts.FAMILY, size=15, weight="bold"),
            fg_color=Colors.ACCENT_PRIMARY,
            hover_color=Colors.ACCENT_HOVER,
            height=50,
            width=250,
            corner_radius=12,
            command=self._start_revision,
            state="disabled"
        )
        self.start_btn.pack(side="left")
        
        ctk.CTkButton(
            action_bar,
            text="📜 View Past Sessions",
            font=ctk.CTkFont(family=Fonts.FAMILY, size=13),
            fg_color="transparent",
            hover_color=Colors.BG_TERTIARY,
            text_color=Colors.TEXT_SECONDARY,
            height=50,
            command=self._show_history
        ).pack(side="left", padx=20)
    
    def _load_notes_list(self, subject_id=None):
        """Load notes based on subject filter"""
        for widget in self.notes_scroll.winfo_children():
            widget.destroy()
        self.note_checkboxes = {}
        
        # Get notes based on filter
        if subject_id is not None:
            notes = NoteModel.get_all(subject_id=subject_id, limit=100)
        else:
            notes = NoteModel.get_all(limit=100)
        
        # Update count label
        if hasattr(self, 'notes_count_label'):
            self.notes_count_label.configure(text=f"{len(notes)} notes available")
        
        if not notes:
            ctk.CTkLabel(
                self.notes_scroll,
                text="No notes found for this subject. Try selecting 'All Subjects' or add notes first.",
                font=ctk.CTkFont(family=Fonts.FAMILY, size=13),
                text_color=Colors.TEXT_MUTED,
                wraplength=500
            ).pack(pady=40)
            return
        
        # Create checkboxes for each note
        for note in notes:
            var = ctk.BooleanVar(value=False)
            
            note_frame = ctk.CTkFrame(self.notes_scroll, fg_color="transparent")
            note_frame.pack(fill="x", pady=4)
            
            cb = ctk.CTkCheckBox(
                note_frame,
                text="",
                font=ctk.CTkFont(family=Fonts.FAMILY, size=13),
                variable=var,
                text_color=Colors.TEXT_PRIMARY,
                fg_color=Colors.ACCENT_PRIMARY,
                hover_color=Colors.ACCENT_HOVER,
                width=24,
                command=self._on_note_selection_change
            )
            cb.pack(side="left")
            
            # Note title (full width)
            title = note.get('title', 'Untitled')
            ctk.CTkLabel(
                note_frame,
                text=title,
                font=ctk.CTkFont(family=Fonts.FAMILY, size=13),
                text_color=Colors.TEXT_PRIMARY,
                anchor="w"
            ).pack(side="left", padx=(10, 0), fill="x", expand=True)
            
            # Subject indicator if showing all
            if subject_id is None and note.get('subject_name'):
                ctk.CTkLabel(
                    note_frame,
                    text=note.get('subject_name', ''),
                    font=ctk.CTkFont(family=Fonts.FAMILY, size=11),
                    text_color=Colors.TEXT_MUTED
                ).pack(side="right", padx=10)
            
            self.note_checkboxes[note['id']] = (var, note)
    
    def _on_subject_change(self, value):
        """Handle subject dropdown change"""
        if value == "All Subjects":
            self.subject_id = None
            self._load_notes_list(None)
        else:
            # Find the matching subject
            for s in self.subjects_data:
                if f"{s['icon']} {s['name']}" == value:
                    self.subject_id = s['id']
                    self._load_notes_list(s['id'])
                    return
            # Fallback
            self.subject_id = None
            self._load_notes_list(None)
    
    def _on_note_selection_change(self):
        """Handle note checkbox change"""
        selected_count = sum(1 for var, _ in self.note_checkboxes.values() if var.get())
        if selected_count > 0:
            self.start_btn.configure(state="normal", text=f"🚀 Start Revision ({selected_count} notes)")
        else:
            self.start_btn.configure(state="disabled", text="🚀 Start Revision")
    
    def _start_revision(self):
        """Start the revision session"""
        # Get selected notes
        self.selected_notes = [note for var, note in self.note_checkboxes.values() if var.get()]
        
        if not self.selected_notes:
            return
        
        # Determine subject_id for session
        session_subject_id = self.subject_id
        
        # If no subject selected filter-wise (All Subjects), try to infer from notes
        if session_subject_id is None and self.selected_notes:
            # Check if all notes belong to the same subject
            first_subject = self.selected_notes[0].get('subject_id')
            if all(n.get('subject_id') == first_subject for n in self.selected_notes):
                session_subject_id = first_subject
        
        # Create session
        note_ids = [n['id'] for n in self.selected_notes]
        self.session_id = RevisionSessionModel.create(
            subject_id=session_subject_id,
            duration_planned=0,
            note_ids=note_ids
        )
        
        # Load all related content for selected notes
        self._load_revision_content()
        
        # Start with notes phase
        self.current_note_index = 0
        self._show_notes_phase()
    
    def _load_revision_content(self):
        """Load summaries, quizzes, flashcards for selected notes"""
        self.quiz_questions = []
        self.flashcards = []
        
        for note in self.selected_notes:
            note_id = note['id']
            
            # Load quizzes
            quizzes = QuizModel.get_by_note(note_id)
            for quiz in quizzes:
                try:
                    questions = json.loads(quiz.get('questions_json', '[]'))
                    for q in questions:
                        q['note_title'] = note['title']
                        q['note_id'] = note_id
                        self.quiz_questions.append(q)
                except:
                    pass
            
            # Load flashcards
            cards = FlashcardModel.get_by_note(note_id)
            for card in cards:
                card['note_title'] = note['title']
                self.flashcards.append(card)
        
        # Shuffle for variety
        random.shuffle(self.quiz_questions)
        random.shuffle(self.flashcards)
    
    # ==================== PHASE 2: NOTES ====================
    
    def _show_notes_phase(self):
        """Phase 2: View Original Notes"""
        self._end_phase_timer()
        self._clear_content()
        self.current_phase = "notes"
        self._update_phase_indicator()
        self._start_phase_timer()
        
        if self.current_note_index >= len(self.selected_notes):
            self._show_summaries_phase()
            return
        
        note = self.selected_notes[self.current_note_index]
        
        # Header
        header = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        header.pack(fill="x", pady=(0, 15))
        
        ctk.CTkLabel(
            header,
            text=f"Note {self.current_note_index + 1} of {len(self.selected_notes)}",
            font=ctk.CTkFont(family=Fonts.FAMILY, size=12),
            text_color=Colors.TEXT_MUTED
        ).pack(side="left")
        
        # Note card
        card = ctk.CTkFrame(self.content_frame, fg_color=Colors.CARD, corner_radius=12)
        card.pack(fill="both", expand=True, pady=10)
        
        # Note title
        ctk.CTkLabel(
            card,
            text=note.get('title', 'Untitled Note'),
            font=ctk.CTkFont(family=Fonts.FAMILY, size=18, weight="bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack(anchor="w", padx=25, pady=(20, 10))
        
        # Note content
        content_frame = ctk.CTkScrollableFrame(card, fg_color="transparent", height=350)
        content_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        content = note.get('content', 'No content available')
        ctk.CTkLabel(
            content_frame,
            text=content,
            font=ctk.CTkFont(family=Fonts.FAMILY, size=13),
            text_color=Colors.TEXT_SECONDARY,
            wraplength=700,
            justify="left"
        ).pack(anchor="w", padx=10)
        
        # Navigation buttons
        btn_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        btn_frame.pack(fill="x", pady=15)
        
        if self.current_note_index > 0:
            ctk.CTkButton(
                btn_frame,
                text="← Previous",
                font=ctk.CTkFont(family=Fonts.FAMILY, size=13),
                fg_color="transparent",
                hover_color=Colors.BG_TERTIARY,
                text_color=Colors.TEXT_SECONDARY,
                border_width=1,
                border_color=Colors.BORDER,
                width=120,
                command=self._prev_note
            ).pack(side="left")
        
        if self.current_note_index < len(self.selected_notes) - 1:
            ctk.CTkButton(
                btn_frame,
                text="Next Note →",
                font=ctk.CTkFont(family=Fonts.FAMILY, size=13, weight="bold"),
                fg_color=Colors.ACCENT_PRIMARY,
                hover_color=Colors.ACCENT_HOVER,
                width=140,
                command=self._next_note
            ).pack(side="right")
        else:
            ctk.CTkButton(
                btn_frame,
                text="Continue to Summaries →",
                font=ctk.CTkFont(family=Fonts.FAMILY, size=13, weight="bold"),
                fg_color=Colors.ACCENT_PRIMARY,
                hover_color=Colors.ACCENT_HOVER,
                width=180,
                command=self._show_summaries_phase
            ).pack(side="right")
    
    def _prev_note(self):
        self.current_note_index -= 1
        self._show_notes_phase()
    
    def _next_note(self):
        self.current_note_index += 1
        self._show_notes_phase()
    
    # ==================== PHASE 3: SUMMARIES ====================
    
    def _show_summaries_phase(self):
        """Phase 3: Summary Exploration"""
        self._end_phase_timer()
        self._clear_content()
        self.current_phase = "summaries"
        self._update_phase_indicator()
        self._start_phase_timer()
        
        # Load summaries for first note
        self.current_note_index = 0
        self._display_summary_view()
    
    def _display_summary_view(self):
        """Display summaries for current note"""
        self._clear_content()
        
        if self.current_note_index >= len(self.selected_notes):
            self._show_quiz_phase()
            return
        
        note = self.selected_notes[self.current_note_index]
        summaries = SummaryModel.get_by_note(note['id'])
        
        # Header
        header = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        header.pack(fill="x", pady=(0, 15))
        
        ctk.CTkLabel(
            header,
            text=f"📝 Summaries for: {note['title'][:40]}",
            font=ctk.CTkFont(family=Fonts.FAMILY, size=16, weight="bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack(side="left")
        
        ctk.CTkLabel(
            header,
            text=f"Note {self.current_note_index + 1} of {len(self.selected_notes)}",
            font=ctk.CTkFont(family=Fonts.FAMILY, size=12),
            text_color=Colors.TEXT_MUTED
        ).pack(side="right")
        
        # Summary tabs
        tab_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        tab_frame.pack(fill="x", pady=10)
        
        self.summary_types = ["bullet", "key_points", "paragraph"]
        self.current_summary_type = 0
        
        for i, stype in enumerate(["Bullet Points", "Key Points", "Paragraph"]):
            btn = ctk.CTkButton(
                tab_frame,
                text=stype,
                font=ctk.CTkFont(family=Fonts.FAMILY, size=12),
                fg_color=Colors.ACCENT_PRIMARY if i == 0 else "transparent",
                hover_color=Colors.ACCENT_HOVER,
                text_color=Colors.TEXT_PRIMARY if i == 0 else Colors.TEXT_SECONDARY,
                width=100,
                command=lambda idx=i: self._switch_summary_tab(idx)
            )
            btn.pack(side="left", padx=5)
            if i == 0:
                self.summary_tab_buttons = [btn]
            else:
                self.summary_tab_buttons.append(btn)
        
        # Summary content
        self.summary_card = ctk.CTkFrame(self.content_frame, fg_color=Colors.CARD, corner_radius=12)
        self.summary_card.pack(fill="both", expand=True, pady=10)
        
        # Find matching summary
        self.note_summaries = {s.get('summary_type', 'bullet'): s.get('content', '') for s in summaries}
        self._show_summary_content(0)
        
        # Navigation
        btn_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        btn_frame.pack(fill="x", pady=15)
        
        if self.current_note_index < len(self.selected_notes) - 1:
            ctk.CTkButton(
                btn_frame,
                text="Next Summary →",
                font=ctk.CTkFont(family=Fonts.FAMILY, size=13, weight="bold"),
                fg_color=Colors.ACCENT_PRIMARY,
                hover_color=Colors.ACCENT_HOVER,
                command=self._next_summary
            ).pack(side="right")
        else:
            ctk.CTkButton(
                btn_frame,
                text="Continue to Quiz →",
                font=ctk.CTkFont(family=Fonts.FAMILY, size=13, weight="bold"),
                fg_color=Colors.ACCENT_PRIMARY,
                hover_color=Colors.ACCENT_HOVER,
                command=self._show_quiz_phase
            ).pack(side="right")
    
    def _switch_summary_tab(self, idx):
        """Switch between summary types"""
        for i, btn in enumerate(self.summary_tab_buttons):
            if i == idx:
                btn.configure(fg_color=Colors.ACCENT_PRIMARY, text_color=Colors.TEXT_PRIMARY)
            else:
                btn.configure(fg_color="transparent", text_color=Colors.TEXT_SECONDARY)
        self._show_summary_content(idx)
    
    def _show_summary_content(self, idx):
        """Display the selected summary type"""
        for widget in self.summary_card.winfo_children():
            widget.destroy()
        
        summary_type = self.summary_types[idx]
        content = self.note_summaries.get(summary_type, "")
        
        if not content:
            content = f"No {summary_type} summary available for this note."
        
        scroll = ctk.CTkScrollableFrame(self.summary_card, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=20, pady=20)
        
        ctk.CTkLabel(
            scroll,
            text=content,
            font=ctk.CTkFont(family=Fonts.FAMILY, size=13),
            text_color=Colors.TEXT_SECONDARY,
            wraplength=700,
            justify="left"
        ).pack(anchor="w")
    
    def _next_summary(self):
        self.current_note_index += 1
        self._display_summary_view()
    
    # ==================== PHASE 4: QUIZ ====================
    
    def _show_quiz_phase(self):
        """Phase 4: Quiz with immediate feedback"""
        self._end_phase_timer()
        self._clear_content()
        self.current_phase = "quiz"
        self._update_phase_indicator()
        self._start_phase_timer()
        
        if not self.quiz_questions:
            # No quizzes, skip to flashcards
            self._show_flashcards_phase()
            return
        
        self.current_question_index = 0
        self.quiz_answers = []
        self.question_times = []
        self._display_question()
    
    def _display_question(self):
        """Display current quiz question"""
        self._clear_content()
        
        if self.current_question_index >= len(self.quiz_questions):
            self._show_flashcards_phase()
            return
        
        q = self.quiz_questions[self.current_question_index]
        self.question_start_time = time.time()
        
        # Header
        header = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        header.pack(fill="x", pady=(0, 15))
        
        ctk.CTkLabel(
            header,
            text=f"Question {self.current_question_index + 1} of {len(self.quiz_questions)}",
            font=ctk.CTkFont(family=Fonts.FAMILY, size=13),
            text_color=Colors.TEXT_MUTED
        ).pack(side="left")
        
        ctk.CTkLabel(
            header,
            text=f"From: {q.get('note_title', '')[:30]}",
            font=ctk.CTkFont(family=Fonts.FAMILY, size=11),
            text_color=Colors.TEXT_MUTED
        ).pack(side="right")
        
        # Question card
        card = ctk.CTkFrame(self.content_frame, fg_color=Colors.CARD, corner_radius=12)
        card.pack(fill="both", expand=True, pady=10)
        
        ctk.CTkLabel(
            card,
            text=q.get('question', 'No question'),
            font=ctk.CTkFont(family=Fonts.FAMILY, size=16, weight="bold"),
            text_color=Colors.TEXT_PRIMARY,
            wraplength=650
        ).pack(padx=30, pady=30)
        
        # Options
        options = q.get('options', [])
        
        # The quiz format uses 'correct' as an index (0-3)
        # Check for this first, then fall back to other formats
        correct_idx = q.get('correct')
        correct_answer_field = q.get('correct_answer', q.get('answer', ''))
        
        # Determine the correct answer text
        if correct_idx is not None and isinstance(correct_idx, int) and 0 <= correct_idx < len(options):
            # Standard MCQ format: correct is an index
            correct_answer_text = options[correct_idx]
        elif correct_answer_field:
            # Fallback: check if it's an index, letter, or text
            if isinstance(correct_answer_field, int) and 0 <= correct_answer_field < len(options):
                correct_answer_text = options[correct_answer_field]
            elif isinstance(correct_answer_field, str):
                if correct_answer_field.upper() in ['A', 'B', 'C', 'D'] and len(options) > 0:
                    idx = ord(correct_answer_field.upper()) - ord('A')
                    if 0 <= idx < len(options):
                        correct_answer_text = options[idx]
                    else:
                        correct_answer_text = correct_answer_field
                elif correct_answer_field.isdigit():
                    idx = int(correct_answer_field)
                    if 0 <= idx < len(options):
                        correct_answer_text = options[idx]
                    else:
                        correct_answer_text = correct_answer_field
                else:
                    correct_answer_text = correct_answer_field
            else:
                correct_answer_text = str(correct_answer_field)
        else:
            correct_answer_text = options[0] if options else "No answer available"
        
        self.selected_option = ctk.StringVar(value="")
        
        options_frame = ctk.CTkFrame(card, fg_color="transparent")
        options_frame.pack(fill="x", padx=30, pady=(0, 20))
        
        for i, opt in enumerate(options):
            rb = ctk.CTkRadioButton(
                options_frame,
                text=f"  {opt}",
                variable=self.selected_option,
                value=opt,
                font=ctk.CTkFont(family=Fonts.FAMILY, size=13),
                text_color=Colors.TEXT_SECONDARY,
                fg_color=Colors.ACCENT_PRIMARY
            )
            rb.pack(anchor="w", pady=8)
        
        # Store correct answer for submit
        self.current_correct_answer = correct_answer_text
        
        # Submit button
        ctk.CTkButton(
            self.content_frame,
            text="Submit Answer",
            font=ctk.CTkFont(family=Fonts.FAMILY, size=14, weight="bold"),
            fg_color=Colors.ACCENT_PRIMARY,
            hover_color=Colors.ACCENT_HOVER,
            height=45,
            command=self._submit_current_answer
        ).pack(pady=20)
    
    def _submit_current_answer(self):
        """Check answer and show feedback"""
        selected = self.selected_option.get()
        correct_answer = self.current_correct_answer
        time_taken = time.time() - self.question_start_time
        self.question_times.append(time_taken)
        
        # Compare normalized strings
        selected_normalized = selected.strip().lower() if selected else ''
        correct_normalized = correct_answer.strip().lower() if correct_answer else ''
        is_correct = selected_normalized == correct_normalized
        self.quiz_answers.append(is_correct)
        
        # Show feedback
        self._clear_content()
        
        feedback_card = ctk.CTkFrame(self.content_frame, fg_color=Colors.CARD, corner_radius=12)
        feedback_card.place(relx=0.5, rely=0.5, anchor="center")
        
        if is_correct:
            ctk.CTkLabel(
                feedback_card,
                text="✅",
                font=ctk.CTkFont(size=48)
            ).pack(pady=(30, 10))
            
            ctk.CTkLabel(
                feedback_card,
                text="Correct!",
                font=ctk.CTkFont(family=Fonts.FAMILY, size=18, weight="bold"),
                text_color=Colors.SUCCESS
            ).pack(padx=40, pady=(0, 30))
        else:
            ctk.CTkLabel(
                feedback_card,
                text="❌",
                font=ctk.CTkFont(size=48)
            ).pack(pady=(30, 10))
            
            ctk.CTkLabel(
                feedback_card,
                text="Incorrect",
                font=ctk.CTkFont(family=Fonts.FAMILY, size=18, weight="bold"),
                text_color=Colors.ERROR
            ).pack(padx=40, pady=(0, 5))
            
            # Show correct answer
            ctk.CTkLabel(
                feedback_card,
                text="Correct Answer:",
                font=ctk.CTkFont(family=Fonts.FAMILY, size=12),
                text_color=Colors.TEXT_MUTED
            ).pack(padx=40)
            
            ctk.CTkLabel(
                feedback_card,
                text=correct_answer,
                font=ctk.CTkFont(family=Fonts.FAMILY, size=14, weight="bold"),
                text_color=Colors.TEXT_PRIMARY,
                wraplength=350
            ).pack(padx=40, pady=(5, 30))
        
        # Auto-advance after 2 seconds
        self.after(2000, self._next_question)
    
    def _next_question(self):
        self.current_question_index += 1
        self._display_question()
    
    # ==================== PHASE 5: FLASHCARDS ====================
    
    def _show_flashcards_phase(self):
        """Phase 5: Flashcard review"""
        self._end_phase_timer()
        self._clear_content()
        self.current_phase = "flashcards"
        self._update_phase_indicator()
        self._start_phase_timer()
        
        if not self.flashcards:
            self._show_report_phase()
            return
        
        self.current_flashcard_index = 0
        self.flashcard_ratings = []
        self._display_flashcard()
    
    def _display_flashcard(self):
        """Display current flashcard"""
        self._clear_content()
        
        if self.current_flashcard_index >= len(self.flashcards):
            self._show_report_phase()
            return
        
        card_data = self.flashcards[self.current_flashcard_index]
        self.card_flipped = False
        
        # Header
        header = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        header.pack(fill="x", pady=(0, 15))
        
        ctk.CTkLabel(
            header,
            text=f"Card {self.current_flashcard_index + 1} of {len(self.flashcards)}",
            font=ctk.CTkFont(family=Fonts.FAMILY, size=13),
            text_color=Colors.TEXT_MUTED
        ).pack(side="left")
        
        # Card
        self.flip_card = ctk.CTkFrame(self.content_frame, fg_color=Colors.CARD, corner_radius=16, height=300)
        self.flip_card.pack(fill="x", pady=20, padx=50)
        self.flip_card.pack_propagate(False)
        
        self.card_label = ctk.CTkLabel(
            self.flip_card,
            text=card_data.get('front', 'No question'),
            font=ctk.CTkFont(family=Fonts.FAMILY, size=18, weight="bold"),
            text_color=Colors.TEXT_PRIMARY,
            wraplength=550
        )
        self.card_label.place(relx=0.5, rely=0.5, anchor="center")
        
        # Flip button
        self.flip_btn = ctk.CTkButton(
            self.content_frame,
            text="🔄 Flip Card",
            font=ctk.CTkFont(family=Fonts.FAMILY, size=14, weight="bold"),
            fg_color=Colors.ACCENT_PRIMARY,
            hover_color=Colors.ACCENT_HOVER,
            height=45,
            command=lambda: self._flip_card(card_data)
        )
        self.flip_btn.pack(pady=15)
        
        # Rating buttons (hidden initially)
        self.rating_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        
        ctk.CTkLabel(
            self.rating_frame,
            text="How well did you know this?",
            font=ctk.CTkFont(family=Fonts.FAMILY, size=13),
            text_color=Colors.TEXT_SECONDARY
        ).pack(pady=(0, 10))
        
        btn_row = ctk.CTkFrame(self.rating_frame, fg_color="transparent")
        btn_row.pack()
        
        for text, rating, color in [("😓 Hard", 3, Colors.ERROR), ("🤔 Medium", 2, Colors.WARNING), ("😊 Easy", 1, Colors.SUCCESS)]:
            ctk.CTkButton(
                btn_row,
                text=text,
                font=ctk.CTkFont(family=Fonts.FAMILY, size=13, weight="bold"),
                fg_color=color,
                hover_color=color,
                width=100,
                height=40,
                command=lambda r=rating: self._rate_flashcard(r)
            ).pack(side="left", padx=8)
    
    def _flip_card(self, card_data):
        """Flip the flashcard to show answer"""
        self.card_flipped = True
        self.card_label.configure(text=card_data.get('back', 'No answer'))
        self.flip_btn.pack_forget()
        self.rating_frame.pack(pady=15)
    
    def _rate_flashcard(self, rating):
        """Rate the flashcard and move to next"""
        self.flashcard_ratings.append(rating)
        self.current_flashcard_index += 1
        self._display_flashcard()
    
    # ==================== PHASE 6: REPORT ====================
    
    def _show_report_phase(self):
        """Phase 6: Final Revision Report"""
        self._end_phase_timer()
        self._clear_content()
        self.current_phase = "report"
        self._update_phase_indicator()
        
        # Save session data
        self._save_session_data()
        
        # Calculate stats
        quiz_correct = sum(1 for a in self.quiz_answers if a)
        quiz_total = len(self.quiz_answers)
        quiz_accuracy = (quiz_correct / quiz_total * 100) if quiz_total > 0 else 0
        avg_q_time = sum(self.question_times) / len(self.question_times) if self.question_times else 0
        
        easy_count = sum(1 for r in self.flashcard_ratings if r == 1)
        hard_count = sum(1 for r in self.flashcard_ratings if r == 3)
        
        # Header
        ctk.CTkLabel(
            self.content_frame,
            text="🎉 Session Complete!",
            font=ctk.CTkFont(family=Fonts.FAMILY, size=24, weight="bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack(pady=(20, 5))
        
        ctk.CTkLabel(
            self.content_frame,
            text="Here's your revision report",
            font=ctk.CTkFont(family=Fonts.FAMILY, size=14),
            text_color=Colors.TEXT_SECONDARY
        ).pack(pady=(0, 25))
        
        # Stats grid
        stats_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        stats_frame.pack(fill="x", padx=50)
        
        # Time card
        time_card = ctk.CTkFrame(stats_frame, fg_color=Colors.CARD, corner_radius=12)
        time_card.pack(side="left", fill="both", expand=True, padx=5)
        
        ctk.CTkLabel(time_card, text="⏱ Time Spent", font=ctk.CTkFont(family=Fonts.FAMILY, size=13, weight="bold"), text_color=Colors.TEXT_PRIMARY).pack(anchor="w", padx=15, pady=(15, 10))
        
        for label, val in [("Notes", self.time_on_notes), ("Summaries", self.time_on_summaries), ("Quiz", self.time_on_quizzes), ("Flashcards", self.time_on_flashcards)]:
            row = ctk.CTkFrame(time_card, fg_color="transparent")
            row.pack(fill="x", padx=15, pady=2)
            ctk.CTkLabel(row, text=label, font=ctk.CTkFont(size=11), text_color=Colors.TEXT_MUTED).pack(side="left")
            ctk.CTkLabel(row, text=f"{val}s", font=ctk.CTkFont(size=11, weight="bold"), text_color=Colors.TEXT_SECONDARY).pack(side="right")
        
        ctk.CTkLabel(time_card, text="").pack(pady=5)
        
        # Performance card
        perf_card = ctk.CTkFrame(stats_frame, fg_color=Colors.CARD, corner_radius=12)
        perf_card.pack(side="left", fill="both", expand=True, padx=5)
        
        ctk.CTkLabel(perf_card, text="📊 Performance", font=ctk.CTkFont(family=Fonts.FAMILY, size=13, weight="bold"), text_color=Colors.TEXT_PRIMARY).pack(anchor="w", padx=15, pady=(15, 10))
        
        for label, val in [("Quiz Accuracy", f"{quiz_accuracy:.0f}%"), ("Avg Question Time", f"{avg_q_time:.1f}s"), ("Cards Reviewed", str(len(self.flashcard_ratings))), ("Easy Cards", str(easy_count))]:
            row = ctk.CTkFrame(perf_card, fg_color="transparent")
            row.pack(fill="x", padx=15, pady=2)
            ctk.CTkLabel(row, text=label, font=ctk.CTkFont(size=11), text_color=Colors.TEXT_MUTED).pack(side="left")
            ctk.CTkLabel(row, text=val, font=ctk.CTkFont(size=11, weight="bold"), text_color=Colors.TEXT_SECONDARY).pack(side="right")
        
        ctk.CTkLabel(perf_card, text="").pack(pady=5)
        
        # Buttons
        btn_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        btn_frame.pack(pady=40)
        
        ctk.CTkButton(
            btn_frame,
            text="🔄 New Session",
            font=ctk.CTkFont(family=Fonts.FAMILY, size=14, weight="bold"),
            fg_color=Colors.ACCENT_PRIMARY,
            hover_color=Colors.ACCENT_HOVER,
            width=150,
            height=45,
            command=self._show_selection_phase
        ).pack(side="left", padx=10)
        
        ctk.CTkButton(
            btn_frame,
            text="📜 View History",
            font=ctk.CTkFont(family=Fonts.FAMILY, size=14),
            fg_color="transparent",
            hover_color=Colors.BG_TERTIARY,
            text_color=Colors.TEXT_SECONDARY,
            border_width=1,
            border_color=Colors.BORDER,
            width=150,
            height=45,
            command=self._show_history
        ).pack(side="left", padx=10)
    
    def _save_session_data(self):
        """Save all session data to database"""
        if not self.session_id:
            return
        
        # Update time tracking
        RevisionSessionModel.update_time_tracking(
            self.session_id,
            self.time_on_notes,
            self.time_on_summaries,
            self.time_on_quizzes,
            self.time_on_flashcards
        )
        
        # Update quiz stats
        if self.quiz_answers:
            correct = sum(1 for a in self.quiz_answers if a)
            avg_time = sum(self.question_times) / len(self.question_times) if self.question_times else 0
            RevisionSessionModel.update_quiz_stats(
                self.session_id,
                len(self.quiz_answers),
                correct,
                avg_time
            )
        
        # Complete session
        total_items = len(self.quiz_answers) + len(self.flashcard_ratings)
        correct_items = sum(1 for a in self.quiz_answers if a) + sum(1 for r in self.flashcard_ratings if r <= 2)
        RevisionSessionModel.complete(self.session_id, total_items, correct_items)
    
    # ==================== HISTORY ====================
    
    def _show_history(self):
        """Show revision history"""
        self._clear_content()
        self.current_phase = "selection"
        self._update_phase_indicator()
        
        # Header
        header = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        header.pack(fill="x", pady=(0, 20))
        
        ctk.CTkButton(
            header,
            text="← Back",
            font=ctk.CTkFont(family=Fonts.FAMILY, size=13),
            fg_color="transparent",
            hover_color=Colors.BG_TERTIARY,
            text_color=Colors.TEXT_SECONDARY,
            width=80,
            command=self._show_selection_phase
        ).pack(side="left")
        
        ctk.CTkLabel(
            header,
            text="📜 Revision History",
            font=ctk.CTkFont(family=Fonts.FAMILY, size=18, weight="bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack(side="left", padx=15)
        
        # History list
        history = RevisionSessionModel.get_history(20)
        
        if not history:
            ctk.CTkLabel(
                self.content_frame,
                text="No revision sessions yet",
                font=ctk.CTkFont(family=Fonts.FAMILY, size=14),
                text_color=Colors.TEXT_MUTED
            ).pack(pady=50)
            return
        
        scroll = ctk.CTkScrollableFrame(self.content_frame, fg_color="transparent")
        scroll.pack(fill="both", expand=True)
        
        for s in history:
            card = ctk.CTkFrame(scroll, fg_color=Colors.CARD, corner_radius=10)
            card.pack(fill="x", pady=5)
            
            # Icon and name - handle None values properly
            icon = s.get('subject_icon') or '📚'
            name = s.get('subject_name') or 'All Subjects'
            ctk.CTkLabel(
                card,
                text=f"{icon} {name}",
                font=ctk.CTkFont(family=Fonts.FAMILY, size=13, weight="bold"),
                text_color=Colors.TEXT_PRIMARY
            ).pack(anchor="w", padx=15, pady=(12, 2))
            
            # Date and stats
            date = s.get('started_at', '')[:10]
            accuracy = s.get('accuracy', 0)
            duration = s.get('duration_actual', 0)
            
            ctk.CTkLabel(
                card,
                text=f"{date} | {duration} min | {accuracy:.0f}% accuracy",
                font=ctk.CTkFont(family=Fonts.FAMILY, size=11),
                text_color=Colors.TEXT_MUTED
            ).pack(anchor="w", padx=15, pady=(0, 12))
    
    def refresh(self):
        """Refresh the screen"""
        if self.current_phase == "selection":
            self._show_selection_phase()
