"""
Subjects Screen
Subject management with color customization
"""

import customtkinter as ctk
from typing import Callable, Optional
from tkinter import messagebox

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))
from config import Colors, Fonts, SUBJECT_COLORS
from src.database.models import SubjectModel


class SubjectDialog(ctk.CTkToplevel):
    """Dialog for creating/editing subjects"""
    
    def __init__(self, parent, subject: dict = None, on_save: Optional[Callable] = None):
        super().__init__(parent)
        
        self.subject = subject
        self.on_save = on_save
        self.selected_color = subject.get('color', SUBJECT_COLORS[0]) if subject else SUBJECT_COLORS[0]
        self.selected_icon = subject.get('icon', '📚') if subject else '📚'
        
        # Window setup
        self.title("Edit Subject" if subject else "New Subject")
        self.geometry("450x450")
        self.minsize(400, 350)
        self.configure(fg_color=Colors.BG_PRIMARY)
        
        # Make modal
        self.transient(parent)
        self.grab_set()
        
        # Center on parent
        self.update_idletasks()
        x = parent.winfo_x() + (parent.winfo_width() - 450) // 2
        y = parent.winfo_y() + (parent.winfo_height() - 450) // 2
        self.geometry(f"+{x}+{y}")
        
        self._create_widgets()
        
        if subject:
            self._populate_fields()
    
    def _create_widgets(self):
        """Create dialog widgets with scrollable content"""
        
        scroll_frame = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            scrollbar_button_color=Colors.BG_TERTIARY,
            scrollbar_button_hover_color=Colors.BORDER
        )
        scroll_frame.pack(fill="both", expand=True, padx=20, pady=15)
        
        container = ctk.CTkFrame(scroll_frame, fg_color="transparent")
        container.pack(fill="both", expand=True, padx=10)
        
        # Title
        ctk.CTkLabel(
            container,
            text="Edit Subject" if self.subject else "Create New Subject",
            font=(Fonts.FAMILY, Fonts.SIZE_HEADER_2, "bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack(anchor="w", pady=(0, 20))
        
        # Name field
        ctk.CTkLabel(
            container,
            text="Subject Name",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY, "bold"),
            text_color=Colors.TEXT_SECONDARY
        ).pack(anchor="w", pady=(0, 5))
        
        self.name_entry = ctk.CTkEntry(
            container,
            placeholder_text="e.g., Mathematics, Physics",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY),
            fg_color=Colors.BG_SECONDARY,
            border_color=Colors.BORDER,
            text_color=Colors.TEXT_PRIMARY,
            corner_radius=10,
            height=45
        )
        self.name_entry.pack(fill="x", pady=(0, 15))
        
        # Icon selection
        ctk.CTkLabel(
            container,
            text="Icon",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY, "bold"),
            text_color=Colors.TEXT_SECONDARY
        ).pack(anchor="w", pady=(0, 5))
        
        icons_frame = ctk.CTkFrame(container, fg_color="transparent")
        icons_frame.pack(fill="x", pady=(0, 15))
        
        icons = ['📚', '📖', '📝', '🔬', '🧪', '📊', '🎨', '🌍', '💻', '🎵', '⚽', '📐']
        self.icon_buttons = []
        
        for i, icon in enumerate(icons):
            btn = ctk.CTkButton(
                icons_frame,
                text=icon,
                font=(Fonts.FAMILY, 20),
                fg_color=Colors.BG_TERTIARY if icon != self.selected_icon else Colors.ACCENT_PRIMARY,
                hover_color=Colors.BORDER,
                corner_radius=8,
                width=40,
                height=40,
                command=lambda ic=icon: self._select_icon(ic)
            )
            btn.grid(row=0, column=i, padx=2)
            self.icon_buttons.append((icon, btn))
        
        # Color selection
        ctk.CTkLabel(
            container,
            text="Color",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY, "bold"),
            text_color=Colors.TEXT_SECONDARY
        ).pack(anchor="w", pady=(0, 5))
        
        colors_frame = ctk.CTkFrame(container, fg_color="transparent")
        colors_frame.pack(fill="x", pady=(0, 15))
        
        self.color_buttons = []
        for i, color in enumerate(SUBJECT_COLORS):
            btn = ctk.CTkButton(
                colors_frame,
                text="✓" if color == self.selected_color else "",
                font=(Fonts.FAMILY, 14),
                fg_color=color,
                hover_color=color,
                text_color=Colors.TEXT_PRIMARY,
                corner_radius=8,
                width=35,
                height=35,
                command=lambda c=color: self._select_color(c)
            )
            btn.grid(row=0, column=i, padx=2)
            self.color_buttons.append((color, btn))
        
        # Description field
        ctk.CTkLabel(
            container,
            text="Description (optional)",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY, "bold"),
            text_color=Colors.TEXT_SECONDARY
        ).pack(anchor="w", pady=(0, 5))
        
        self.desc_entry = ctk.CTkEntry(
            container,
            placeholder_text="Brief description...",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY),
            fg_color=Colors.BG_SECONDARY,
            border_color=Colors.BORDER,
            text_color=Colors.TEXT_PRIMARY,
            corner_radius=10,
            height=40
        )
        self.desc_entry.pack(fill="x", pady=(0, 20))
        
        # Buttons
        btn_frame = ctk.CTkFrame(container, fg_color="transparent")
        btn_frame.pack(fill="x")
        
        ctk.CTkButton(
            btn_frame,
            text="Cancel",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY),
            fg_color=Colors.BG_TERTIARY,
            hover_color=Colors.BORDER,
            text_color=Colors.TEXT_SECONDARY,
            corner_radius=10,
            height=45,
            width=100,
            command=self.destroy
        ).pack(side="left")
        
        ctk.CTkButton(
            btn_frame,
            text="Save",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY, "bold"),
            fg_color=Colors.ACCENT_PRIMARY,
            hover_color=Colors.ACCENT_HOVER,
            text_color=Colors.TEXT_PRIMARY,
            corner_radius=10,
            height=45,
            width=100,
            command=self._save
        ).pack(side="right")
    
    def _select_color(self, color: str):
        """Select a color"""
        self.selected_color = color
        for c, btn in self.color_buttons:
            btn.configure(text="✓" if c == color else "")
    
    def _select_icon(self, icon: str):
        """Select an icon"""
        self.selected_icon = icon
        for ic, btn in self.icon_buttons:
            btn.configure(
                fg_color=Colors.ACCENT_PRIMARY if ic == icon else Colors.BG_TERTIARY
            )
    
    def _populate_fields(self):
        """Populate fields with existing subject data"""
        if not self.subject:
            return
        
        self.name_entry.insert(0, self.subject.get('name', ''))
        self.desc_entry.insert(0, self.subject.get('description', ''))
    
    def _save(self):
        """Save the subject"""
        name = self.name_entry.get().strip()
        
        if not name:
            messagebox.showerror("Error", "Please enter a subject name.")
            return
        
        data = {
            'name': name,
            'color': self.selected_color,
            'icon': self.selected_icon,
            'description': self.desc_entry.get().strip()
        }
        
        if self.on_save:
            self.on_save(data, self.subject.get('id') if self.subject else None)
        
        self.destroy()


class SubjectCard(ctk.CTkFrame):
    """Card for displaying a subject"""
    
    def __init__(self, parent, subject: dict, 
                 on_edit: Optional[Callable] = None,
                 on_delete: Optional[Callable] = None, **kwargs):
        
        super().__init__(
            parent,
            fg_color=Colors.CARD,
            corner_radius=16,
            border_width=2,
            border_color=subject.get('color', Colors.ACCENT_PRIMARY),
            **kwargs
        )
        
        self.subject = subject
        self.on_edit = on_edit
        self.on_delete = on_delete
        
        self._create_widgets()
    
    def _create_widgets(self):
        """Create card widgets"""
        
        content = ctk.CTkFrame(self, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Icon and name
        header = ctk.CTkFrame(content, fg_color="transparent")
        header.pack(fill="x")
        
        # Icon with colored background
        icon_bg = ctk.CTkFrame(
            header,
            fg_color=self.subject.get('color', Colors.ACCENT_PRIMARY),
            corner_radius=12,
            width=50,
            height=50
        )
        icon_bg.pack(side="left")
        icon_bg.pack_propagate(False)
        
        ctk.CTkLabel(
            icon_bg,
            text=self.subject.get('icon', '📚'),
            font=(Fonts.FAMILY, 24)
        ).place(relx=0.5, rely=0.5, anchor="center")
        
        # Name
        ctk.CTkLabel(
            header,
            text=self.subject.get('name', 'Untitled'),
            font=(Fonts.FAMILY, Fonts.SIZE_HEADER_3, "bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack(side="left", padx=(15, 0))
        
        # Description
        desc = self.subject.get('description', '')
        if desc:
            ctk.CTkLabel(
                content,
                text=desc,
                font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
                text_color=Colors.TEXT_SECONDARY,
                wraplength=200,
                anchor="w"
            ).pack(fill="x", pady=(10, 0), anchor="w")
        
        # Stats
        stats_frame = ctk.CTkFrame(content, fg_color="transparent")
        stats_frame.pack(fill="x", pady=(15, 0))
        
        note_count = self.subject.get('note_count', 0)
        ctk.CTkLabel(
            stats_frame,
            text=f"📝 {note_count} notes",
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
            text_color=Colors.TEXT_MUTED
        ).pack(side="left")
        
        # Actions
        actions_frame = ctk.CTkFrame(stats_frame, fg_color="transparent")
        actions_frame.pack(side="right")
        
        if self.on_delete:
            ctk.CTkButton(
                actions_frame,
                text="🗑",
                font=(Fonts.FAMILY, 14),
                fg_color="transparent",
                hover_color=Colors.ERROR,
                text_color=Colors.TEXT_MUTED,
                width=32,
                height=32,
                corner_radius=6,
                command=lambda: self.on_delete(self.subject['id'])
            ).pack(side="right")
        
        if self.on_edit:
            ctk.CTkButton(
                actions_frame,
                text="✏️",
                font=(Fonts.FAMILY, 14),
                fg_color="transparent",
                hover_color=Colors.BORDER,
                text_color=Colors.TEXT_MUTED,
                width=32,
                height=32,
                corner_radius=6,
                command=lambda: self.on_edit(self.subject['id'])
            ).pack(side="right", padx=(0, 5))


class SubjectsScreen(ctk.CTkFrame):
    """Subjects management screen"""
    
    def __init__(self, parent, on_refresh_sidebar: Optional[Callable] = None, **kwargs):
        super().__init__(parent, fg_color=Colors.BG_PRIMARY, **kwargs)
        
        self.on_refresh_sidebar = on_refresh_sidebar
        
        self._create_widgets()
        self.refresh_subjects()
    
    def _create_widgets(self):
        """Create screen widgets"""
        
        # Header
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=30, pady=(20, 0))
        
        ctk.CTkLabel(
            header,
            text="My Subjects",
            font=(Fonts.FAMILY, Fonts.SIZE_HEADER_1, "bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack(side="left")
        
        ctk.CTkButton(
            header,
            text="+ New Subject",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY, "bold"),
            fg_color=Colors.ACCENT_PRIMARY,
            hover_color=Colors.ACCENT_HOVER,
            text_color=Colors.TEXT_PRIMARY,
            corner_radius=10,
            height=42,
            width=140,
            command=self._show_create_dialog
        ).pack(side="right")
        
        # Subtitle
        ctk.CTkLabel(
            self,
            text="Organize your notes by subject for better study management.",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY),
            text_color=Colors.TEXT_SECONDARY
        ).pack(padx=30, pady=(10, 20), anchor="w")
        
        # Subjects grid
        self.subjects_scroll = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            scrollbar_button_color=Colors.BORDER,
            scrollbar_button_hover_color=Colors.ACCENT_PRIMARY
        )
        self.subjects_scroll.pack(fill="both", expand=True, padx=30, pady=(0, 20))
        
        self.subjects_scroll.grid_columnconfigure((0, 1, 2), weight=1, uniform="subjects")
    
    def _show_create_dialog(self):
        """Show create subject dialog"""
        dialog = SubjectDialog(self.winfo_toplevel(), on_save=self._save_subject)
        self.wait_window(dialog)
    
    def _show_edit_dialog(self, subject_id: int):
        """Show edit subject dialog"""
        subject = SubjectModel.get_by_id(subject_id)
        if subject:
            dialog = SubjectDialog(self.winfo_toplevel(), subject=subject, on_save=self._save_subject)
            self.wait_window(dialog)
    
    def _save_subject(self, data: dict, subject_id: int = None):
        """Save subject"""
        if subject_id:
            SubjectModel.update(subject_id, **data)
        else:
            SubjectModel.create(**data)
        
        self.refresh_subjects()
        
        if self.on_refresh_sidebar:
            self.on_refresh_sidebar()
    
    def _delete_subject(self, subject_id: int):
        """Delete a subject"""
        if messagebox.askyesno("Delete Subject", 
                               "Are you sure? Notes in this subject will be kept but unassigned."):
            SubjectModel.delete(subject_id)
            self.refresh_subjects()
            
            if self.on_refresh_sidebar:
                self.on_refresh_sidebar()
    
    def refresh_subjects(self):
        """Refresh subjects display"""
        for widget in self.subjects_scroll.winfo_children():
            widget.destroy()
        
        subjects = SubjectModel.get_all()
        
        if not subjects:
            from src.ui.components.state_viewer import StateViewer
            
            self.state_viewer = StateViewer(self.subjects_scroll)
            self.state_viewer.grid(row=0, column=0, columnspan=3, sticky="nsew", pady=50)
            
            self.state_viewer.show_empty(
                title="No Subjects Yet",
                description="Create your first subject to organize your notes effectively.",
                action_text="Create Subject",
                action_command=self._show_create_dialog
            )
            return
        
        for i, subject in enumerate(subjects):
            row = i // 3
            col = i % 3
            
            card = SubjectCard(
                self.subjects_scroll,
                subject=subject,
                on_edit=self._show_edit_dialog,
                on_delete=self._delete_subject
            )
            card.grid(row=row, column=col, padx=8, pady=8, sticky="nsew")
