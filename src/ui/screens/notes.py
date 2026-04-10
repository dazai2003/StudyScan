"""
Note Dialog
Create/Edit note dialog for the Library screen
"""

import customtkinter as ctk
from typing import Callable, Optional, Dict, Any, List

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))
from config import Colors, Fonts
from src.database.models import SubjectModel


class NoteDialog(ctk.CTkToplevel):
    """Dialog for creating or editing a note"""
    
    def __init__(self, parent, note: Optional[Dict] = None, on_save: Callable = None):
        super().__init__(parent)
        
        self.note = note
        self.on_save = on_save
        self.result = None
        
        # Window configuration
        is_edit = note is not None
        self.title("Edit Note" if is_edit else "New Note")
        self.geometry("520x600")
        self.minsize(420, 400)
        self.configure(fg_color=Colors.BG_PRIMARY)
        
        # Make modal
        self.transient(parent)
        self.grab_set()
        
        # Center on parent
        self.update_idletasks()
        x = parent.winfo_x() + (parent.winfo_width() - 520) // 2
        y = parent.winfo_y() + (parent.winfo_height() - 600) // 2
        self.geometry(f"+{x}+{y}")
        
        self._create_widgets()
        
        # Pre-fill if editing
        if note:
            self._populate(note)
    
    def _create_widgets(self):
        """Build dialog UI with scrollable content"""
        # Scrollable main container
        scroll_frame = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            scrollbar_button_color=Colors.BG_TERTIARY,
            scrollbar_button_hover_color=Colors.BORDER
        )
        scroll_frame.pack(fill="both", expand=True, padx=20, pady=15)
        
        container = ctk.CTkFrame(scroll_frame, fg_color="transparent")
        container.pack(fill="both", expand=True, padx=10)
        
        # Header
        ctk.CTkLabel(
            container,
            text="Edit Note" if self.note else "Create New Note",
            font=(Fonts.FAMILY, Fonts.SIZE_HEADER_2, "bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack(anchor="w", pady=(0, 20))
        
        # Title field
        ctk.CTkLabel(
            container,
            text="Title",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY, "bold"),
            text_color=Colors.TEXT_SECONDARY
        ).pack(anchor="w", pady=(0, 5))
        
        self.title_entry = ctk.CTkEntry(
            container,
            placeholder_text="Enter note title...",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY),
            fg_color=Colors.BG_SECONDARY,
            border_color=Colors.BORDER,
            text_color=Colors.TEXT_PRIMARY,
            height=38,
            corner_radius=8
        )
        self.title_entry.pack(fill="x", pady=(0, 15))
        
        # Subject dropdown
        ctk.CTkLabel(
            container,
            text="Subject",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY, "bold"),
            text_color=Colors.TEXT_SECONDARY
        ).pack(anchor="w", pady=(0, 5))
        
        subjects = SubjectModel.get_all()
        self.subject_map = {s['name']: s['id'] for s in subjects}
        subject_names = ["None"] + list(self.subject_map.keys())
        
        self.subject_dropdown = ctk.CTkComboBox(
            container,
            values=subject_names,
            font=(Fonts.FAMILY, Fonts.SIZE_BODY),
            fg_color=Colors.BG_SECONDARY,
            border_color=Colors.BORDER,
            button_color=Colors.ACCENT_PRIMARY,
            dropdown_fg_color=Colors.BG_SECONDARY,
            text_color=Colors.TEXT_PRIMARY,
            height=38,
            corner_radius=8,
            state="readonly"
        )
        self.subject_dropdown.set("None")
        self.subject_dropdown.pack(fill="x", pady=(0, 15))
        
        # Content field
        ctk.CTkLabel(
            container,
            text="Content",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY, "bold"),
            text_color=Colors.TEXT_SECONDARY
        ).pack(anchor="w", pady=(0, 5))
        
        self.content_textbox = ctk.CTkTextbox(
            container,
            font=(Fonts.FAMILY, Fonts.SIZE_BODY),
            fg_color=Colors.BG_SECONDARY,
            border_color=Colors.BORDER,
            text_color=Colors.TEXT_PRIMARY,
            height=180,
            corner_radius=8,
            border_width=1
        )
        self.content_textbox.pack(fill="x", pady=(0, 15))
        
        # Tags field
        ctk.CTkLabel(
            container,
            text="Tags (comma-separated)",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY, "bold"),
            text_color=Colors.TEXT_SECONDARY
        ).pack(anchor="w", pady=(0, 5))
        
        self.tags_entry = ctk.CTkEntry(
            container,
            placeholder_text="e.g. important, exam, chapter-1",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY),
            fg_color=Colors.BG_SECONDARY,
            border_color=Colors.BORDER,
            text_color=Colors.TEXT_PRIMARY,
            height=38,
            corner_radius=8
        )
        self.tags_entry.pack(fill="x", pady=(0, 25))
        
        # Buttons
        btn_frame = ctk.CTkFrame(container, fg_color="transparent")
        btn_frame.pack(fill="x", pady=(0, 10))
        
        ctk.CTkButton(
            btn_frame,
            text="Cancel",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY),
            fg_color=Colors.BG_TERTIARY,
            hover_color=Colors.BORDER,
            text_color=Colors.TEXT_PRIMARY,
            height=40,
            corner_radius=8,
            width=120,
            command=self.destroy
        ).pack(side="right", padx=(10, 0))
        
        ctk.CTkButton(
            btn_frame,
            text="Save Note",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY, "bold"),
            fg_color=Colors.ACCENT_PRIMARY,
            hover_color=Colors.ACCENT_HOVER,
            text_color="#FFFFFF",
            height=40,
            corner_radius=8,
            width=120,
            command=self._on_save
        ).pack(side="right")
    
    def _populate(self, note: Dict):
        """Pre-fill fields when editing"""
        self.title_entry.insert(0, note.get('title', ''))
        
        content = note.get('content', '')
        if content:
            self.content_textbox.insert("1.0", content)
        
        # Set subject
        subject_name = note.get('subject_name')
        if subject_name:
            self.subject_dropdown.set(subject_name)
        
        # Set tags
        tags = note.get('tags', [])
        if tags:
            tag_names = [t['name'] if isinstance(t, dict) else str(t) for t in tags]
            self.tags_entry.insert(0, ", ".join(tag_names))
    
    def _on_save(self):
        """Handle save button click"""
        title = self.title_entry.get().strip()
        
        if not title:
            self.title_entry.configure(border_color=Colors.ERROR)
            return
        
        content = self.content_textbox.get("1.0", "end-1c").strip()
        
        # Get subject ID
        subject_name = self.subject_dropdown.get()
        subject_id = self.subject_map.get(subject_name) if subject_name != "None" else None
        
        # Parse tags
        tags_text = self.tags_entry.get().strip()
        tags = [t.strip() for t in tags_text.split(",") if t.strip()] if tags_text else []
        
        data = {
            'title': title,
            'content': content,
            'subject_id': subject_id,
            'tags': tags
        }
        
        if self.on_save:
            note_id = self.note.get('id') if self.note else None
            self.on_save(data, note_id)
        
        self.destroy()
