"""
Batch Import Wizard
Multi-file import with progress tracking and smart OCR options
"""

import customtkinter as ctk
from tkinter import filedialog, messagebox
from typing import Callable, Optional, List, Dict
from pathlib import Path
from PIL import Image
import threading

import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))
from config import Colors, Fonts
from src.utils.file_manager import get_file_manager, SUPPORTED_IMAGES, SUPPORTED_DOCUMENTS
from src.database.models import NoteModel, SubjectModel, TagModel


class BatchImportWizard(ctk.CTkToplevel):
    """Wizard for batch importing multiple files"""
    
    def __init__(self, parent, on_complete: Optional[Callable] = None):
        super().__init__(parent)
        
        self.on_complete = on_complete
        self.fm = get_file_manager()
        
        # Import state
        self.files: List[Dict] = []  # {path, name, type, status, preview}
        self.current_step = 1
        self.import_mode = "split"  # split or merge
        self.ocr_mode = "later"  # now, later, on_demand
        self.subject_id = None
        self.tags = []
        self.is_importing = False
        
        # Window setup
        self.title("Batch Import Wizard")
        self.geometry("800x650")
        self.configure(fg_color=Colors.BG_PRIMARY)
        
        # Make modal
        self.transient(parent)
        self.grab_set()
        
        # Center on screen
        self.update_idletasks()
        x = (self.winfo_screenwidth() - 800) // 2
        y = (self.winfo_screenheight() - 650) // 2
        self.geometry(f"+{x}+{y}")
        
        self._create_widgets()
        self._show_step(1)
    
    def _create_widgets(self):
        """Create wizard widgets"""
        
        # Header with steps
        header = ctk.CTkFrame(self, fg_color=Colors.BG_SECONDARY, height=80, corner_radius=0)
        header.pack(fill="x")
        header.pack_propagate(False)
        
        header_content = ctk.CTkFrame(header, fg_color="transparent")
        header_content.pack(fill="both", expand=True, padx=30, pady=15)
        
        ctk.CTkLabel(
            header_content,
            text="📥 Batch Import Wizard",
            font=(Fonts.FAMILY, 22, "bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack(side="left")
        
        # Step indicators
        self.step_frame = ctk.CTkFrame(header_content, fg_color="transparent")
        self.step_frame.pack(side="right")
        
        steps = ["1. Select Files", "2. Options", "3. Import"]
        self.step_labels = []
        for i, step in enumerate(steps):
            lbl = ctk.CTkLabel(
                self.step_frame,
                text=step,
                font=(Fonts.FAMILY, 12),
                text_color=Colors.ACCENT_PRIMARY if i == 0 else Colors.TEXT_MUTED
            )
            lbl.pack(side="left", padx=10)
            self.step_labels.append(lbl)
        
        # Content area
        self.content = ctk.CTkFrame(self, fg_color="transparent")
        self.content.pack(fill="both", expand=True, padx=30, pady=20)
        
        # Step containers
        self.step1_frame = ctk.CTkFrame(self.content, fg_color="transparent")
        self.step2_frame = ctk.CTkScrollableFrame(self.content, fg_color="transparent", scrollbar_button_color=Colors.ACCENT_PRIMARY)
        self.step3_frame = ctk.CTkFrame(self.content, fg_color="transparent")
        
        self._create_step1()
        self._create_step2()
        self._create_step3()
        
        # Footer with navigation
        footer = ctk.CTkFrame(self, fg_color=Colors.BG_SECONDARY, height=70, corner_radius=0)
        footer.pack(fill="x", side="bottom")
        footer.pack_propagate(False)
        
        footer_content = ctk.CTkFrame(footer, fg_color="transparent")
        footer_content.pack(fill="both", expand=True, padx=30, pady=15)
        
        ctk.CTkButton(
            footer_content,
            text="Cancel",
            font=(Fonts.FAMILY, 13),
            fg_color=Colors.BG_TERTIARY,
            hover_color=Colors.BORDER,
            text_color=Colors.TEXT_SECONDARY,
            corner_radius=8,
            height=40,
            width=100,
            command=self.destroy
        ).pack(side="left")
        
        self.next_btn = ctk.CTkButton(
            footer_content,
            text="Next →",
            font=(Fonts.FAMILY, 13, "bold"),
            fg_color=Colors.ACCENT_PRIMARY,
            hover_color=Colors.ACCENT_HOVER,
            text_color=Colors.TEXT_PRIMARY,
            corner_radius=8,
            height=40,
            width=120,
            command=self._next_step
        )
        self.next_btn.pack(side="right")
        
        self.back_btn = ctk.CTkButton(
            footer_content,
            text="← Back",
            font=(Fonts.FAMILY, 13),
            fg_color=Colors.BG_TERTIARY,
            hover_color=Colors.BORDER,
            text_color=Colors.TEXT_SECONDARY,
            corner_radius=8,
            height=40,
            width=100,
            command=self._prev_step
        )
        self.back_btn.pack(side="right", padx=(0, 10))
    
    def _create_step1(self):
        """Step 1: Select Files"""
        
        # Header with gradient effect simulation
        header_card = ctk.CTkFrame(self.step1_frame, fg_color=Colors.BG_SECONDARY, corner_radius=12)
        header_card.pack(fill="x", pady=(0, 15))
        
        header_inner = ctk.CTkFrame(header_card, fg_color="transparent")
        header_inner.pack(fill="x", padx=20, pady=15)
        
        ctk.CTkLabel(
            header_inner,
            text="📁 Select & Arrange Files",
            font=(Fonts.FAMILY, 18, "bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack(anchor="w")
        
        ctk.CTkLabel(
            header_inner,
            text="Drag files or use arrows to set the order • Supported: Images, PDFs, Word & PowerPoint",
            font=(Fonts.FAMILY, 12),
            text_color=Colors.TEXT_MUTED
        ).pack(anchor="w", pady=(5, 0))
        
        # File selection buttons - more prominent
        btn_frame = ctk.CTkFrame(self.step1_frame, fg_color="transparent")
        btn_frame.pack(fill="x", pady=(0, 15))
        
        ctk.CTkButton(
            btn_frame,
            text="📁 Add Files",
            font=(Fonts.FAMILY, 14, "bold"),
            fg_color=Colors.ACCENT_PRIMARY,
            hover_color=Colors.ACCENT_HOVER,
            text_color=Colors.TEXT_PRIMARY,
            corner_radius=10,
            height=45,
            width=140,
            command=self._select_files
        ).pack(side="left", padx=(0, 10))
        
        ctk.CTkButton(
            btn_frame,
            text="📂 Add Folder",
            font=(Fonts.FAMILY, 14),
            fg_color=Colors.BG_TERTIARY,
            hover_color=Colors.BORDER,
            text_color=Colors.TEXT_SECONDARY,
            corner_radius=10,
            height=45,
            width=140,
            command=self._select_folder
        ).pack(side="left")
        
        # File count badge
        self.file_count_label = ctk.CTkLabel(
            btn_frame,
            text="0 files",
            font=(Fonts.FAMILY, 13, "bold"),
            text_color=Colors.ACCENT_PRIMARY,
            fg_color=Colors.BG_TERTIARY,
            corner_radius=8,
            padx=12,
            pady=4
        )
        self.file_count_label.pack(side="right")
        
        # Reorder hint
        self.reorder_hint = ctk.CTkLabel(
            btn_frame,
            text="⬆️⬇️ Use arrows to reorder",
            font=(Fonts.FAMILY, 11),
            text_color=Colors.TEXT_MUTED
        )
        self.reorder_hint.pack(side="right", padx=(0, 15))
        
        # File list with enhanced styling
        self.file_list_scroll = ctk.CTkScrollableFrame(
            self.step1_frame,
            fg_color=Colors.BG_SECONDARY,
            corner_radius=12,
            scrollbar_button_color=Colors.ACCENT_PRIMARY,
            scrollbar_button_hover_color=Colors.ACCENT_HOVER
        )
        self.file_list_scroll.pack(fill="both", expand=True)
        
        # Empty state
        self.empty_label = ctk.CTkLabel(
            self.file_list_scroll,
            text="📭 No files selected yet\n\nClick 'Add Files' or 'Add Folder' above to start",
            font=(Fonts.FAMILY, 14),
            text_color=Colors.TEXT_MUTED,
            justify="center"
        )
        self.empty_label.pack(expand=True, pady=60)
    
    def _create_step2(self):
        """Step 2: Import Options"""
        
        # Import mode card
        mode_card = ctk.CTkFrame(self.step2_frame, fg_color=Colors.BG_SECONDARY, corner_radius=12)
        mode_card.pack(fill="x", pady=(0, 15))
        
        mode_header = ctk.CTkFrame(mode_card, fg_color="transparent")
        mode_header.pack(fill="x", padx=20, pady=(15, 10))
        
        ctk.CTkLabel(
            mode_header,
            text="📋 Import Mode",
            font=(Fonts.FAMILY, 16, "bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack(anchor="w")
        
        self.mode_var = ctk.StringVar(value="split")
        self.mode_var.trace_add("write", self._on_mode_change)
        
        ctk.CTkRadioButton(
            mode_card,
            text="📄 Split into separate notes (one note per file)",
            font=(Fonts.FAMILY, 13),
            variable=self.mode_var,
            value="split",
            fg_color=Colors.ACCENT_PRIMARY,
            hover_color=Colors.ACCENT_HOVER
        ).pack(anchor="w", padx=20, pady=(5, 5))
        
        ctk.CTkRadioButton(
            mode_card,
            text="📚 Merge into one note (combine all files)",
            font=(Fonts.FAMILY, 13),
            variable=self.mode_var,
            value="merge",
            fg_color=Colors.ACCENT_PRIMARY,
            hover_color=Colors.ACCENT_HOVER
        ).pack(anchor="w", padx=20, pady=(5, 10))
        
        # Merge title input (shown only when merge is selected)
        self.merge_title_frame = ctk.CTkFrame(mode_card, fg_color=Colors.BG_TERTIARY, corner_radius=8)
        
        merge_title_inner = ctk.CTkFrame(self.merge_title_frame, fg_color="transparent")
        merge_title_inner.pack(fill="x", padx=15, pady=12)
        
        ctk.CTkLabel(
            merge_title_inner,
            text="📝 Note Title:",
            font=(Fonts.FAMILY, 12, "bold"),
            text_color=Colors.TEXT_SECONDARY
        ).pack(anchor="w")
        
        self.merge_title_entry = ctk.CTkEntry(
            merge_title_inner,
            font=(Fonts.FAMILY, 14),
            fg_color=Colors.BG_SECONDARY,
            border_color=Colors.ACCENT_PRIMARY,
            text_color=Colors.TEXT_PRIMARY,
            placeholder_text="Enter a title for the merged note...",
            corner_radius=8,
            height=40
        )
        self.merge_title_entry.pack(fill="x", pady=(8, 0))
        
        # OCR Options
        ctk.CTkLabel(
            self.step2_frame,
            text="OCR (Text Extraction)",
            font=(Fonts.FAMILY, 16, "bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack(anchor="w", pady=(10, 10))
        
        self.ocr_var = ctk.StringVar(value="later")
        
        ocr_frame = ctk.CTkFrame(self.step2_frame, fg_color=Colors.BG_SECONDARY, corner_radius=10)
        ocr_frame.pack(fill="x", pady=(0, 20))
        
        ctk.CTkRadioButton(
            ocr_frame,
            text="⏳ OCR Later (faster import, extract text when viewing)",
            font=(Fonts.FAMILY, 13),
            variable=self.ocr_var,
            value="later",
            fg_color=Colors.ACCENT_PRIMARY,
            hover_color=Colors.ACCENT_HOVER
        ).pack(anchor="w", padx=20, pady=(15, 5))
        
        ctk.CTkRadioButton(
            ocr_frame,
            text="⚡ OCR Now (slower import, text ready immediately)",
            font=(Fonts.FAMILY, 13),
            variable=self.ocr_var,
            value="now",
            fg_color=Colors.ACCENT_PRIMARY,
            hover_color=Colors.ACCENT_HOVER
        ).pack(anchor="w", padx=20, pady=(5, 15))
        
        # Metadata
        ctk.CTkLabel(
            self.step2_frame,
            text="Metadata",
            font=(Fonts.FAMILY, 16, "bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack(anchor="w", pady=(10, 10))
        
        meta_frame = ctk.CTkFrame(self.step2_frame, fg_color=Colors.BG_SECONDARY, corner_radius=10)
        meta_frame.pack(fill="x")
        
        meta_content = ctk.CTkFrame(meta_frame, fg_color="transparent")
        meta_content.pack(fill="x", padx=20, pady=15)
        
        # Subject dropdown
        ctk.CTkLabel(
            meta_content,
            text="Subject:",
            font=(Fonts.FAMILY, 13),
            text_color=Colors.TEXT_SECONDARY
        ).pack(anchor="w")
        
        subjects = SubjectModel.get_all()
        subject_names = ["(None)"] + [s['name'] for s in subjects]
        self.subject_map = {s['name']: s['id'] for s in subjects}
        
        self.subject_dropdown = ctk.CTkComboBox(
            meta_content,
            values=subject_names,
            font=(Fonts.FAMILY, 13),
            fg_color=Colors.BG_TERTIARY,
            border_color=Colors.BORDER,
            button_color=Colors.ACCENT_PRIMARY,
            dropdown_fg_color=Colors.BG_SECONDARY,
            text_color=Colors.TEXT_PRIMARY,
            corner_radius=8,
            height=38
        )
        self.subject_dropdown.set("(None)")
        self.subject_dropdown.pack(fill="x", pady=(5, 15))
        
        # Tags
        ctk.CTkLabel(
            meta_content,
            text="Tags (comma-separated):",
            font=(Fonts.FAMILY, 13),
            text_color=Colors.TEXT_SECONDARY
        ).pack(anchor="w")
        
        self.tags_entry = ctk.CTkEntry(
            meta_content,
            font=(Fonts.FAMILY, 13),
            fg_color=Colors.BG_TERTIARY,
            border_color=Colors.BORDER,
            text_color=Colors.TEXT_PRIMARY,
            placeholder_text="e.g. exam, chapter1, important",
            corner_radius=8,
            height=38
        )
        self.tags_entry.pack(fill="x", pady=(5, 0))
    
    def _create_step3(self):
        """Step 3: Import Progress"""
        
        # Progress header
        self.progress_header = ctk.CTkLabel(
            self.step3_frame,
            text="Ready to Import",
            font=(Fonts.FAMILY, 18, "bold"),
            text_color=Colors.TEXT_PRIMARY
        )
        self.progress_header.pack(anchor="w", pady=(0, 20))
        
        # Summary
        self.summary_frame = ctk.CTkFrame(self.step3_frame, fg_color=Colors.BG_SECONDARY, corner_radius=10)
        self.summary_frame.pack(fill="x", pady=(0, 20))
        
        self.summary_content = ctk.CTkFrame(self.summary_frame, fg_color="transparent")
        self.summary_content.pack(fill="x", padx=20, pady=15)
        
        self.summary_label = ctk.CTkLabel(
            self.summary_content,
            text="",
            font=(Fonts.FAMILY, 13),
            text_color=Colors.TEXT_SECONDARY,
            justify="left"
        )
        self.summary_label.pack(anchor="w")
        
        # Progress bar
        self.progress_frame = ctk.CTkFrame(self.step3_frame, fg_color="transparent")
        self.progress_frame.pack(fill="x", pady=(0, 20))
        
        self.progress_bar = ctk.CTkProgressBar(
            self.progress_frame,
            fg_color=Colors.BORDER,
            progress_color=Colors.SUCCESS,
            height=20,
            corner_radius=10
        )
        self.progress_bar.pack(fill="x")
        self.progress_bar.set(0)
        
        self.progress_text = ctk.CTkLabel(
            self.progress_frame,
            text="",
            font=(Fonts.FAMILY, 12),
            text_color=Colors.TEXT_MUTED
        )
        self.progress_text.pack(anchor="w", pady=(10, 0))
        
        # Results list
        self.results_scroll = ctk.CTkScrollableFrame(
            self.step3_frame,
            fg_color=Colors.BG_SECONDARY,
            corner_radius=10,
            scrollbar_button_color=Colors.BORDER
        )
        self.results_scroll.pack(fill="both", expand=True)
    
    def _show_step(self, step: int):
        """Show a specific step"""
        self.current_step = step
        
        # Update step indicators
        for i, lbl in enumerate(self.step_labels):
            if i + 1 == step:
                lbl.configure(text_color=Colors.ACCENT_PRIMARY)
            elif i + 1 < step:
                lbl.configure(text_color=Colors.SUCCESS)
            else:
                lbl.configure(text_color=Colors.TEXT_MUTED)
        
        # Hide all steps
        self.step1_frame.pack_forget()
        self.step2_frame.pack_forget()
        self.step3_frame.pack_forget()
        
        # Show current step
        if step == 1:
            self.step1_frame.pack(fill="both", expand=True)
            self.back_btn.configure(state="disabled")
            self.next_btn.configure(text="Next →", state="normal" if self.files else "disabled")
        elif step == 2:
            self.step2_frame.pack(fill="both", expand=True)
            self.back_btn.configure(state="normal")
            self.next_btn.configure(text="Next →", state="normal")
        elif step == 3:
            self.step3_frame.pack(fill="both", expand=True)
            self.back_btn.configure(state="normal" if not self.is_importing else "disabled")
            self.next_btn.configure(text="🚀 Start Import", state="normal" if not self.is_importing else "disabled")
            self._update_summary()
    
    def _next_step(self):
        """Go to next step"""
        if self.current_step == 1 and not self.files:
            messagebox.showwarning("No Files", "Please select files to import.")
            return
        
        if self.current_step < 3:
            self._show_step(self.current_step + 1)
        elif self.current_step == 3 and not self.is_importing:
            self._start_import()
    
    def _prev_step(self):
        """Go to previous step"""
        if self.current_step > 1:
            self._show_step(self.current_step - 1)
    
    def _select_files(self):
        """Open file picker for multiple files"""
        filetypes = [
            ("Supported files", "*.png *.jpg *.jpeg *.bmp *.gif *.pdf *.docx *.pptx"),
            ("Images", "*.png *.jpg *.jpeg *.bmp *.gif"),
            ("Documents", "*.pdf *.docx *.pptx"),
            ("All files", "*.*")
        ]
        
        paths = filedialog.askopenfilenames(
            title="Select Files to Import",
            filetypes=filetypes
        )
        
        if paths:
            self._add_files(list(paths))
    
    def _select_folder(self):
        """Select a folder to import all supported files"""
        folder = filedialog.askdirectory(title="Select Folder")
        
        if folder:
            folder_path = Path(folder)
            files = []
            
            for ext in ['.png', '.jpg', '.jpeg', '.bmp', '.gif', '.pdf', '.docx', '.pptx']:
                files.extend(folder_path.glob(f'*{ext}'))
                files.extend(folder_path.glob(f'*{ext.upper()}'))
            
            if files:
                self._add_files([str(f) for f in files])
            else:
                messagebox.showinfo("No Files", "No supported files found in this folder.")
    
    def _add_files(self, paths: List[str]):
        """Add files to the import list"""
        for path in paths:
            # Skip if already added
            if any(f['path'] == path for f in self.files):
                continue
            
            p = Path(path)
            file_type = self.fm.get_file_type(path)
            
            self.files.append({
                'path': path,
                'name': p.name,
                'type': file_type,
                'status': 'pending'
            })
        
        self._update_file_list()
        self.next_btn.configure(state="normal" if self.files else "disabled")
    
    def _update_file_list(self):
        """Update the file list display with reorder controls"""
        # Clear existing
        for widget in self.file_list_scroll.winfo_children():
            widget.destroy()
        
        if not self.files:
            self.empty_label = ctk.CTkLabel(
                self.file_list_scroll,
                text="📭 No files selected yet\n\nClick 'Add Files' or 'Add Folder' above to start",
                font=(Fonts.FAMILY, 14),
                text_color=Colors.TEXT_MUTED,
                justify="center"
            )
            self.empty_label.pack(expand=True, pady=60)
            self.file_count_label.configure(text="0 files")
            return
        
        self.file_count_label.configure(text=f"{len(self.files)} files")
        
        for i, file in enumerate(self.files):
            row = ctk.CTkFrame(
                self.file_list_scroll, 
                fg_color=Colors.BG_TERTIARY, 
                corner_radius=10,
                border_width=1,
                border_color=Colors.BORDER
            )
            row.pack(fill="x", pady=4, padx=8)
            
            content = ctk.CTkFrame(row, fg_color="transparent")
            content.pack(fill="x", padx=12, pady=10)
            
            # Left side: Position number and reorder buttons
            left_controls = ctk.CTkFrame(content, fg_color="transparent")
            left_controls.pack(side="left")
            
            # Position badge
            ctk.CTkLabel(
                left_controls,
                text=f"{i + 1}",
                font=(Fonts.FAMILY, 12, "bold"),
                text_color=Colors.TEXT_PRIMARY,
                fg_color=Colors.ACCENT_PRIMARY,
                corner_radius=6,
                width=28,
                height=28
            ).pack(side="left", padx=(0, 8))
            
            # Move up button
            up_btn = ctk.CTkButton(
                left_controls,
                text="▲",
                font=(Fonts.FAMILY, 10),
                fg_color=Colors.BG_SECONDARY if i > 0 else Colors.BG_PRIMARY,
                hover_color=Colors.ACCENT_PRIMARY if i > 0 else Colors.BG_PRIMARY,
                text_color=Colors.TEXT_SECONDARY if i > 0 else Colors.TEXT_MUTED,
                width=26,
                height=26,
                corner_radius=6,
                command=lambda idx=i: self._move_file_up(idx),
                state="normal" if i > 0 else "disabled"
            )
            up_btn.pack(side="left", padx=2)
            
            # Move down button
            down_btn = ctk.CTkButton(
                left_controls,
                text="▼",
                font=(Fonts.FAMILY, 10),
                fg_color=Colors.BG_SECONDARY if i < len(self.files) - 1 else Colors.BG_PRIMARY,
                hover_color=Colors.ACCENT_PRIMARY if i < len(self.files) - 1 else Colors.BG_PRIMARY,
                text_color=Colors.TEXT_SECONDARY if i < len(self.files) - 1 else Colors.TEXT_MUTED,
                width=26,
                height=26,
                corner_radius=6,
                command=lambda idx=i: self._move_file_down(idx),
                state="normal" if i < len(self.files) - 1 else "disabled"
            )
            down_btn.pack(side="left", padx=2)
            
            # File info
            file_info = ctk.CTkFrame(content, fg_color="transparent")
            file_info.pack(side="left", fill="x", expand=True, padx=(15, 0))
            
            # Icon based on type
            icons = {'image': '🖼️', 'pdf': '📕', 'docx': '📘', 'pptx': '📙', 'text': '📄'}
            icon = icons.get(file['type'], '📄')
            
            ctk.CTkLabel(
                file_info,
                text=f"{icon} {file['name']}",
                font=(Fonts.FAMILY, 13),
                text_color=Colors.TEXT_PRIMARY,
                anchor="w"
            ).pack(fill="x")
            
            # Remove button
            ctk.CTkButton(
                content,
                text="✕",
                font=(Fonts.FAMILY, 14, "bold"),
                fg_color="transparent",
                hover_color=Colors.ERROR,
                text_color=Colors.TEXT_MUTED,
                width=30,
                height=30,
                corner_radius=6,
                command=lambda idx=i: self._remove_file(idx)
            ).pack(side="right")
    
    def _move_file_up(self, index: int):
        """Move a file up in the list"""
        if index > 0:
            self.files[index], self.files[index - 1] = self.files[index - 1], self.files[index]
            self._update_file_list()
    
    def _move_file_down(self, index: int):
        """Move a file down in the list"""
        if index < len(self.files) - 1:
            self.files[index], self.files[index + 1] = self.files[index + 1], self.files[index]
            self._update_file_list()
    
    def _on_mode_change(self, *args):
        """Handle import mode change - show/hide merge title input"""
        if self.mode_var.get() == "merge":
            self.merge_title_frame.pack(fill="x", padx=15, pady=(0, 15))
        else:
            self.merge_title_frame.pack_forget()
    
    def _remove_file(self, index: int):
        """Remove a file from the list"""
        if 0 <= index < len(self.files):
            self.files.pop(index)
            self._update_file_list()
            self.next_btn.configure(state="normal" if self.files else "disabled")
    
    def _update_summary(self):
        """Update import summary"""
        mode_text = "separate notes" if self.mode_var.get() == "split" else "one merged note"
        ocr_text = "immediately" if self.ocr_var.get() == "now" else "on demand"
        
        subject = self.subject_dropdown.get()
        tags = self.tags_entry.get().strip()
        
        summary = f"📁 Files: {len(self.files)}\n"
        summary += f"📄 Mode: {mode_text}\n"
        summary += f"🔍 OCR: {ocr_text}\n"
        summary += f"📚 Subject: {subject}\n"
        summary += f"🏷️ Tags: {tags or '(none)'}"
        
        self.summary_label.configure(text=summary)
    
    def _start_import(self):
        """Start the import process"""
        self.is_importing = True
        self.back_btn.configure(state="disabled")
        self.next_btn.configure(state="disabled")
        self.progress_header.configure(text="Importing...")
        
        # Get settings
        self.import_mode = self.mode_var.get()
        self.ocr_mode = self.ocr_var.get()
        
        subject_name = self.subject_dropdown.get()
        self.subject_id = self.subject_map.get(subject_name) if subject_name != "(None)" else None
        
        tags_text = self.tags_entry.get().strip()
        self.tags = [t.strip() for t in tags_text.split(',') if t.strip()]
        
        # Start import in thread
        thread = threading.Thread(target=self._import_files, daemon=True)
        thread.start()
    
    def _import_files(self):
        """Import files (runs in thread)"""
        total = len(self.files)
        success = 0
        failed = 0
        
        # For merge mode, collect all content
        if self.import_mode == "merge":
            merged_content = []
            # Use custom title from entry or default
            custom_title = self.merge_title_entry.get().strip()
            merged_title = custom_title if custom_title else "Merged Notes"
            first_file_path = self.files[0]['path'] if self.files else None
            first_file_type = self.files[0]['type'] if self.files else 'text'
        
        for i, file in enumerate(self.files):
            try:
                self._update_progress(i, total, file['name'])
                
                # Get file content
                content = ""
                file_path = file['path']
                
                if file['type'] == 'image':
                    if self.ocr_mode == 'now':
                        from src.utils.ocr_manager import get_ocr_manager
                        ocr = get_ocr_manager()
                        if ocr.is_available:
                            success_ocr, text = ocr.extract_text(file_path)
                            if success_ocr:
                                content = text
                elif file['type'] == 'pdf':
                    success_read, text = self.fm.read_pdf_file(file_path)
                    if success_read:
                        content = text
                elif file['type'] == 'docx':
                    success_read, text = self.fm.read_docx_file(file_path)
                    if success_read:
                        content = text
                elif file['type'] == 'pptx':
                    success_read, text = self.fm.read_pptx_file(file_path)
                    if success_read:
                        content = text
                elif file['type'] == 'text':
                    success_read, text = self.fm.read_text_file(file_path)
                    if success_read:
                        content = text
                
                if self.import_mode == "merge":
                    # Collect content for merging
                    file_title = Path(file['name']).stem.replace('_', ' ').replace('-', ' ').title()
                    merged_content.append(f"--- {file_title} ---\n\n{content}")
                    file['status'] = 'success'
                    success += 1
                else:
                    # Create separate note for each file
                    title = Path(file['name']).stem.replace('_', ' ').replace('-', ' ').title()
                    
                    # Save file to attachments
                    saved_path = self.fm.save_file(file_path)
                    thumbnail_path = None
                    if file['type'] == 'image':
                        thumbnail_path = self.fm.create_thumbnail(saved_path)
                    
                    note_id = NoteModel.create(
                        title=title,
                        content=content,
                        subject_id=self.subject_id,
                        note_type=file['type'],
                        file_path=saved_path,
                        thumbnail_path=thumbnail_path,
                        original_file_path=saved_path
                    )
                    
                    # Add tags
                    for tag_name in self.tags:
                        tag_id = TagModel.get_or_create(tag_name)
                        NoteModel.add_tag(note_id, tag_id)
                    
                    file['status'] = 'success'
                    success += 1
                
            except Exception as e:
                file['status'] = 'failed'
                file['error'] = str(e)
                failed += 1
        
        # For merge mode, create single merged note
        if self.import_mode == "merge" and merged_content:
            try:
                full_content = "\n\n".join(merged_content)
                
                # Check if we are merging images
                image_files = [f for f in self.files if f['type'] == 'image' and f['status'] == 'success']
                
                saved_path = None
                thumbnail_path = None
                final_note_type = 'text'
                
                # New Logic: If merging images, stitch them visually
                if image_files:
                    try:
                        from PIL import Image
                        images = []
                        for img_file in image_files:
                            try:
                                images.append(Image.open(img_file['path']))
                            except:
                                pass
                        
                        if images:
                            # Calculate dimensions
                            max_width = max(img.width for img in images)
                            total_height = sum(img.height for img in images)
                            
                            # Create stitched image (white background)
                            stitched = Image.new('RGB', (max_width, total_height), (255, 255, 255))
                            
                            y_offset = 0
                            for img in images:
                                # Center image if smaller than max width
                                x_offset = (max_width - img.width) // 2
                                stitched.paste(img, (x_offset, y_offset))
                                y_offset += img.height
                            
                            # Save stitched image
                            import time
                            output_filename = f"merged_{int(time.time())}.jpg"
                            # We need to save this to the file manager's storage
                            # Access internal storage path logic or save to temp then move
                            # Using fm.save_file with a temp path
                            import tempfile
                            import os
                            
                            with tempfile.NamedTemporaryFile(suffix='.jpg', delete=False) as tmp:
                                stitched.save(tmp.name, quality=85)
                                tmp_path = tmp.name
                            
                            # Save permanently
                            saved_path = self.fm.save_file(tmp_path)
                            thumbnail_path = self.fm.create_thumbnail(saved_path)
                            final_note_type = 'image'
                            
                            # Clean up temp
                            try:
                                os.remove(tmp_path)
                            except:
                                pass
                                
                    except Exception as e:
                        print(f"Error stitching images: {e}")
                        # Fallback to first file or text only
                        if first_file_path:
                            saved_path = self.fm.save_file(first_file_path)
                            if first_file_type == 'image':
                                thumbnail_path = self.fm.create_thumbnail(saved_path)

                # Fallback if no images switched (e.g. merging PDFs/docs)
                if not saved_path and first_file_path:
                    saved_path = self.fm.save_file(first_file_path)
                    # Don't set type to image unless we actually stitched or it's a single image
                    # But merging usually implies text unless we did the stitching above
                    if not image_files: 
                        final_note_type = 'text' 
                
                note_id = NoteModel.create(
                    title=merged_title,
                    content=full_content,
                    subject_id=self.subject_id,
                    note_type=final_note_type,
                    file_path=saved_path,
                    thumbnail_path=thumbnail_path,
                    original_file_path=saved_path
                )
                
                # Add tags
                for tag_name in self.tags:
                    tag_id = TagModel.get_or_create(tag_name)
                    NoteModel.add_tag(note_id, tag_id)
                    
            except Exception as e:
                # If merge fails, mark all as failed
                for file in self.files:
                    if file['status'] == 'success':
                        file['status'] = 'failed'
                        file['error'] = f"Merge failed: {str(e)}"
                        success -= 1
                        failed += 1
        
        # Complete
        self._import_complete(success, failed)
    
    def _update_progress(self, current: int, total: int, filename: str):
        """Update progress display"""
        def update():
            progress = (current + 1) / total
            self.progress_bar.set(progress)
            self.progress_text.configure(text=f"Importing {current + 1}/{total}: {filename}")
        
        self.after(0, update)
    
    def _import_complete(self, success: int, failed: int):
        """Handle import completion"""
        def complete():
            self.progress_bar.set(1)
            self.progress_header.configure(text="Import Complete!")
            self.progress_text.configure(text=f"Successfully imported {success} files. {failed} failed.")
            
            # Show results
            for widget in self.results_scroll.winfo_children():
                widget.destroy()
            
            for file in self.files:
                row = ctk.CTkFrame(self.results_scroll, fg_color=Colors.BG_TERTIARY, corner_radius=6)
                row.pack(fill="x", pady=2, padx=5)
                
                content = ctk.CTkFrame(row, fg_color="transparent")
                content.pack(fill="x", padx=10, pady=8)
                
                status_icon = "✅" if file['status'] == 'success' else "❌"
                
                ctk.CTkLabel(
                    content,
                    text=f"{status_icon} {file['name']}",
                    font=(Fonts.FAMILY, 12),
                    text_color=Colors.SUCCESS if file['status'] == 'success' else Colors.ERROR
                ).pack(side="left")
            
            # Update button
            self.next_btn.configure(text="Done", state="normal", command=self._finish)
            self.back_btn.configure(state="disabled")
            
            self.is_importing = False
        
        self.after(0, complete)
    
    def _finish(self):
        """Close wizard and trigger callback"""
        if self.on_complete:
            self.on_complete()
        self.destroy()
