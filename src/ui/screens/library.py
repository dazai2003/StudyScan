"""
Library Screen
Enhanced note browsing with grid/list views and subject navigation
"""

import customtkinter as ctk
from tkinter import messagebox
from typing import Callable, Optional, List
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))
from config import Colors, Fonts
from src.ui.components.card import NoteCard
from src.ui.components.upload_dialog import UploadDialog
from src.ui.components.modern_note_viewer import ModernNoteViewer
from src.database.models import NoteModel, SubjectModel
from src.utils.file_manager import get_file_manager


class LibraryScreen(ctk.CTkFrame):
    """Library screen with subject navigation and grid/list views"""
    
    def __init__(self, parent, on_refresh_sidebar: Optional[Callable] = None, **kwargs):
        super().__init__(parent, fg_color=Colors.BG_PRIMARY, **kwargs)
        
        self.on_refresh_sidebar = on_refresh_sidebar
        self.current_subject_filter = None
        self.current_note_type_filter = None
        self.search_query = ""
        self.view_mode = "grid"  # grid or list
        self.sort_by = "updated_at"
        self.fm = get_file_manager()
        
        self._create_widgets()
        self.refresh_notes()
    
    def _create_widgets(self):
        """Create screen widgets"""
        
        # Main container - simple pack layout (no sidebar)
        self.main_container = ctk.CTkFrame(self, fg_color="transparent")
        self.main_container.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Header with title and actions
        header = ctk.CTkFrame(self.main_container, fg_color="transparent")
        header.pack(fill="x", pady=(0, 15))
        
        # Title
        self.title_label = ctk.CTkLabel(
            header,
            text="Library",
            font=(Fonts.FAMILY, Fonts.SIZE_HEADER_1, "bold"),
            text_color=Colors.TEXT_PRIMARY
        )
        self.title_label.pack(side="left")
        
        # Upload button
        ctk.CTkButton(
            header,
            text="📤 Upload",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY, "bold"),
            fg_color=Colors.SUCCESS,
            hover_color="#16a34a",
            text_color=Colors.TEXT_PRIMARY,
            corner_radius=10,
            height=42,
            width=110,
            command=self._show_upload_dialog
        ).pack(side="right", padx=(10, 0))
        
        # Batch Import button
        ctk.CTkButton(
            header,
            text="📥 Batch Import",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY),
            fg_color=Colors.WARNING,
            hover_color="#d97706",
            text_color="#000000",
            corner_radius=10,
            height=42,
            width=130,
            command=self._show_batch_import
        ).pack(side="right", padx=(10, 0))
        
        # New note button
        ctk.CTkButton(
            header,
            text="+ New Note",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY, "bold"),
            fg_color=Colors.ACCENT_PRIMARY,
            hover_color=Colors.ACCENT_HOVER,
            text_color=Colors.TEXT_PRIMARY,
            corner_radius=10,
            height=42,
            width=120,
            command=self._show_create_dialog
        ).pack(side="right")
        
        # Toolbar - Search, filters, view toggle
        toolbar = ctk.CTkFrame(self.main_container, fg_color="transparent")
        toolbar.pack(fill="x", pady=(0, 15))
        
        # Search
        self.search_entry = ctk.CTkEntry(
            toolbar,
            placeholder_text="🔍 Search notes...",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY),
            fg_color=Colors.BG_SECONDARY,
            border_color=Colors.BORDER,
            text_color=Colors.TEXT_PRIMARY,
            corner_radius=10,
            height=36,
            width=200
        )
        self.search_entry.pack(side="left")
        self.search_entry.bind("<KeyRelease>", self._on_search)
        
        # Sort dropdown
        sort_frame = ctk.CTkFrame(toolbar, fg_color="transparent")
        sort_frame.pack(side="left", padx=(15, 0))
        
        ctk.CTkLabel(
            sort_frame,
            text="Sort:",
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
            text_color=Colors.TEXT_SECONDARY
        ).pack(side="left", padx=(0, 5))
        
        self.sort_dropdown = ctk.CTkComboBox(
            sort_frame,
            values=["Date Modified", "Date Created", "Title", "Subject"],
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
            fg_color=Colors.BG_SECONDARY,
            border_color=Colors.BORDER,
            button_color=Colors.ACCENT_PRIMARY,
            dropdown_fg_color=Colors.BG_SECONDARY,
            text_color=Colors.TEXT_PRIMARY,
            corner_radius=8,
            height=36,
            width=130,
            command=self._on_sort_change
        )
        self.sort_dropdown.set("Date Modified")
        self.sort_dropdown.pack(side="left")
        
        # Subject filter dropdown
        subject_frame = ctk.CTkFrame(toolbar, fg_color="transparent")
        subject_frame.pack(side="left", padx=(15, 0))
        
        ctk.CTkLabel(
            subject_frame,
            text="Subject:",
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
            text_color=Colors.TEXT_SECONDARY
        ).pack(side="left", padx=(0, 5))
        
        subjects = SubjectModel.get_all()
        subject_names = ["All Subjects"] + [s['name'] for s in subjects]
        self.subject_map = {s['name']: s['id'] for s in subjects}
        
        self.subject_dropdown = ctk.CTkComboBox(
            subject_frame,
            values=subject_names,
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
            fg_color=Colors.BG_SECONDARY,
            border_color=Colors.BORDER,
            button_color=Colors.ACCENT_PRIMARY,
            dropdown_fg_color=Colors.BG_SECONDARY,
            text_color=Colors.TEXT_PRIMARY,
            corner_radius=8,
            height=36,
            width=120,
            command=self._on_subject_filter_change
        )
        self.subject_dropdown.set("All Subjects")
        self.subject_dropdown.pack(side="left")
        
        # Type filter dropdown
        type_frame = ctk.CTkFrame(toolbar, fg_color="transparent")
        type_frame.pack(side="left", padx=(15, 0))
        
        ctk.CTkLabel(
            type_frame,
            text="Type:",
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
            text_color=Colors.TEXT_SECONDARY
        ).pack(side="left", padx=(0, 5))
        
        self.type_dropdown = ctk.CTkComboBox(
            type_frame,
            values=["All Types", "Text", "Image", "PDF"],
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
            fg_color=Colors.BG_SECONDARY,
            border_color=Colors.BORDER,
            button_color=Colors.ACCENT_PRIMARY,
            dropdown_fg_color=Colors.BG_SECONDARY,
            text_color=Colors.TEXT_PRIMARY,
            corner_radius=8,
            height=36,
            width=100,
            command=self._on_type_filter_change
        )
        self.type_dropdown.set("All Types")
        self.type_dropdown.pack(side="left")
        
        # Notes count
        self.notes_count_label = ctk.CTkLabel(
            toolbar,
            text="0 notes",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY),
            text_color=Colors.TEXT_SECONDARY
        )
        self.notes_count_label.pack(side="right", padx=15)
        
        # View toggle
        view_frame = ctk.CTkFrame(toolbar, fg_color=Colors.BG_SECONDARY, corner_radius=8)
        view_frame.pack(side="right")
        
        self.grid_btn = ctk.CTkButton(
            view_frame,
            text="▦",
            font=(Fonts.FAMILY, 16),
            fg_color=Colors.ACCENT_PRIMARY,
            hover_color=Colors.ACCENT_HOVER,
            text_color=Colors.TEXT_PRIMARY,
            width=36,
            height=36,
            corner_radius=6,
            command=lambda: self._set_view_mode("grid")
        )
        self.grid_btn.pack(side="left", padx=2, pady=2)
        
        self.list_btn = ctk.CTkButton(
            view_frame,
            text="☰",
            font=(Fonts.FAMILY, 16),
            fg_color="transparent",
            hover_color=Colors.BORDER,
            text_color=Colors.TEXT_SECONDARY,
            width=36,
            height=36,
            corner_radius=6,
            command=lambda: self._set_view_mode("list")
        )
        self.list_btn.pack(side="left", padx=2, pady=2)
        
        # Notes container (scrollable)
        self.notes_scroll = ctk.CTkScrollableFrame(
            self.main_container,
            fg_color="transparent",
            scrollbar_button_color=Colors.BORDER,
            scrollbar_button_hover_color=Colors.ACCENT_PRIMARY
        )
        self.notes_scroll.pack(fill="both", expand=True)
        
        # Configure grid for notes
        self._configure_notes_grid()
    
    def _configure_notes_grid(self):
        """Configure notes container grid based on view mode"""
        if self.view_mode == "grid":
            self.notes_scroll.grid_columnconfigure((0, 1, 2), weight=1, uniform="notes")
        else:
            self.notes_scroll.grid_columnconfigure(0, weight=1)
    
    def _on_subject_filter_change(self, value):
        """Handle subject filter dropdown change"""
        if value == "All Subjects":
            self.current_subject_filter = None
        else:
            self.current_subject_filter = self.subject_map.get(value)
        self.refresh_notes()
    
    def _on_type_filter_change(self, value=None):
        """Handle type filter dropdown change"""
        if value is None:
            value = self.type_dropdown.get()
        type_map = {"All Types": None, "Text": "text", "Image": "image", "PDF": "pdf"}
        self.current_note_type_filter = type_map.get(value)
        self.refresh_notes()
    
    def _on_search(self, event=None):
        """Handle search input"""
        self.search_query = self.search_entry.get().strip()
        self.refresh_notes()
    
    def _on_sort_change(self, value):
        """Handle sort change"""
        sort_map = {
            "Date Modified": "updated_at",
            "Date Created": "created_at",
            "Title": "title",
            "Subject": "subject_name"
        }
        self.sort_by = sort_map.get(value, "updated_at")
        self.refresh_notes()
    
    def _set_view_mode(self, mode: str):
        """Set view mode (grid or list)"""
        self.view_mode = mode
        
        # Update button states
        if mode == "grid":
            self.grid_btn.configure(fg_color=Colors.ACCENT_PRIMARY, text_color=Colors.TEXT_PRIMARY)
            self.list_btn.configure(fg_color="transparent", text_color=Colors.TEXT_SECONDARY)
        else:
            self.grid_btn.configure(fg_color="transparent", text_color=Colors.TEXT_SECONDARY)
            self.list_btn.configure(fg_color=Colors.ACCENT_PRIMARY, text_color=Colors.TEXT_PRIMARY)
        
        self._configure_notes_grid()
        self.refresh_notes()
    
    def _show_upload_dialog(self):
        """Show upload dialog"""
        dialog = UploadDialog(self.winfo_toplevel(), on_save=self._save_uploaded_note)
        self.wait_window(dialog)
    
    def _save_uploaded_note(self, data: dict):
        """Save note from upload dialog"""
        file_path = data.get('file_path')
        thumbnail_path = None
        original_file_path = None
        
        # If there's a file, save it and create thumbnail
        if file_path:
            original_file_path = self.fm.save_file(file_path)
            
            if self.fm.is_image_file(file_path):
                thumbnail_path = self.fm.create_thumbnail(original_file_path)
        
        # Create note
        note_id = NoteModel.create(
            title=data['title'],
            content=data.get('content', ''),
            subject_id=data.get('subject_id'),
            tags=data.get('tags', []),
            note_type=data.get('note_type', 'text'),
            thumbnail_path=thumbnail_path,
            original_file_path=original_file_path
        )
        
        self.refresh_notes()
        
        if self.on_refresh_sidebar:
            self.on_refresh_sidebar()
    
    def _show_batch_import(self):
        """Show batch import wizard"""
        from src.ui.components.batch_import_wizard import BatchImportWizard
        
        def on_complete():
            self.refresh_notes()
            if self.on_refresh_sidebar:
                self.on_refresh_sidebar()
        
        BatchImportWizard(self.winfo_toplevel(), on_complete=on_complete)
    
    def _show_create_dialog(self):
        """Show create note dialog"""
        from src.ui.screens.notes import NoteDialog
        dialog = NoteDialog(self.winfo_toplevel(), on_save=self._save_note)
        self.wait_window(dialog)
    
    def _save_note(self, data: dict, note_id: int = None):
        """Save note (create or update)"""
        if note_id:
            NoteModel.update(
                note_id,
                title=data['title'],
                content=data['content'],
                subject_id=data['subject_id'],
                tags=data['tags']
            )
        else:
            NoteModel.create(
                title=data['title'],
                content=data['content'],
                subject_id=data['subject_id'],
                tags=data['tags']
            )
        
        self.refresh_notes()
        
        if self.on_refresh_sidebar:
            self.on_refresh_sidebar()
    
    def _show_note_viewer(self, note_id: int):
        """Open note in viewer"""
        # Get all visible note IDs for navigation
        notes = self._get_filtered_notes()
        note_ids = [n['id'] for n in notes]
        
        def on_viewer_close():
            self.refresh_notes()
            if self.on_refresh_sidebar:
                self.on_refresh_sidebar()
                
        viewer = ModernNoteViewer(
            self.winfo_toplevel(),
            note_id=note_id,
            note_ids=note_ids,
            on_edit=self._show_edit_dialog,
            on_delete=lambda nid: self.refresh_notes(),
            on_refresh=on_viewer_close
        )
    
    def _show_edit_dialog(self, note_id: int):
        """Show edit note dialog"""
        from src.ui.screens.notes import NoteDialog
        note = NoteModel.get_by_id(note_id)
        if note:
            dialog = NoteDialog(self.winfo_toplevel(), note=note, on_save=self._save_note)
            self.wait_window(dialog)
    
    def _delete_note(self, note_id: int):
        """Delete a note"""
        if messagebox.askyesno("Delete Note", "Are you sure you want to delete this note?"):
            NoteModel.delete(note_id)
            self.refresh_notes()
            
            if self.on_refresh_sidebar:
                self.on_refresh_sidebar()
    
    def _get_filtered_notes(self) -> List[dict]:
        """Get notes with current filters applied"""
        notes = NoteModel.get_all(
            subject_id=self.current_subject_filter,
            search=self.search_query
        )
        
        # Filter by type
        if self.current_note_type_filter:
            notes = [n for n in notes if n.get('note_type') == self.current_note_type_filter]
        
        # Sort
        if self.sort_by == "title":
            notes.sort(key=lambda x: x.get('title', '').lower())
        elif self.sort_by == "subject_name":
            notes.sort(key=lambda x: (x.get('subject_name') or 'zzz', x.get('title', '')))
        # Default sort is by updated_at (already sorted from DB)
        
        return notes
    
    def refresh_notes(self):
        """Refresh notes display"""
        # Clear existing
        for widget in self.notes_scroll.winfo_children():
            widget.destroy()
        
        notes = self._get_filtered_notes()
        
        # Update count
        self.notes_count_label.configure(text=f"{len(notes)} notes")
        
        if not notes:
            ctk.CTkLabel(
                self.notes_scroll,
                text="No notes found. Upload or create your first note!",
                font=(Fonts.FAMILY, Fonts.SIZE_BODY),
                text_color=Colors.TEXT_MUTED
            ).grid(row=0, column=0, columnspan=3 if self.view_mode == "grid" else 1, pady=50)
            return
        
        # Display notes
        if self.view_mode == "grid":
            self._display_grid_view(notes)
        else:
            self._display_list_view(notes)
    
    def _display_grid_view(self, notes: List[dict]):
        """Display notes in grid view"""
        for i, note in enumerate(notes):
            row = i // 3
            col = i % 3
            
            card = NoteCard(
                self.notes_scroll,
                note_id=note['id'],
                title=note['title'],
                content=note.get('content', ''),
                subject_name=note.get('subject_name', ''),
                subject_color=note.get('subject_color', ''),
                tags=note.get('tags', []),
                created_at=note.get('created_at', ''),
                on_click=self._show_note_viewer,
                on_edit=self._show_edit_dialog,
                on_delete=self._delete_note
            )
            card.grid(row=row, column=col, padx=8, pady=8, sticky="nsew")
    
    def _display_list_view(self, notes: List[dict]):
        """Display notes in list view"""
        for i, note in enumerate(notes):
            row_frame = ctk.CTkFrame(
                self.notes_scroll,
                fg_color=Colors.CARD,
                corner_radius=10,
                border_width=1,
                border_color=Colors.BORDER,
                height=70
            )
            row_frame.grid(row=i, column=0, sticky="ew", pady=4)
            row_frame.grid_propagate(False)
            
            content = ctk.CTkFrame(row_frame, fg_color="transparent")
            content.pack(fill="both", expand=True, padx=15, pady=10)
            
            # Left - Type icon and title
            left = ctk.CTkFrame(content, fg_color="transparent")
            left.pack(side="left", fill="x", expand=True)
            
            note_type = note.get('note_type', 'text')
            type_icon = "🖼️" if note_type == "image" else "📝"
            
            title_frame = ctk.CTkFrame(left, fg_color="transparent")
            title_frame.pack(fill="x")
            
            ctk.CTkLabel(
                title_frame,
                text=type_icon,
                font=(Fonts.FAMILY, 18)
            ).pack(side="left", padx=(0, 10))
            
            ctk.CTkLabel(
                title_frame,
                text=note['title'],
                font=(Fonts.FAMILY, Fonts.SIZE_BODY, "bold"),
                text_color=Colors.TEXT_PRIMARY,
                anchor="w"
            ).pack(side="left")
            
            # Subject badge
            if note.get('subject_name'):
                ctk.CTkLabel(
                    title_frame,
                    text=note['subject_name'],
                    font=(Fonts.FAMILY, Fonts.SIZE_CAPTION),
                    text_color=Colors.TEXT_PRIMARY,
                    fg_color=note.get('subject_color', Colors.ACCENT_PRIMARY),
                    corner_radius=4,
                    padx=8,
                    pady=2
                ).pack(side="left", padx=10)
            
            # Date
            created = note.get('updated_at', note.get('created_at', ''))
            date_str = str(created).split('T')[0] if 'T' in str(created) else str(created)[:10]
            
            ctk.CTkLabel(
                left,
                text=date_str,
                font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
                text_color=Colors.TEXT_MUTED,
                anchor="w"
            ).pack(fill="x", pady=(2, 0))
            
            # Right - Actions
            actions = ctk.CTkFrame(content, fg_color="transparent")
            actions.pack(side="right")
            
            ctk.CTkButton(
                actions,
                text="View",
                font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
                fg_color=Colors.ACCENT_PRIMARY,
                hover_color=Colors.ACCENT_HOVER,
                corner_radius=6,
                height=30,
                width=60,
                command=lambda nid=note['id']: self._show_note_viewer(nid)
            ).pack(side="left", padx=5)
            
            ctk.CTkButton(
                actions,
                text="🗑",
                font=(Fonts.FAMILY, 14),
                fg_color="transparent",
                hover_color=Colors.ERROR,
                text_color=Colors.TEXT_MUTED,
                width=30,
                height=30,
                corner_radius=6,
                command=lambda nid=note['id']: self._delete_note(nid)
            ).pack(side="left")
            
            # Make row clickable
            row_frame.bind("<Button-1>", lambda e, nid=note['id']: self._show_note_viewer(nid))
    
    def update_filters(self):
        """Update filter dropdowns"""
        # Refresh subject dropdown
        subjects = SubjectModel.get_all()
        subject_names = ["All Subjects"] + [s['name'] for s in subjects]
        self.subject_map = {s['name']: s['id'] for s in subjects}
        self.subject_dropdown.configure(values=subject_names)
