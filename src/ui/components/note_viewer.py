"""
Note Viewer Component
Full-screen viewer for reading notes with navigation and position tracking
"""

import customtkinter as ctk
from tkinter import messagebox
from typing import Callable, Optional, List
from pathlib import Path
from PIL import Image, ImageTk

import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))
from config import Colors, Fonts
from src.database.models import NoteModel, ReadingPositionModel


class NoteViewer(ctk.CTkToplevel):
    """Full-screen note viewer with navigation and reading position tracking"""
    
    def __init__(self, parent, note_id: int, note_ids: List[int] = None,
                 on_edit: Optional[Callable] = None,
                 on_delete: Optional[Callable] = None,
                 on_refresh: Optional[Callable] = None):
        super().__init__(parent)
        
        self.note_id = note_id
        self.note_ids = note_ids or [note_id]
        self.current_index = self.note_ids.index(note_id) if note_id in self.note_ids else 0
        self.on_edit = on_edit
        self.on_delete = on_delete
        self.on_refresh = on_refresh
        
        self.note: Optional[dict] = None
        self.image: Optional[ctk.CTkImage] = None
        self.zoom_level = 1.0
        self.is_maximized = False
        self.normal_geometry = "1000x750"
        
        # Window setup
        self.title("Note Viewer")
        self.geometry("1000x750")
        self.configure(fg_color=Colors.BG_PRIMARY)
        
        # Make modal
        self.transient(parent)
        self.grab_set()
        
        # Center on screen
        self.update_idletasks()
        screen_w = self.winfo_screenwidth()
        screen_h = self.winfo_screenheight()
        x = (screen_w - 1000) // 2
        y = (screen_h - 750) // 2
        self.geometry(f"+{x}+{y}")
        
        # Allow resizing
        self.minsize(800, 600)
        
        self._create_widgets()
        self._load_note(note_id)
        
        # Start study time tracking
        self._start_tracking()
        
        # Bind close event to save position
        self.protocol("WM_DELETE_WINDOW", self._on_close)
        
        # Keyboard shortcuts
        self.bind("<Left>", lambda e: self._navigate_prev())
        self.bind("<Right>", lambda e: self._navigate_next())
        self.bind("<Escape>", lambda e: self._on_close())
        self.bind("<F11>", lambda e: self._toggle_maximize())
        
        # Track user activity on interaction
        self.bind("<Motion>", lambda e: self._record_activity())
        self.bind("<Key>", lambda e: self._record_activity())
    
    def _create_widgets(self):
        """Create viewer widgets"""
        
        # Top toolbar
        self._create_toolbar()
        
        # Main content area
        self.content_area = ctk.CTkFrame(self, fg_color="transparent")
        self.content_area.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        # Text content viewer
        self.text_viewer = ctk.CTkTextbox(
            self.content_area,
            font=(Fonts.FAMILY, 16),
            fg_color=Colors.BG_SECONDARY,
            text_color=Colors.TEXT_PRIMARY,
            corner_radius=12,
            wrap="word"
        )
        
        # Bind text selection for annotation toolbar
        self.text_viewer.bind("<ButtonRelease-1>", self._on_text_selection)
        self.annotation_toolbar = None
        self.selected_range = None
        
        # Image viewer
        self.image_frame = ctk.CTkFrame(
            self.content_area,
            fg_color=Colors.BG_SECONDARY,
            corner_radius=12
        )
        
        self.image_label = ctk.CTkLabel(
            self.image_frame,
            text="",
            fg_color="transparent"
        )
        
        # Navigation footer
        self._create_footer()
    
    def _create_toolbar(self):
        """Create top toolbar"""
        toolbar = ctk.CTkFrame(self, fg_color=Colors.BG_SECONDARY, corner_radius=0, height=60)
        toolbar.pack(fill="x")
        toolbar.pack_propagate(False)
        
        content = ctk.CTkFrame(toolbar, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Left - Back button and title
        left = ctk.CTkFrame(content, fg_color="transparent")
        left.pack(side="left", fill="x", expand=True)
        
        ctk.CTkButton(
            left,
            text="← Back",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY),
            fg_color="transparent",
            hover_color=Colors.BG_TERTIARY,
            text_color=Colors.TEXT_SECONDARY,
            corner_radius=8,
            height=36,
            width=80,
            command=self._on_close
        ).pack(side="left")
        
        # Maximize button
        self.max_btn = ctk.CTkButton(
            left,
            text="⛶",
            font=(Fonts.FAMILY, 16),
            fg_color="transparent",
            hover_color=Colors.BG_TERTIARY,
            text_color=Colors.TEXT_SECONDARY,
            corner_radius=8,
            height=36,
            width=40,
            command=self._toggle_maximize
        )
        self.max_btn.pack(side="left", padx=5)
        
        self.title_label = ctk.CTkLabel(
            left,
            text="",
            font=(Fonts.FAMILY, Fonts.SIZE_HEADER_3, "bold"),
            text_color=Colors.TEXT_PRIMARY
        )
        self.title_label.pack(side="left", padx=20)
        
        # Right - Actions
        right = ctk.CTkFrame(content, fg_color="transparent")
        right.pack(side="right")
        
        # Zoom controls (for images)
        self.zoom_frame = ctk.CTkFrame(right, fg_color="transparent")
        
        ctk.CTkButton(
            self.zoom_frame,
            text="−",
            font=(Fonts.FAMILY, 18, "bold"),
            fg_color=Colors.BG_TERTIARY,
            hover_color=Colors.BORDER,
            text_color=Colors.TEXT_PRIMARY,
            width=36,
            height=36,
            corner_radius=8,
            command=self._zoom_out
        ).pack(side="left", padx=2)
        
        self.zoom_label = ctk.CTkLabel(
            self.zoom_frame,
            text="100%",
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
            text_color=Colors.TEXT_SECONDARY,
            width=50
        )
        self.zoom_label.pack(side="left", padx=5)
        
        ctk.CTkButton(
            self.zoom_frame,
            text="+",
            font=(Fonts.FAMILY, 18, "bold"),
            fg_color=Colors.BG_TERTIARY,
            hover_color=Colors.BORDER,
            text_color=Colors.TEXT_PRIMARY,
            width=36,
            height=36,
            corner_radius=8,
            command=self._zoom_in
        ).pack(side="left", padx=2)
        
        # Favorite button
        self.fav_btn = ctk.CTkButton(
            right,
            text="☆",
            font=(Fonts.FAMILY, 20),
            fg_color="transparent",
            hover_color=Colors.WARNING,
            text_color=Colors.TEXT_SECONDARY,
            width=40,
            height=40,
            corner_radius=8,
            command=self._toggle_favorite
        )
        self.fav_btn.pack(side="left", padx=5)
        
        # AI Summarize button
        ctk.CTkButton(
            right,
            text="✨ Summarize",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY),
            fg_color=Colors.ACCENT_SECONDARY,
            hover_color="#0891b2",
            text_color=Colors.TEXT_PRIMARY,
            corner_radius=8,
            height=36,
            width=110,
            command=self._show_summary_panel
        ).pack(side="left", padx=5)
        
        # AI Q&A button
        ctk.CTkButton(
            right,
            text="❓ Ask",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY),
            fg_color=Colors.SUCCESS,
            hover_color="#16a34a",
            text_color=Colors.TEXT_PRIMARY,
            corner_radius=8,
            height=36,
            width=80,
            command=self._show_qa_panel
        ).pack(side="left", padx=5)
        
        # AI Quiz button
        ctk.CTkButton(
            right,
            text="📝 Quiz",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY),
            fg_color=Colors.WARNING,
            hover_color="#d97706",
            text_color=Colors.BG_PRIMARY,
            corner_radius=8,
            height=36,
            width=80,
            command=self._show_quiz_panel
        ).pack(side="left", padx=5)
        
        # AI Flashcards button
        ctk.CTkButton(
            right,
            text="🃏 Cards",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY),
            fg_color="#8b5cf6",
            hover_color="#7c3aed",
            text_color=Colors.TEXT_PRIMARY,
            corner_radius=8,
            height=36,
            width=80,
            command=self._show_flashcard_panel
        ).pack(side="left", padx=5)
        
        # Edit button
        ctk.CTkButton(
            right,
            text="✏️ Edit",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY),
            fg_color=Colors.ACCENT_PRIMARY,
            hover_color=Colors.ACCENT_HOVER,
            text_color=Colors.TEXT_PRIMARY,
            corner_radius=8,
            height=36,
            width=80,
            command=self._edit_note
        ).pack(side="left", padx=5)
        
        # Delete button
        ctk.CTkButton(
            right,
            text="🗑",
            font=(Fonts.FAMILY, 16),
            fg_color="transparent",
            hover_color=Colors.ERROR,
            text_color=Colors.TEXT_MUTED,
            width=40,
            height=36,
            corner_radius=8,
            command=self._delete_note
        ).pack(side="left")
    
    def _create_footer(self):
        """Create navigation footer"""
        footer = ctk.CTkFrame(self, fg_color="transparent", height=50)
        footer.pack(fill="x", padx=20, pady=(0, 10))
        
        # Navigation buttons
        self.prev_btn = ctk.CTkButton(
            footer,
            text="← Previous",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY),
            fg_color=Colors.BG_TERTIARY,
            hover_color=Colors.BORDER,
            text_color=Colors.TEXT_SECONDARY,
            corner_radius=8,
            height=40,
            width=100,
            command=self._navigate_prev
        )
        self.prev_btn.pack(side="left")
        
        # Position indicator
        self.position_label = ctk.CTkLabel(
            footer,
            text="1 of 1",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY),
            text_color=Colors.TEXT_MUTED
        )
        self.position_label.pack(side="left", expand=True)
        
        self.next_btn = ctk.CTkButton(
            footer,
            text="Next →",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY),
            fg_color=Colors.BG_TERTIARY,
            hover_color=Colors.BORDER,
            text_color=Colors.TEXT_SECONDARY,
            corner_radius=8,
            height=40,
            width=100,
            command=self._navigate_next
        )
        self.next_btn.pack(side="right")
    
    def _load_note(self, note_id: int):
        """Load and display a note"""
        self.note = NoteModel.get_by_id(note_id)
        
        if not self.note:
            messagebox.showerror("Error", "Note not found")
            self.destroy()
            return
        
        self.note_id = note_id
        
        # Update title
        self.title_label.configure(text=self.note['title'])
        
        # Update favorite button
        is_fav = self.note.get('is_favorite', 0)
        self.fav_btn.configure(
            text="★" if is_fav else "☆",
            text_color=Colors.WARNING if is_fav else Colors.TEXT_SECONDARY
        )
        
        # Get note type
        note_type = self.note.get('note_type', 'text')
        
        # Hide all viewers first
        self.text_viewer.pack_forget()
        self.image_frame.pack_forget()
        self.zoom_frame.pack_forget()
        
        if note_type == 'image' and self.note.get('original_file_path'):
            self._display_image()
        else:
            self._display_text()
        
        # Update navigation
        self._update_navigation()
        
        # Restore reading position
        self._restore_position()
    
    def _display_text(self):
        """Display text content"""
        self.text_viewer.pack(fill="both", expand=True)
        self.text_viewer.delete("1.0", "end")
        
        content = self.note.get('content', '')
        if content:
            self.text_viewer.insert("1.0", content)
        else:
            self.text_viewer.insert("1.0", "(No content)")
    
    def _display_image(self):
        """Display image content"""
        file_path = self.note.get('original_file_path') or self.note.get('file_path')
        
        if not file_path or not Path(file_path).exists():
            self._display_text()
            return
        
        try:
            self.zoom_frame.pack(side="left", padx=10)
            self.image_frame.pack(fill="both", expand=True)
            
            self._load_image_at_zoom()
            self.image_label.pack(expand=True)
            
        except Exception as e:
            print(f"Error loading image: {e}")
            self._display_text()
    
    def _load_image_at_zoom(self):
        """Load image at current zoom level"""
        file_path = self.note.get('original_file_path') or self.note.get('file_path')
        
        try:
            with Image.open(file_path) as img:
                # Get available size
                max_width = self.content_area.winfo_width() - 40 or 800
                max_height = self.content_area.winfo_height() - 40 or 500
                
                # Apply zoom
                new_width = int(img.width * self.zoom_level)
                new_height = int(img.height * self.zoom_level)
                
                # Scale to fit if needed (at 100% zoom)
                if self.zoom_level == 1.0:
                    ratio = min(max_width / img.width, max_height / img.height, 1.0)
                    new_width = int(img.width * ratio)
                    new_height = int(img.height * ratio)
                
                img_resized = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
                
                # Use CTkImage for HighDPI support
                self.image = ctk.CTkImage(
                    light_image=img_resized,
                    dark_image=img_resized,
                    size=(new_width, new_height)
                )
                self.image_label.configure(image=self.image)
                
        except Exception as e:
            print(f"Error resizing image: {e}")
    
    def _zoom_in(self):
        """Increase zoom level"""
        if self.zoom_level < 3.0:
            self.zoom_level += 0.25
            self.zoom_label.configure(text=f"{int(self.zoom_level * 100)}%")
            self._load_image_at_zoom()
    
    def _zoom_out(self):
        """Decrease zoom level"""
        if self.zoom_level > 0.25:
            self.zoom_level -= 0.25
            self.zoom_label.configure(text=f"{int(self.zoom_level * 100)}%")
            self._load_image_at_zoom()
    
    def _update_navigation(self):
        """Update navigation buttons and position"""
        total = len(self.note_ids)
        current = self.current_index + 1
        
        self.position_label.configure(text=f"{current} of {total}")
        
        # Enable/disable buttons
        self.prev_btn.configure(state="normal" if self.current_index > 0 else "disabled")
        self.next_btn.configure(state="normal" if self.current_index < total - 1 else "disabled")
    
    def _navigate_prev(self):
        """Navigate to previous note"""
        if self.current_index > 0:
            self._save_position()
            self.current_index -= 1
            self._load_note(self.note_ids[self.current_index])
    
    def _navigate_next(self):
        """Navigate to next note"""
        if self.current_index < len(self.note_ids) - 1:
            self._save_position()
            self.current_index += 1
            self._load_note(self.note_ids[self.current_index])
    
    def _save_position(self):
        """Save current reading position"""
        if not self.note:
            return
        
        scroll_pos = 0
        if self.text_viewer.winfo_viewable():
            # Get scroll position from textbox
            try:
                scroll_pos = float(self.text_viewer.yview()[0])
            except:
                pass
        
        ReadingPositionModel.save_position(
            self.note_id,
            scroll_position=scroll_pos,
            zoom_level=self.zoom_level
        )
    
    def _restore_position(self):
        """Restore saved reading position"""
        position = ReadingPositionModel.get_position(self.note_id)
        
        if position:
            self.zoom_level = position.get('zoom_level', 1.0)
            self.zoom_label.configure(text=f"{int(self.zoom_level * 100)}%")
            
            scroll_pos = position.get('scroll_position', 0)
            if scroll_pos and self.text_viewer.winfo_viewable():
                self.after(100, lambda: self.text_viewer.yview_moveto(scroll_pos))
    
    def _toggle_favorite(self):
        """Toggle note favorite status"""
        NoteModel.toggle_favorite(self.note_id)
        is_fav = not self.note.get('is_favorite', 0)
        self.note['is_favorite'] = is_fav
        
        self.fav_btn.configure(
            text="★" if is_fav else "☆",
            text_color=Colors.WARNING if is_fav else Colors.TEXT_SECONDARY
        )
    
    def _toggle_maximize(self):
        """Toggle maximize/restore window"""
        if self.is_maximized:
            # Restore to normal
            self.state('normal')
            self.geometry(self.normal_geometry)
            self.max_btn.configure(text="⛶")
            self.is_maximized = False
        else:
            # Save current geometry
            self.normal_geometry = self.geometry()
            
            # Maximize window (Windows compatible)
            self.state('zoomed')
            self.max_btn.configure(text="❐")
            self.is_maximized = True
    
    def _edit_note(self):
        """Open note edit dialog for metadata editing"""
        from .note_edit_dialog import NoteEditDialog
        
        def on_save():
            # Reload the note to get updated data
            self._load_note(self.note_id)
            if self.on_refresh:
                self.on_refresh()
        
        NoteEditDialog(self, self.note_id, on_save=on_save)
    
    def _delete_note(self):
        """Delete current note"""
        if messagebox.askyesno("Delete Note", "Are you sure you want to delete this note?"):
            NoteModel.delete(self.note_id)
            
            if self.on_delete:
                self.on_delete(self.note_id)
            
            if self.on_refresh:
                self.on_refresh()
            
            self.destroy()
    
    def _on_close(self):
        """Handle window close"""
        self._save_position()
        
        if self.on_refresh:
            self.on_refresh()
        
        self.destroy()
    
    def _show_summary_panel(self):
        """Open AI summary panel for the entire note"""
        from .summary_panel import SummaryPanel
        
        content = self.note.get('content', '')
        if not content or len(content.strip()) < 50:
            from tkinter import messagebox
            messagebox.showwarning("Too Short", "This note is too short to summarize.")
            return
        
        panel = SummaryPanel(self, self.note_id, content)
        panel.wait_window()
        
        # Trigger refresh if callback provided
        if self.on_refresh:
            self.on_refresh()

    def _show_qa_panel(self):
        """Open Q&A panel for asking questions about the note"""
        from .qa_panel import QAPanel
        
        content = self.note.get('content', '')
        if not content or len(content.strip()) < 20:
            from tkinter import messagebox
            messagebox.showwarning("Too Short", "This note is too short for Q&A.")
            return
        
        panel = QAPanel(self, self.note_id, content)
        panel.wait_window()
        
        if self.on_refresh:
            self.on_refresh()

    def _show_quiz_panel(self):
        """Open Quiz panel for generating quizzes from the note"""
        from .quiz_panel import QuizPanel
        
        content = self.note.get('content', '')
        if not content or len(content.strip()) < 100:
            from tkinter import messagebox
            messagebox.showwarning("Too Short", "This note needs more content for a quiz.")
            return
        
        panel = QuizPanel(self, self.note_id, content)
        panel.wait_window()
        
        if self.on_refresh:
            self.on_refresh()

    def _show_flashcard_panel(self):
        """Open Flashcard panel for generating flashcards from the note"""
        from .flashcard_panel import FlashcardPanel
        
        content = self.note.get('content', '')
        if not content or len(content.strip()) < 100:
            from tkinter import messagebox
            messagebox.showwarning("Too Short", "This note needs more content for flashcards.")
            return
        
        panel = FlashcardPanel(self, self.note_id, content, mode="generate")
        panel.wait_window()
        
        if self.on_refresh:
            self.on_refresh()

    def _summarize_selection(self):
        """Summarize selected text"""
        if not self.selected_range:
            return
        
        from .summary_panel import SummaryPanel
        
        sel_start, sel_end = self.selected_range
        selected_text = self.text_viewer.get(sel_start, sel_end)
        
        if len(selected_text.strip()) < 20:
            from tkinter import messagebox
            messagebox.showwarning("Too Short", "Selection is too short to summarize.")
            return
        
        panel = SummaryPanel(self, self.note_id, self.note.get('content', ''), 
                        summary_type="selection", selection_text=selected_text)
        panel.wait_window()
        
        if self.on_refresh:
            self.on_refresh()
    
    # ===== Annotation Methods (Phase 3) =====
    
    def _on_text_selection(self, event=None):
        """Handle text selection - show annotation toolbar"""
        try:
            # Check if there's a selection
            if self.text_viewer.tag_ranges("sel"):
                sel_start = self.text_viewer.index("sel.first")
                sel_end = self.text_viewer.index("sel.last")
                
                # Store selection range
                self.selected_range = (sel_start, sel_end)
                
                # Get screen coordinates for toolbar
                bbox = self.text_viewer.bbox(sel_start)
                if bbox:
                    x = self.winfo_x() + self.text_viewer.winfo_x() + bbox[0] + 50
                    y = self.winfo_y() + self.text_viewer.winfo_y() + bbox[1] - 50
                    
                    self._show_annotation_toolbar(x, y)
        except:
            pass
    
    def _show_annotation_toolbar(self, x: int, y: int):
        """Show the annotation toolbar at position"""
        self._close_annotation_toolbar()
        
        from .annotation_toolbar import AnnotationToolbar
        
        self.annotation_toolbar = AnnotationToolbar(
            self, x, y,
            on_highlight=self._add_highlight,
            on_add_note=self._add_inline_note,
            on_mark_important=self._mark_important,
            on_summarize=self._summarize_selection,
            on_close=self._close_annotation_toolbar
        )
    
    def _close_annotation_toolbar(self):
        """Close the annotation toolbar"""
        if self.annotation_toolbar:
            try:
                self.annotation_toolbar.destroy()
            except:
                pass
            self.annotation_toolbar = None
    
    def _add_highlight(self, color: str):
        """Add highlight annotation"""
        if not self.selected_range:
            return
        
        from src.database.models import AnnotationModel
        
        start_idx = self.selected_range[0]
        end_idx = self.selected_range[1]
        
        # Get character positions
        start_pos = int(self.text_viewer.index(start_idx).split('.')[1])
        end_pos = int(self.text_viewer.index(end_idx).split('.')[1])
        
        # Create annotation in database
        AnnotationModel.create(
            note_id=self.note_id,
            anno_type=AnnotationModel.TYPE_HIGHLIGHT,
            start_pos=start_pos,
            end_pos=end_pos,
            color=color
        )
        
        # Apply visual highlight
        tag_name = f"highlight_{start_pos}_{end_pos}"
        self.text_viewer.tag_add(tag_name, start_idx, end_idx)
        self.text_viewer.tag_config(tag_name, background=color)
        
        self.selected_range = None
    
    def _add_inline_note(self):
        """Add inline note annotation"""
        if not self.selected_range:
            return
        
        from .annotation_toolbar import InlineNotePopup
        from src.database.models import AnnotationModel
        
        start_idx = self.selected_range[0]
        end_idx = self.selected_range[1]
        
        # Get position for popup
        bbox = self.text_viewer.bbox(start_idx)
        x = self.winfo_x() + 100
        y = self.winfo_y() + 100
        if bbox:
            x = self.winfo_x() + self.text_viewer.winfo_x() + bbox[0]
            y = self.winfo_y() + self.text_viewer.winfo_y() + bbox[1] + 30
        
        def save_note(content):
            start_pos = int(self.text_viewer.index(start_idx).split('.')[1])
            end_pos = int(self.text_viewer.index(end_idx).split('.')[1])
            
            AnnotationModel.create(
                note_id=self.note_id,
                anno_type=AnnotationModel.TYPE_NOTE,
                start_pos=start_pos,
                end_pos=end_pos,
                content=content
            )
            
            # Add visual indicator
            self.text_viewer.tag_add("has_note", start_idx, end_idx)
            self.text_viewer.tag_config("has_note", underline=True, foreground=Colors.ACCENT_SECONDARY)
        
        InlineNotePopup(self, x, y, on_save=save_note)
        self.selected_range = None
    
    def _mark_important(self):
        """Mark selection as important"""
        if not self.selected_range:
            return
        
        from src.database.models import AnnotationModel
        
        start_idx = self.selected_range[0]
        end_idx = self.selected_range[1]
        
        start_pos = int(self.text_viewer.index(start_idx).split('.')[1])
        end_pos = int(self.text_viewer.index(end_idx).split('.')[1])
        
        # Create marker annotation
        AnnotationModel.create(
            note_id=self.note_id,
            anno_type=AnnotationModel.TYPE_MARKER,
            start_pos=start_pos,
            end_pos=end_pos,
            color=Colors.WARNING
        )
        
        # Apply visual marker
        tag_name = f"marker_{start_pos}_{end_pos}"
        self.text_viewer.tag_add(tag_name, start_idx, end_idx)
        self.text_viewer.tag_config(tag_name, background=Colors.WARNING, foreground=Colors.BG_PRIMARY)
        
        self.selected_range = None
    
    def _start_tracking(self):
        """Start study time tracking"""
        try:
            from src.utils.study_tracker import get_tracker
            tracker = get_tracker()
            subject_id = self.note.get('subject_id') if self.note else None
            tracker.start(subject_id, 'reading')
        except Exception as e:
            print(f"Failed to start tracking: {e}")
    
    def _stop_tracking(self):
        """Stop study time tracking"""
        try:
            from src.utils.study_tracker import get_tracker
            tracker = get_tracker()
            tracker.stop()
        except Exception as e:
            print(f"Failed to stop tracking: {e}")
    
    def _record_activity(self):
        """Record user activity to prevent idle timeout"""
        try:
            from src.utils.study_tracker import get_tracker
            tracker = get_tracker()
            tracker.record_activity()
        except:
            pass
    
    def _on_close(self):
        """Handle window close"""
        # Stop tracking
        self._stop_tracking()
        
        # Save reading position
        scroll_pos = 0
        if self.text_viewer.winfo_viewable():
            try:
                scroll_pos = float(self.text_viewer.yview()[0])
            except:
                pass
        
        ReadingPositionModel.save_position(
            self.note_id,
            scroll_position=scroll_pos,
            zoom_level=self.zoom_level
        )
        
        # Close window
        self.destroy()
