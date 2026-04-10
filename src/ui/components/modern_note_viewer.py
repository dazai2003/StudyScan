"""
Modern Note Viewer
3-panel layout with structure navigation, reading area, and intelligence panel
"""

import customtkinter as ctk
from tkinter import messagebox
from typing import Callable, Optional, List, Dict
from pathlib import Path
from PIL import Image, ImageTk
import re

import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))
from config import Colors, Fonts


class ModernNoteViewer(ctk.CTkToplevel):
    """Modern 3-panel note viewer with full user control"""
    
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
        self.sections: List[Dict] = []
        self.font_size = 16
        self.theme = "dark"
        self.left_panel_visible = True
        self.right_panel_visible = True
        self.is_maximized = False
        
        # Window setup
        self.title("StudyScan Reader")
        self.geometry("1300x850")
        self.configure(fg_color=Colors.BG_PRIMARY)
        
        # Center on screen
        self.update_idletasks()
        screen_w = self.winfo_screenwidth()
        screen_h = self.winfo_screenheight()
        x = (screen_w - 1300) // 2
        y = (screen_h - 850) // 2
        self.geometry(f"+{x}+{y}")
        
        self.minsize(1000, 700)
        self.transient(parent)
        self.grab_set()
        
        self._create_layout()
        self._load_note(note_id)
        self._start_tracking()
        
        # Keyboard shortcuts
        self.bind("<Escape>", lambda e: self._on_close())
        self.bind("<F11>", lambda e: self._toggle_maximize())
        self.bind("<Control-plus>", lambda e: self._increase_font())
        self.bind("<Control-minus>", lambda e: self._decrease_font())
        self.bind("<Control-f>", lambda e: self._focus_search())
        self.bind("<Left>", lambda e: self._navigate_prev())
        self.bind("<Right>", lambda e: self._navigate_next())
        
        self.protocol("WM_DELETE_WINDOW", self._on_close)
    
    def _create_layout(self):
        """Create the 3-panel layout"""
        
        # Top Bar
        self._create_top_bar()
        
        # Main container with 3 panels
        self.main_container = ctk.CTkFrame(self, fg_color="transparent")
        self.main_container.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        
        # Configure grid
        self.main_container.grid_columnconfigure(0, weight=0, minsize=250)  # Left panel
        self.main_container.grid_columnconfigure(1, weight=1, minsize=400)  # Center panel
        self.main_container.grid_columnconfigure(2, weight=0, minsize=280)  # Right panel
        self.main_container.grid_rowconfigure(0, weight=1)
        
        # Create panels
        self._create_left_panel()
        self._create_center_panel()
        self._create_right_panel()
    
    def _create_top_bar(self):
        """Create top control bar"""
        top_bar = ctk.CTkFrame(self, fg_color=Colors.BG_SECONDARY, height=60, corner_radius=0)
        top_bar.pack(fill="x")
        top_bar.pack_propagate(False)
        
        content = ctk.CTkFrame(top_bar, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=15, pady=8)
        
        # Left section - Back & Title
        left = ctk.CTkFrame(content, fg_color="transparent")
        left.pack(side="left", fill="y")
        
        ctk.CTkButton(
            left,
            text="← Back",
            font=(Fonts.FAMILY, 14),
            fg_color="transparent",
            hover_color=Colors.BG_TERTIARY,
            text_color=Colors.TEXT_SECONDARY,
            width=70,
            height=36,
            corner_radius=8,
            command=self._on_close
        ).pack(side="left")
        
        # Toggle panels
        self.left_toggle = ctk.CTkButton(
            left,
            text="☰",
            font=(Fonts.FAMILY, 16),
            fg_color="transparent",
            hover_color=Colors.BG_TERTIARY,
            text_color=Colors.TEXT_SECONDARY,
            width=40,
            height=36,
            corner_radius=8,
            command=self._toggle_left_panel
        )
        self.left_toggle.pack(side="left", padx=5)
        
        self.title_label = ctk.CTkLabel(
            left,
            text="",
            font=(Fonts.FAMILY, 18, "bold"),
            text_color=Colors.TEXT_PRIMARY
        )
        self.title_label.pack(side="left", padx=15)
        
        # View Toggle Button (Text/Image) - Hidden by default
        self.view_toggle_btn = ctk.CTkButton(
            left,
            text="👁️ Show Text",
            font=(Fonts.FAMILY, 12),
            fg_color=Colors.ACCENT_SECONDARY,
            hover_color="#0891b2",
            text_color=Colors.TEXT_PRIMARY,
            width=100,
            height=32,
            corner_radius=8,
            command=self._toggle_view_mode
        )
        # It will be packed when needed in _load_note
        
        # Center section - Search
        center = ctk.CTkFrame(content, fg_color="transparent")
        center.pack(side="left", expand=True, fill="x", padx=20)
        
        self.search_entry = ctk.CTkEntry(
            center,
            placeholder_text="🔍 Search in note...",
            font=(Fonts.FAMILY, 14),
            fg_color=Colors.BG_TERTIARY,
            border_color=Colors.BORDER,
            text_color=Colors.TEXT_PRIMARY,
            corner_radius=20,
            height=38,
            width=300
        )
        self.search_entry.pack(side="left")
        self.search_entry.bind("<Return>", lambda e: self._search())
        
        # Right section - Controls
        right = ctk.CTkFrame(content, fg_color="transparent")
        right.pack(side="right", fill="y")
        
        # Font size controls
        font_frame = ctk.CTkFrame(right, fg_color=Colors.BG_TERTIARY, corner_radius=8)
        font_frame.pack(side="left", padx=5)
        
        ctk.CTkButton(
            font_frame,
            text="A-",
            font=(Fonts.FAMILY, 12),
            fg_color="transparent",
            hover_color=Colors.BORDER,
            text_color=Colors.TEXT_SECONDARY,
            width=32,
            height=32,
            corner_radius=6,
            command=self._decrease_font
        ).pack(side="left", padx=2, pady=2)
        
        self.font_label = ctk.CTkLabel(
            font_frame,
            text="16",
            font=(Fonts.FAMILY, 12),
            text_color=Colors.TEXT_SECONDARY,
            width=30
        )
        self.font_label.pack(side="left")
        
        ctk.CTkButton(
            font_frame,
            text="A+",
            font=(Fonts.FAMILY, 12),
            fg_color="transparent",
            hover_color=Colors.BORDER,
            text_color=Colors.TEXT_SECONDARY,
            width=32,
            height=32,
            corner_radius=6,
            command=self._increase_font
        ).pack(side="left", padx=2, pady=2)
        
        # Maximize
        ctk.CTkButton(
            right,
            text="⛶",
            font=(Fonts.FAMILY, 16),
            fg_color="transparent",
            hover_color=Colors.BG_TERTIARY,
            text_color=Colors.TEXT_SECONDARY,
            width=40,
            height=36,
            corner_radius=8,
            command=self._toggle_maximize
        ).pack(side="left", padx=5)
        
        # Toggle right panel
        self.right_toggle = ctk.CTkButton(
            right,
            text="⚡",
            font=(Fonts.FAMILY, 16),
            fg_color="transparent",
            hover_color=Colors.BG_TERTIARY,
            text_color=Colors.TEXT_SECONDARY,
            width=40,
            height=36,
            corner_radius=8,
            command=self._toggle_right_panel
        )
        self.right_toggle.pack(side="left", padx=5)
    
    def _create_left_panel(self):
        """Create left structure panel"""
        self.left_panel = ctk.CTkFrame(
            self.main_container,
            fg_color=Colors.CARD,
            corner_radius=12,
            width=250
        )
        self.left_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 5), pady=0)
        self.left_panel.grid_propagate(False)
        
        # Header
        header = ctk.CTkFrame(self.left_panel, fg_color="transparent")
        header.pack(fill="x", padx=15, pady=15)
        
        ctk.CTkLabel(
            header,
            text="📑 Structure",
            font=(Fonts.FAMILY, 14, "bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack(side="left")
        
        # Sections container
        self.sections_scroll = ctk.CTkScrollableFrame(
            self.left_panel,
            fg_color="transparent",
            scrollbar_button_color=Colors.BORDER,
            scrollbar_button_hover_color=Colors.ACCENT_PRIMARY
        )
        self.sections_scroll.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        
        # Reading progress
        progress_frame = ctk.CTkFrame(self.left_panel, fg_color=Colors.BG_TERTIARY, corner_radius=8)
        progress_frame.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkLabel(
            progress_frame,
            text="📖 Reading Progress",
            font=(Fonts.FAMILY, 11),
            text_color=Colors.TEXT_SECONDARY
        ).pack(padx=10, pady=(8, 5))
        
        self.progress_bar = ctk.CTkProgressBar(
            progress_frame,
            fg_color=Colors.BORDER,
            progress_color=Colors.ACCENT_PRIMARY,
            height=8
        )
        self.progress_bar.pack(fill="x", padx=10, pady=(0, 10))
        self.progress_bar.set(0)
    
    def _create_center_panel(self):
        """Create center reading panel"""
        self.center_panel = ctk.CTkFrame(
            self.main_container,
            fg_color=Colors.CARD,
            corner_radius=12
        )
        self.center_panel.grid(row=0, column=1, sticky="nsew", padx=5, pady=0)
        
        # Edit toolbar (hidden by default)
        self.edit_toolbar = ctk.CTkFrame(self.center_panel, fg_color=Colors.WARNING, height=45, corner_radius=0)
        self.edit_toolbar.pack(fill="x", padx=10, pady=(10, 0))
        self.edit_toolbar.pack_propagate(False)
        
        toolbar_content = ctk.CTkFrame(self.edit_toolbar, fg_color="transparent")
        toolbar_content.pack(fill="both", expand=True, padx=10, pady=5)
        
        ctk.CTkLabel(
            toolbar_content,
            text="✏️ EDITING MODE",
            font=(Fonts.FAMILY, 13, "bold"),
            text_color="#000000"
        ).pack(side="left")
        
        ctk.CTkButton(
            toolbar_content,
            text="❌ Cancel",
            font=(Fonts.FAMILY, 12),
            fg_color="#dc2626",
            hover_color="#b91c1c",
            text_color="#ffffff",
            width=80,
            height=30,
            corner_radius=6,
            command=self._cancel_edit
        ).pack(side="right", padx=(5, 0))
        
        ctk.CTkButton(
            toolbar_content,
            text="💾 Save",
            font=(Fonts.FAMILY, 12, "bold"),
            fg_color="#16a34a",
            hover_color="#15803d",
            text_color="#ffffff",
            width=80,
            height=30,
            corner_radius=6,
            command=self._save_content
        ).pack(side="right")
        
        self.edit_toolbar.pack_forget()  # Hide initially
        
        # Reading area with scrollable text
        self.text_viewer = ctk.CTkTextbox(
            self.center_panel,
            font=(Fonts.FAMILY, self.font_size),
            fg_color=Colors.BG_SECONDARY,
            text_color=Colors.TEXT_PRIMARY,
            corner_radius=12,
            wrap="word",
            padx=25,
            pady=20
        )
        self.text_viewer.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Bind for selection popup
        self.text_viewer.bind("<ButtonRelease-1>", self._on_text_selection)
        self.text_viewer.bind("<B1-Motion>", self._on_text_drag)
        
        # Track scroll for progress
        self.text_viewer.bind("<MouseWheel>", self._on_scroll)
        
        # Navigation footer
        footer = ctk.CTkFrame(self.center_panel, fg_color="transparent", height=50)
        footer.pack(fill="x", padx=10, pady=(0, 10))
        
        self.prev_btn = ctk.CTkButton(
            footer,
            text="← Previous",
            font=(Fonts.FAMILY, 13),
            fg_color=Colors.BG_TERTIARY,
            hover_color=Colors.BORDER,
            text_color=Colors.TEXT_SECONDARY,
            corner_radius=8,
            height=38,
            width=100,
            command=self._navigate_prev
        )
        self.prev_btn.pack(side="left")
        
        self.position_label = ctk.CTkLabel(
            footer,
            text="1 of 1",
            font=(Fonts.FAMILY, 13),
            text_color=Colors.TEXT_MUTED
        )
        self.position_label.pack(side="left", expand=True)
        
        self.next_btn = ctk.CTkButton(
            footer,
            text="Next →",
            font=(Fonts.FAMILY, 13),
            fg_color=Colors.BG_TERTIARY,
            hover_color=Colors.BORDER,
            text_color=Colors.TEXT_SECONDARY,
            corner_radius=8,
            height=38,
            width=100,
            command=self._navigate_next
        )
        self.next_btn.pack(side="right")
    
    def _create_right_panel(self):
        """Create right intelligence panel"""
        self.right_panel = ctk.CTkFrame(
            self.main_container,
            fg_color=Colors.CARD,
            corner_radius=12,
            width=280
        )
        self.right_panel.grid(row=0, column=2, sticky="nsew", padx=(5, 0), pady=0)
        self.right_panel.grid_propagate(False)
        
        # Scrollable content
        scroll = ctk.CTkScrollableFrame(
            self.right_panel,
            fg_color="transparent",
            scrollbar_button_color=Colors.BORDER,
            scrollbar_button_hover_color=Colors.ACCENT_PRIMARY
        )
        scroll.pack(fill="both", expand=True, padx=5, pady=10)
        
        # Quick Actions Section
        self._create_quick_actions(scroll)
        
        # AI Tools Section
        self._create_ai_tools(scroll)
        
        # Revision Section
        self._create_revision_section(scroll)
    
    def _create_quick_actions(self, parent):
        """Create quick actions section"""
        ctk.CTkLabel(
            parent,
            text="⚡ Quick Actions",
            font=(Fonts.FAMILY, 14, "bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack(anchor="w", padx=10, pady=(10, 10))
        
        actions = [
            ("✨ Summarize", Colors.ACCENT_SECONDARY, self._show_summary),
            ("📝 Quiz Me", Colors.WARNING, self._show_quiz),
            ("🃏 Flashcards", Colors.SUCCESS, self._show_flashcards),
            ("❓ Ask Question", Colors.ACCENT_PRIMARY, self._show_qa),
        ]
        
        for text, color, cmd in actions:
            ctk.CTkButton(
                parent,
                text=text,
                font=(Fonts.FAMILY, 13),
                fg_color=color,
                hover_color=color,
                text_color=Colors.TEXT_PRIMARY,
                corner_radius=8,
                height=40,
                command=cmd
            ).pack(fill="x", padx=10, pady=3)
    
    def _create_ai_tools(self, parent):
        """Create AI tools section"""
        ctk.CTkLabel(
            parent,
            text="🤖 AI Tools",
            font=(Fonts.FAMILY, 14, "bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack(anchor="w", padx=10, pady=(20, 10))
        
        tools_frame = ctk.CTkFrame(parent, fg_color=Colors.BG_TERTIARY, corner_radius=10)
        tools_frame.pack(fill="x", padx=10, pady=5)
        
        ctk.CTkLabel(
            tools_frame,
            text="Select text to:",
            font=(Fonts.FAMILY, 12),
            text_color=Colors.TEXT_SECONDARY
        ).pack(anchor="w", padx=12, pady=(10, 5))
        
        hints = ["• Highlight", "• Create flashcard", "• Ask about it", "• Summarize selection"]
        for hint in hints:
            ctk.CTkLabel(
                tools_frame,
                text=hint,
                font=(Fonts.FAMILY, 11),
                text_color=Colors.TEXT_MUTED
            ).pack(anchor="w", padx=20, pady=1)
        
        ctk.CTkLabel(tools_frame, text="").pack(pady=5)  # Spacer
    
    def _create_revision_section(self, parent):
        """Create revision section"""
        ctk.CTkLabel(
            parent,
            text="📚 Revision",
            font=(Fonts.FAMILY, 14, "bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack(anchor="w", padx=10, pady=(20, 10))
        
        revision_frame = ctk.CTkFrame(parent, fg_color=Colors.BG_TERTIARY, corner_radius=10)
        revision_frame.pack(fill="x", padx=10, pady=5)
        
        self.revision_status = ctk.CTkLabel(
            revision_frame,
            text="Not revised yet",
            font=(Fonts.FAMILY, 12),
            text_color=Colors.TEXT_MUTED
        )
        self.revision_status.pack(padx=12, pady=10)
        
        ctk.CTkButton(
            revision_frame,
            text="✓ Mark as Revised",
            font=(Fonts.FAMILY, 12),
            fg_color=Colors.SUCCESS,
            hover_color="#16a34a",
            text_color=Colors.TEXT_PRIMARY,
            corner_radius=8,
            height=36,
            command=self._mark_revised
        ).pack(fill="x", padx=10, pady=(0, 10))
        
        ctk.CTkButton(
            parent,
            text="✏️ Edit Note",
            font=(Fonts.FAMILY, 13),
            fg_color=Colors.ACCENT_PRIMARY,
            hover_color=Colors.ACCENT_HOVER,
            text_color=Colors.TEXT_PRIMARY,
            corner_radius=8,
            height=40,
            command=self._edit_note
        ).pack(fill="x", padx=10, pady=(15, 5))
    
    # === Data Loading ===
    
    def _load_note(self, note_id: int):
        """Load and display a note"""
        from src.database.models import NoteModel, ProgressModel
        
        self.note = NoteModel.get_by_id(note_id)
        
        # Log study activity for recent activity tracking
        if self.note:
            try:
                ProgressModel.create(
                    activity_type='study',
                    note_id=note_id,
                    subject_id=self.note.get('subject_id'),
                    details=f"Viewed note: {self.note.get('title', 'Untitled')}"
                )
            except Exception:
                pass  # Don't fail if progress logging fails
        if not self.note:
            messagebox.showerror("Error", "Note not found")
            self.destroy()
            return
        
        self.note_id = note_id
        self.is_image_note = self.note.get('note_type') == 'image'
        
        # Update title
        self.title_label.configure(text=self.note['title'][:40])
        
        # Update navigation
        self._update_navigation()
        
        # Display content based on note type
        if self.is_image_note:
            # Show toggle button for image notes
            self.view_toggle_btn.pack(side="left", padx=10)
            self.current_view_mode = "image"
            self.view_toggle_btn.configure(text="👁️ Show Text")
            self._display_image_content()
        else:
            self.view_toggle_btn.pack_forget()
            self.current_view_mode = "text"
            self._display_text_content()
        
        # Extract sections
        self._extract_sections()
    
    def _toggle_view_mode(self):
        """Toggle between image and text view for image notes"""
        if not self.is_image_note:
            return
            
        if self.current_view_mode == "image":
            self.current_view_mode = "text"
            self.view_toggle_btn.configure(text="🖼️ Show Image")
            self._display_text_content()
        else:
            self.current_view_mode = "image"
            self.view_toggle_btn.configure(text="👁️ Show Text")
            self._display_image_content()
    
    def _display_text_content(self):
        """Display text note content"""
        # Hide image viewer if exists
        if hasattr(self, 'image_viewer') and self.image_viewer:
            self.image_viewer.pack_forget()
        
        # Show text viewer
        self.text_viewer.pack(fill="both", expand=True, padx=10, pady=10)
        
        content = self.note.get('content', '')
        
        self.text_viewer.configure(state="normal")
        self.text_viewer.delete("1.0", "end")
        
        # If image note has no text (OCR later), show message
        if self.is_image_note and (not content or not content.strip()):
            self.text_viewer.insert("1.0", "No text extracted yet.\n\n")
            # We could add an OCR button here in future
            self.text_viewer.insert("end", "(You can extract text from the image using the AI tools or re-import with 'OCR Now')")
        else:
            self.text_viewer.insert("1.0", content)
            
        self.text_viewer.configure(state="disabled")
        self.is_editing = False
    
    def _display_image_content(self):
        """Display image note with ImageViewerPanel"""
        from .image_viewer_panel import ImageViewerPanel
        
        # Hide text viewer
        self.text_viewer.pack_forget()
        
        # Hide edit toolbar if visible
        if hasattr(self, 'edit_toolbar'):
            self.edit_toolbar.pack_forget()
        
        # Get image path
        image_path = self.note.get('file_path') or self.note.get('original_file_path', '')
        ocr_text = self.note.get('content', '')
        
        # If no image path or file missing, show message in text viewer instead
        import os
        if not image_path or not os.path.exists(image_path):
            self.current_view_mode = "text"
            self.view_toggle_btn.configure(text="🖼️ Show Image", state="disabled")
            self._display_text_content()
            
            # Add specific error message
            self.text_viewer.configure(state="normal")
            self.text_viewer.insert("1.0", f"⚠️ Image not found: {image_path or '(No path set)'}\n\n")
            self.text_viewer.configure(state="disabled")
            return
        
        self.view_toggle_btn.configure(state="normal")
        
        # Create or update image viewer
        if not hasattr(self, 'image_viewer') or not self.image_viewer:
            self.image_viewer = ImageViewerPanel(
                self.center_panel,
                image_path=image_path,
                ocr_text=ocr_text
            )
            # Set callback for OCR updates
            self.image_viewer.set_on_ocr_complete(self._on_ocr_updated)
        else:
            self.image_viewer.load_image(image_path)
            self.image_viewer.set_ocr_text(ocr_text)
        
        self.image_viewer.pack(fill="both", expand=True, padx=10, pady=10)
    
    def _on_ocr_updated(self, new_text: str):
        """Handle OCR text update from image viewer"""
        from src.database.models import NoteModel
        
        # Save updated OCR text
        NoteModel.update_content(self.note_id, new_text)
        self.note['content'] = new_text
        
        # Refresh sections
        self._extract_sections()
    
    def _display_content(self):
        """Display note content (legacy, use type-specific methods)"""
        if hasattr(self, 'is_image_note') and self.is_image_note:
            self._display_image_content()
        else:
            self._display_text_content()
    
    def _extract_sections(self):
        """Extract headings/sections from content"""
        content = self.note.get('content', '')
        
        # Clear existing sections
        for widget in self.sections_scroll.winfo_children():
            widget.destroy()
        
        self.sections = []
        
        # Pattern for headings (lines starting with #, numbers, or ALL CAPS)
        lines = content.split('\n')
        for i, line in enumerate(lines):
            line = line.strip()
            if not line:
                continue
            
            # Detect headings
            is_heading = False
            level = 0
            
            if line.startswith('# '):
                is_heading = True
                level = 1
                line = line[2:]
            elif line.startswith('## '):
                is_heading = True
                level = 2
                line = line[3:]
            elif line.startswith('### '):
                is_heading = True
                level = 3
                line = line[4:]
            elif re.match(r'^[A-Z][A-Z\s]{5,}$', line):
                is_heading = True
                level = 1
            elif re.match(r'^\d+\.\s+[A-Z]', line):
                is_heading = True
                level = 2
            
            if is_heading and len(line) > 2:
                section = {"title": line[:35], "line": i, "level": level}
                self.sections.append(section)
                
                # Create section button
                indent = (level - 1) * 15
                btn = ctk.CTkButton(
                    self.sections_scroll,
                    text=f"{'  ' * (level-1)}{line[:30]}",
                    font=(Fonts.FAMILY, 12),
                    fg_color="transparent",
                    hover_color=Colors.BG_TERTIARY,
                    text_color=Colors.TEXT_SECONDARY,
                    anchor="w",
                    height=32,
                    corner_radius=6,
                    command=lambda l=i: self._jump_to_line(l)
                )
                btn.pack(fill="x", pady=1, padx=(indent, 0))
        
        # If no sections found, create page markers
        if not self.sections:
            lines = content.split('\n')
            # Create page-like sections every 20 lines
            for i in range(0, len(lines), 20):
                page_num = (i // 20) + 1
                ctk.CTkButton(
                    self.sections_scroll,
                    text=f"Page {page_num}",
                    font=(Fonts.FAMILY, 12),
                    fg_color="transparent",
                    hover_color=Colors.BG_TERTIARY,
                    text_color=Colors.TEXT_MUTED,
                    anchor="w",
                    height=28,
                    corner_radius=6,
                    command=lambda l=i: self._jump_to_line(l)
                ).pack(fill="x", pady=1)
    
    def _jump_to_line(self, line_num: int):
        """Jump to specific line in text"""
        self.text_viewer.see(f"{line_num + 1}.0")
    
    # === Panel Toggles ===
    
    def _toggle_left_panel(self):
        """Toggle left panel visibility"""
        if self.left_panel_visible:
            self.left_panel.grid_remove()
            self.left_panel_visible = False
        else:
            self.left_panel.grid()
            self.left_panel_visible = True
    
    def _toggle_right_panel(self):
        """Toggle right panel visibility"""
        if self.right_panel_visible:
            self.right_panel.grid_remove()
            self.right_panel_visible = False
        else:
            self.right_panel.grid()
            self.right_panel_visible = True
    
    def _toggle_maximize(self):
        """Toggle maximize/restore"""
        if self.is_maximized:
            self.state('normal')
            self.is_maximized = False
        else:
            self.state('zoomed')
            self.is_maximized = True
    
    # === Font Controls ===
    
    def _increase_font(self):
        """Increase font size"""
        if self.font_size < 28:
            self.font_size += 2
            self.text_viewer.configure(font=(Fonts.FAMILY, self.font_size))
            self.font_label.configure(text=str(self.font_size))
    
    def _decrease_font(self):
        """Decrease font size"""
        if self.font_size > 12:
            self.font_size -= 2
            self.text_viewer.configure(font=(Fonts.FAMILY, self.font_size))
            self.font_label.configure(text=str(self.font_size))
    
    # === Search ===
    
    def _focus_search(self):
        """Focus search entry"""
        self.search_entry.focus()
    
    def _search(self):
        """Search in note content"""
        query = self.search_entry.get().strip()
        if not query:
            return
        
        # Clear previous highlights
        self.text_viewer.tag_remove("search", "1.0", "end")
        
        # Find all occurrences
        start = "1.0"
        count = 0
        while True:
            pos = self.text_viewer.search(query, start, stopindex="end", nocase=True)
            if not pos:
                break
            
            end = f"{pos}+{len(query)}c"
            self.text_viewer.tag_add("search", pos, end)
            start = end
            count += 1
        
        # Configure tag
        self.text_viewer.tag_config("search", background=Colors.WARNING, foreground=Colors.BG_PRIMARY)
        
        if count > 0:
            # Jump to first result
            first = self.text_viewer.tag_ranges("search")
            if first:
                self.text_viewer.see(first[0])
    
    # === Text Selection ===
    
    def _on_text_selection(self, event):
        """Handle text selection"""
        try:
            selection = self.text_viewer.selection_get()
            if selection and len(selection) > 3:
                self._show_selection_popup(event, selection)
        except:
            pass
    
    def _on_text_drag(self, event):
        """Handle text drag"""
        pass
    
    def _show_selection_popup(self, event, selection):
        """Show popup menu for selected text"""
        popup = ctk.CTkToplevel(self)
        popup.overrideredirect(True)
        popup.attributes("-topmost", True)
        popup.configure(fg_color=Colors.CARD)
        
        # Position near selection
        x = self.winfo_rootx() + event.x + 50
        y = self.winfo_rooty() + event.y + 100
        popup.geometry(f"+{x}+{y}")
        
        frame = ctk.CTkFrame(popup, fg_color=Colors.CARD, corner_radius=10)
        frame.pack(padx=2, pady=2)
        
        actions = [
            ("🖍️ Highlight", lambda: self._highlight_selection(selection, popup)),
            ("🃏 Flashcard", lambda: self._create_flashcard_from(selection, popup)),
            ("❓ Ask", lambda: self._ask_about(selection, popup)),
            ("✨ Summarize", lambda: self._summarize_selection(selection, popup)),
        ]
        
        for text, cmd in actions:
            ctk.CTkButton(
                frame,
                text=text,
                font=(Fonts.FAMILY, 12),
                fg_color="transparent",
                hover_color=Colors.BG_TERTIARY,
                text_color=Colors.TEXT_PRIMARY,
                anchor="w",
                height=32,
                corner_radius=6,
                command=cmd
            ).pack(fill="x", padx=5, pady=2)
        
        # Close on click outside
        popup.bind("<FocusOut>", lambda e: popup.destroy())
        popup.focus_set()
    
    def _highlight_selection(self, text, popup):
        """Highlight selected text"""
        popup.destroy()
        # Add highlight tag
        try:
            sel_start = self.text_viewer.index("sel.first")
            sel_end = self.text_viewer.index("sel.last")
            self.text_viewer.tag_add("highlight", sel_start, sel_end)
            self.text_viewer.tag_config("highlight", background="#fbbf24", foreground="#000000")
        except:
            pass
    
    def _create_flashcard_from(self, text, popup):
        """Create flashcard from selection"""
        popup.destroy()
        from .flashcard_panel import FlashcardPanel
        # For now, just open flashcard panel
        if self.note:
            FlashcardPanel(self, self.note_id, text)
    
    def _ask_about(self, text, popup):
        """Ask about selection"""
        popup.destroy()
        from .qa_panel import QAPanel
        if self.note:
            panel = QAPanel(self, self.note_id, self.note.get('content', ''))
            panel.question_entry.insert(0, f"Explain: {text[:50]}...")
    
    def _summarize_selection(self, text, popup):
        """Summarize selection"""
        popup.destroy()
        from .summary_panel import SummaryPanel
        if self.note:
            SummaryPanel(self, self.note_id, text, summary_type="selection", selection_text=text)
    
    # === Navigation ===
    
    def _update_navigation(self):
        """Update navigation buttons and label"""
        total = len(self.note_ids)
        current = self.current_index + 1
        self.position_label.configure(text=f"{current} of {total}")
        
        self.prev_btn.configure(state="normal" if self.current_index > 0 else "disabled")
        self.next_btn.configure(state="normal" if self.current_index < total - 1 else "disabled")
    
    def _navigate_prev(self):
        """Navigate to previous note"""
        if self.current_index > 0:
            self.current_index -= 1
            self._load_note(self.note_ids[self.current_index])
    
    def _navigate_next(self):
        """Navigate to next note"""
        if self.current_index < len(self.note_ids) - 1:
            self.current_index += 1
            self._load_note(self.note_ids[self.current_index])
    
    # === Scroll & Progress ===
    
    def _on_scroll(self, event):
        """Handle scroll for progress tracking"""
        try:
            pos = self.text_viewer.yview()
            self.progress_bar.set(pos[1])
        except:
            pass
    
    # === AI Actions ===
    
    def _show_summary(self):
        """Show summary panel"""
        from .summary_panel import SummaryPanel
        if self.note:
            SummaryPanel(self, self.note_id, self.note.get('content', ''))
    
    def _show_quiz(self):
        """Show quiz panel"""
        from .quiz_panel import QuizPanel
        if self.note:
            QuizPanel(self, self.note_id, self.note.get('content', ''))
    
    def _show_flashcards(self):
        """Show flashcard panel"""
        from .flashcard_panel import FlashcardPanel
        if self.note:
            FlashcardPanel(self, self.note_id, self.note.get('content', ''))
    
    def _show_qa(self):
        """Show Q&A panel"""
        from .qa_panel import QAPanel
        if self.note:
            QAPanel(self, self.note_id, self.note.get('content', ''))
    
    # === Revision ===
    
    def _mark_revised(self):
        """Mark note as revised"""
        try:
            from src.database.models import ProgressModel, NoteModel
            ProgressModel.record_activity(self.note_id, "revision")
            # Also update note's last_accessed
            NoteModel.update_last_accessed(self.note_id)
            self.revision_status.configure(text="Revised!", text_color=Colors.SUCCESS)
        except Exception as e:
            self.revision_status.configure(text="Marked!", text_color=Colors.SUCCESS)
    
    # === Edit ===
    
    def _edit_note(self):
        """Enter content editing mode"""
        if hasattr(self, 'is_editing') and self.is_editing:
            return
        
        # Store original content for cancel
        self.original_content = self.note.get('content', '')
        
        # Enter editing mode
        self.text_viewer.configure(state="normal")
        self.is_editing = True
        
        # Show edit toolbar
        self.edit_toolbar.pack(fill="x", padx=10, pady=(10, 0), before=self.text_viewer)
    
    def _cancel_edit(self):
        """Cancel editing and restore original content"""
        if not hasattr(self, 'is_editing') or not self.is_editing:
            return
        
        # Restore original content
        self.text_viewer.configure(state="normal")
        self.text_viewer.delete("1.0", "end")
        self.text_viewer.insert("1.0", self.original_content)
        self.text_viewer.configure(state="disabled")
        
        self.is_editing = False
        self.edit_toolbar.pack_forget()
    
    def _save_content(self):
        """Save edited content"""
        from src.database.models import NoteModel
        from tkinter import messagebox
        
        new_content = self.text_viewer.get("1.0", "end-1c")
        
        # Save to database
        NoteModel.update_content(self.note_id, new_content)
        
        self.text_viewer.configure(state="disabled")
        self.is_editing = False
        self.edit_toolbar.pack_forget()
        
        # Refresh sections
        self.note['content'] = new_content
        self._extract_sections()
        
        # Show confirmation
        messagebox.showinfo("Saved", "Note content saved successfully!")
    
    # === Tracking ===
    
    def _start_tracking(self):
        """Start study time tracking"""
        from src.database.models import StudyTimeModel
        self.session_start = None
        try:
            import time
            self.session_start = time.time()
        except:
            pass
    
    def _on_close(self):
        """Handle window close"""
        # Save study time
        try:
            if hasattr(self, 'session_start') and self.session_start:
                import time
                from src.database.models import StudyTimeModel
                duration = int(time.time() - self.session_start)
                if duration > 10:
                    StudyTimeModel.log_time(self.note_id, "reading", duration)
        except:
            pass
        
        # Release grab and destroy
        try:
            self.grab_release()
        except:
            pass
        self.destroy()
