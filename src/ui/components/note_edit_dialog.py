"""
Note Edit Dialog
Modal for editing note metadata (title, subject, tags)
"""

import customtkinter as ctk
from tkinter import messagebox
from typing import Callable, Optional, List
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))
from config import Colors, Fonts
from src.database.models import NoteModel, SubjectModel, TagModel


class NoteEditDialog(ctk.CTkToplevel):
    """Dialog for editing note metadata"""
    
    def __init__(self, parent, note_id: int, on_save: Optional[Callable] = None):
        super().__init__(parent)
        
        self.note_id = note_id
        self.on_save = on_save
        self.note = NoteModel.get_by_id(note_id)
        
        if not self.note:
            messagebox.showerror("Error", "Note not found")
            self.destroy()
            return
        
        # Window setup
        self.title("Edit Note")
        self.geometry("500x450")
        self.configure(fg_color=Colors.BG_PRIMARY)
        
        # Make modal
        self.transient(parent)
        self.grab_set()
        
        # Center on parent
        self.update_idletasks()
        x = parent.winfo_x() + (parent.winfo_width() - 500) // 2
        y = parent.winfo_y() + (parent.winfo_height() - 450) // 2
        self.geometry(f"+{x}+{y}")
        
        self._create_widgets()
        self._populate_fields()
    
    def _create_widgets(self):
        """Create dialog widgets"""
        
        # Scrollable container
        scroll = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            scrollbar_button_color=Colors.BORDER
        )
        scroll.pack(fill="both", expand=True, padx=20, pady=15)
        
        # Title
        ctk.CTkLabel(
            scroll,
            text="✏️ Edit Note",
            font=(Fonts.FAMILY, Fonts.SIZE_HEADER_2, "bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack(anchor="w", pady=(0, 20))
        
        # Note Title Field
        ctk.CTkLabel(
            scroll,
            text="Title",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY, "bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack(anchor="w", pady=(0, 5))
        
        self.title_entry = ctk.CTkEntry(
            scroll,
            font=(Fonts.FAMILY, Fonts.SIZE_BODY),
            fg_color=Colors.BG_SECONDARY,
            border_color=Colors.BORDER,
            text_color=Colors.TEXT_PRIMARY,
            corner_radius=8,
            height=40
        )
        self.title_entry.pack(fill="x", pady=(0, 15))
        
        # Subject Field
        ctk.CTkLabel(
            scroll,
            text="Subject",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY, "bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack(anchor="w", pady=(0, 5))
        
        subjects = SubjectModel.get_all()
        subject_names = ["(No Subject)"] + [s['name'] for s in subjects]
        self.subject_map = {s['name']: s['id'] for s in subjects}
        self.subject_map_reverse = {s['id']: s['name'] for s in subjects}
        
        self.subject_dropdown = ctk.CTkComboBox(
            scroll,
            values=subject_names,
            font=(Fonts.FAMILY, Fonts.SIZE_BODY),
            fg_color=Colors.BG_SECONDARY,
            border_color=Colors.BORDER,
            button_color=Colors.ACCENT_PRIMARY,
            dropdown_fg_color=Colors.BG_SECONDARY,
            text_color=Colors.TEXT_PRIMARY,
            corner_radius=8,
            height=40
        )
        self.subject_dropdown.pack(fill="x", pady=(0, 15))
        
        # Tags Field
        ctk.CTkLabel(
            scroll,
            text="Tags (comma-separated)",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY, "bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack(anchor="w", pady=(0, 5))
        
        self.tags_entry = ctk.CTkEntry(
            scroll,
            font=(Fonts.FAMILY, Fonts.SIZE_BODY),
            fg_color=Colors.BG_SECONDARY,
            border_color=Colors.BORDER,
            text_color=Colors.TEXT_PRIMARY,
            placeholder_text="e.g. important, exam, chapter1",
            corner_radius=8,
            height=40
        )
        self.tags_entry.pack(fill="x", pady=(0, 15))
        
        # Existing tags hint
        all_tags = TagModel.get_all()
        if all_tags:
            tag_names = [t['name'] for t in all_tags[:10]]
            hint_text = f"Existing tags: {', '.join(tag_names)}"
            ctk.CTkLabel(
                scroll,
                text=hint_text,
                font=(Fonts.FAMILY, Fonts.SIZE_CAPTION),
                text_color=Colors.TEXT_MUTED,
                wraplength=400
            ).pack(anchor="w", pady=(0, 15))
        
        # Favorite Toggle
        self.favorite_var = ctk.BooleanVar(value=False)
        self.favorite_check = ctk.CTkCheckBox(
            scroll,
            text="⭐ Mark as Favorite",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY),
            fg_color=Colors.WARNING,
            hover_color=Colors.WARNING,
            text_color=Colors.TEXT_PRIMARY,
            variable=self.favorite_var
        )
        self.favorite_check.pack(anchor="w", pady=(0, 20))
        
        # Buttons
        btn_frame = ctk.CTkFrame(scroll, fg_color="transparent")
        btn_frame.pack(fill="x", pady=(10, 0))
        
        ctk.CTkButton(
            btn_frame,
            text="Cancel",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY),
            fg_color=Colors.BG_TERTIARY,
            hover_color=Colors.BORDER,
            text_color=Colors.TEXT_SECONDARY,
            corner_radius=8,
            height=40,
            width=100,
            command=self.destroy
        ).pack(side="left")
        
        ctk.CTkButton(
            btn_frame,
            text="💾 Save Changes",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY, "bold"),
            fg_color=Colors.ACCENT_PRIMARY,
            hover_color=Colors.ACCENT_HOVER,
            text_color=Colors.TEXT_PRIMARY,
            corner_radius=8,
            height=40,
            width=140,
            command=self._save
        ).pack(side="right")
    
    def _populate_fields(self):
        """Populate fields with current note data"""
        # Title
        self.title_entry.insert(0, self.note.get('title', ''))
        
        # Subject
        subject_id = self.note.get('subject_id')
        if subject_id and subject_id in self.subject_map_reverse:
            self.subject_dropdown.set(self.subject_map_reverse[subject_id])
        else:
            self.subject_dropdown.set("(No Subject)")
        
        # Tags
        tags = self.note.get('tags', [])
        if tags:
            tag_names = [t['name'] if isinstance(t, dict) else str(t) for t in tags]
            self.tags_entry.insert(0, ", ".join(tag_names))
        
        # Favorite
        self.favorite_var.set(bool(self.note.get('is_favorite', 0)))
    
    def _save(self):
        """Save changes to the note"""
        title = self.title_entry.get().strip()
        
        if not title:
            messagebox.showerror("Error", "Title cannot be empty")
            return
        
        # Get subject
        subject_name = self.subject_dropdown.get()
        subject_id = self.subject_map.get(subject_name) if subject_name != "(No Subject)" else None
        
        # Get tags
        tags_text = self.tags_entry.get().strip()
        tag_ids = []
        if tags_text:
            tag_names = [t.strip() for t in tags_text.split(",") if t.strip()]
            for tag_name in tag_names:
                tag_id = TagModel.get_or_create(tag_name)
                tag_ids.append(tag_id)
        
        # Update note
        NoteModel.update(
            self.note_id,
            title=title,
            subject_id=subject_id,
            is_favorite=1 if self.favorite_var.get() else 0
        )
        
        # Update tags
        NoteModel.update_tags(self.note_id, tag_ids)
        
        messagebox.showinfo("Success", "Note updated successfully!")
        
        if self.on_save:
            self.on_save()
        
        self.destroy()
