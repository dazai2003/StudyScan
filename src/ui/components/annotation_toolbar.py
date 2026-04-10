"""
Annotation Toolbar Component
Floating toolbar for text annotations (highlights, notes, markers)
"""

import customtkinter as ctk
from typing import Callable, Optional
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))
from config import Colors, Fonts
from src.database.models import AnnotationModel


class AnnotationToolbar(ctk.CTkToplevel):
    """Floating toolbar for annotation actions"""
    
    # Highlight colors
    HIGHLIGHT_COLORS = [
        ("#FEF08A", "Yellow"),
        ("#BBF7D0", "Green"),  
        ("#BFDBFE", "Blue"),
        ("#FBCFE8", "Pink")
    ]
    
    def __init__(self, parent, x: int, y: int,
                 on_highlight: Optional[Callable] = None,
                 on_add_note: Optional[Callable] = None,
                 on_mark_important: Optional[Callable] = None,
                 on_summarize: Optional[Callable] = None,
                 on_close: Optional[Callable] = None):
        super().__init__(parent)
        
        self.on_highlight = on_highlight
        self.on_add_note = on_add_note
        self.on_mark_important = on_mark_important
        self.on_summarize = on_summarize
        self.on_close_callback = on_close
        
        # Window setup - borderless floating toolbar
        self.overrideredirect(True)
        self.configure(fg_color=Colors.CARD)
        self.attributes("-topmost", True)
        
        # Position near selection
        self.geometry(f"+{x}+{y}")
        
        self._create_widgets()
        
        # Close on click outside
        self.bind("<FocusOut>", self._on_focus_out)
    
    def _create_widgets(self):
        """Create toolbar widgets"""
        
        # Main container with border effect
        container = ctk.CTkFrame(
            self,
            fg_color=Colors.CARD,
            corner_radius=10
        )
        container.pack(padx=2, pady=2)
        
        toolbar = ctk.CTkFrame(container, fg_color="transparent")
        toolbar.pack(padx=8, pady=6)
        
        # Highlight color buttons
        for color, name in self.HIGHLIGHT_COLORS:
            btn = ctk.CTkButton(
                toolbar,
                text="",
                fg_color=color,
                hover_color=color,
                width=24,
                height=24,
                corner_radius=4,
                command=lambda c=color: self._highlight(c)
            )
            btn.pack(side="left", padx=2)
            
            # Tooltip on hover
            btn.bind("<Enter>", lambda e, n=name: self._show_tooltip(e, n))
        
        # Separator
        sep = ctk.CTkFrame(toolbar, fg_color=Colors.BORDER, width=1, height=20)
        sep.pack(side="left", padx=6)
        
        # Add note button
        note_btn = ctk.CTkButton(
            toolbar,
            text="📝",
            font=(Fonts.FAMILY, 14),
            fg_color="transparent",
            hover_color=Colors.BG_TERTIARY,
            text_color=Colors.TEXT_PRIMARY,
            width=28,
            height=24,
            corner_radius=4,
            command=self._add_note
        )
        note_btn.pack(side="left", padx=2)
        
        # Mark important button
        star_btn = ctk.CTkButton(
            toolbar,
            text="⭐",
            font=(Fonts.FAMILY, 14),
            fg_color="transparent",
            hover_color=Colors.WARNING,
            text_color=Colors.TEXT_PRIMARY,
            width=28,
            height=24,
            corner_radius=4,
            command=self._mark_important
        )
        star_btn.pack(side="left", padx=2)
        
        # Summarize button
        summarize_btn = ctk.CTkButton(
            toolbar,
            text="✨",
            font=(Fonts.FAMILY, 14),
            fg_color="transparent",
            hover_color=Colors.ACCENT_SECONDARY,
            text_color=Colors.TEXT_PRIMARY,
            width=28,
            height=24,
            corner_radius=4,
            command=self._summarize
        )
        summarize_btn.pack(side="left", padx=2)
        
        # Close button
        close_btn = ctk.CTkButton(
            toolbar,
            text="✕",
            font=(Fonts.FAMILY, 12),
            fg_color="transparent",
            hover_color=Colors.ERROR,
            text_color=Colors.TEXT_MUTED,
            width=20,
            height=20,
            corner_radius=4,
            command=self._close
        )
        close_btn.pack(side="left", padx=(6, 0))
    
    def _show_tooltip(self, event, text: str):
        """Show tooltip on hover"""
        # Simple tooltip implementation could be added here
        pass
    
    def _highlight(self, color: str):
        """Apply highlight with color"""
        if self.on_highlight:
            self.on_highlight(color)
        self._close()
    
    def _add_note(self):
        """Open add note dialog"""
        if self.on_add_note:
            self.on_add_note()
        self._close()
    
    def _mark_important(self):
        """Mark selection as important"""
        if self.on_mark_important:
            self.on_mark_important()
        self._close()
    
    def _summarize(self):
        """Summarize selected text"""
        if self.on_summarize:
            self.on_summarize()
        self._close()
    
    def _on_focus_out(self, event):
        """Handle focus lost"""
        # Small delay to allow button clicks to register
        self.after(100, self._check_focus)
    
    def _check_focus(self):
        """Check if should close"""
        try:
            if not self.focus_get():
                self._close()
        except:
            self._close()
    
    def _close(self):
        """Close toolbar"""
        if self.on_close_callback:
            self.on_close_callback()
        self.destroy()


class InlineNotePopup(ctk.CTkToplevel):
    """Popup for adding inline notes to annotations"""
    
    def __init__(self, parent, x: int, y: int, 
                 on_save: Optional[Callable] = None,
                 existing_content: str = ""):
        super().__init__(parent)
        
        self.on_save = on_save
        
        # Window setup
        self.title("Add Note")
        self.geometry(f"300x150+{x}+{y}")
        self.configure(fg_color=Colors.BG_PRIMARY)
        self.attributes("-topmost", True)
        
        self.transient(parent)
        self.grab_set()
        
        self._create_widgets(existing_content)
    
    def _create_widgets(self, existing_content: str):
        """Create popup widgets"""
        
        container = ctk.CTkFrame(self, fg_color="transparent")
        container.pack(fill="both", expand=True, padx=15, pady=15)
        
        # Text input
        self.note_text = ctk.CTkTextbox(
            container,
            font=(Fonts.FAMILY, Fonts.SIZE_BODY),
            fg_color=Colors.BG_SECONDARY,
            text_color=Colors.TEXT_PRIMARY,
            corner_radius=8,
            height=70
        )
        self.note_text.pack(fill="both", expand=True)
        
        if existing_content:
            self.note_text.insert("1.0", existing_content)
        
        # Buttons
        btn_frame = ctk.CTkFrame(container, fg_color="transparent")
        btn_frame.pack(fill="x", pady=(10, 0))
        
        ctk.CTkButton(
            btn_frame,
            text="Cancel",
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
            fg_color=Colors.BG_TERTIARY,
            hover_color=Colors.BORDER,
            text_color=Colors.TEXT_SECONDARY,
            corner_radius=6,
            height=30,
            width=80,
            command=self.destroy
        ).pack(side="left")
        
        ctk.CTkButton(
            btn_frame,
            text="Save",
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL, "bold"),
            fg_color=Colors.ACCENT_PRIMARY,
            hover_color=Colors.ACCENT_HOVER,
            text_color=Colors.TEXT_PRIMARY,
            corner_radius=6,
            height=30,
            width=80,
            command=self._save
        ).pack(side="right")
    
    def _save(self):
        """Save the note"""
        content = self.note_text.get("1.0", "end-1c").strip()
        if self.on_save and content:
            self.on_save(content)
        self.destroy()
