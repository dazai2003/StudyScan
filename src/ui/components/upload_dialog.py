"""
Upload Dialog Component
File upload with drag-and-drop and OCR support
"""

import customtkinter as ctk
from tkinter import filedialog, messagebox
from typing import Callable, Optional
from pathlib import Path
from PIL import Image, ImageTk

import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))
from config import Colors, Fonts
from src.utils.file_manager import get_file_manager, SUPPORTED_IMAGES, SUPPORTED_ALL
from src.utils.ocr_manager import get_ocr_manager
from src.database.models import SubjectModel


class UploadDialog(ctk.CTkToplevel):
    """Dialog for uploading files and creating notes from them"""
    
    def __init__(self, parent, on_save: Optional[Callable] = None):
        super().__init__(parent)
        
        self.on_save = on_save
        self.file_path: Optional[str] = None
        self.extracted_text: Optional[str] = None
        self.preview_image: Optional[ImageTk.PhotoImage] = None
        
        self.fm = get_file_manager()
        self.ocr = get_ocr_manager()
        
        # Window setup
        self.title("Upload Note")
        self.geometry("700x650")
        self.configure(fg_color=Colors.BG_PRIMARY)
        
        # Make modal
        self.transient(parent)
        self.grab_set()
        
        # Center on parent
        self.update_idletasks()
        x = parent.winfo_x() + (parent.winfo_width() - 700) // 2
        y = parent.winfo_y() + (parent.winfo_height() - 650) // 2
        self.geometry(f"+{x}+{y}")
        
        self._create_widgets()
        
        # Setup drag and drop
        self._setup_drag_drop()
    
    def _create_widgets(self):
        """Create dialog widgets"""
        
        # Main scrollable container for full content visibility
        self.scroll_container = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            scrollbar_button_color=Colors.BORDER
        )
        self.scroll_container.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Content container inside scroll
        container = ctk.CTkFrame(self.scroll_container, fg_color="transparent")
        container.pack(fill="both", expand=True, padx=15, pady=10)
        
        # Title
        ctk.CTkLabel(
            container,
            text="📤 Upload Note",
            font=(Fonts.FAMILY, Fonts.SIZE_HEADER_2, "bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack(anchor="w", pady=(0, 15))
        
        # Drop zone
        self._create_drop_zone(container)
        
        # Preview section (hidden initially)
        self._create_preview_section(container)
        
        # Note details section
        self._create_details_section(container)
        
        # Buttons
        self._create_buttons(container)
    
    def _create_drop_zone(self, parent):
        """Create drag-and-drop zone"""
        self.drop_zone = ctk.CTkFrame(
            parent,
            fg_color=Colors.BG_SECONDARY,
            corner_radius=16,
            border_width=2,
            border_color=Colors.BORDER,
            height=150
        )
        self.drop_zone.pack(fill="x", pady=(0, 15))
        self.drop_zone.pack_propagate(False)
        
        # Drop zone content
        content = ctk.CTkFrame(self.drop_zone, fg_color="transparent")
        content.place(relx=0.5, rely=0.5, anchor="center")
        
        self.drop_icon = ctk.CTkLabel(
            content,
            text="📁",
            font=(Fonts.FAMILY, 40)
        )
        self.drop_icon.pack()
        
        self.drop_label = ctk.CTkLabel(
            content,
            text="Drag & drop file here or click to browse",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY),
            text_color=Colors.TEXT_SECONDARY
        )
        self.drop_label.pack(pady=(10, 0))
        
        self.drop_hint = ctk.CTkLabel(
            content,
            text="Supports: PNG, JPG, BMP, GIF, TXT, MD",
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
            text_color=Colors.TEXT_MUTED
        )
        self.drop_hint.pack(pady=(5, 0))
        
        # Browse button
        self.browse_btn = ctk.CTkButton(
            content,
            text="Browse Files",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY),
            fg_color=Colors.ACCENT_PRIMARY,
            hover_color=Colors.ACCENT_HOVER,
            corner_radius=8,
            height=36,
            width=120,
            command=self._browse_files
        )
        self.browse_btn.pack(pady=(15, 0))
        
        # Make drop zone clickable
        self.drop_zone.bind("<Button-1>", lambda e: self._browse_files())
    
    def _create_preview_section(self, parent):
        """Create file preview section"""
        self.preview_frame = ctk.CTkFrame(
            parent,
            fg_color=Colors.CARD,
            corner_radius=12,
            border_width=1,
            border_color=Colors.BORDER
        )
        # Initially hidden
        
        preview_content = ctk.CTkFrame(self.preview_frame, fg_color="transparent")
        preview_content.pack(fill="both", expand=True, padx=15, pady=15)
        
        # Header
        header = ctk.CTkFrame(preview_content, fg_color="transparent")
        header.pack(fill="x")
        
        self.file_name_label = ctk.CTkLabel(
            header,
            text="",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY, "bold"),
            text_color=Colors.TEXT_PRIMARY,
            anchor="w"
        )
        self.file_name_label.pack(side="left", fill="x", expand=True)
        
        # Remove file button
        ctk.CTkButton(
            header,
            text="✕",
            font=(Fonts.FAMILY, 14),
            fg_color="transparent",
            hover_color=Colors.ERROR,
            text_color=Colors.TEXT_MUTED,
            width=30,
            height=30,
            corner_radius=6,
            command=self._clear_file
        ).pack(side="right")
        
        # Image preview container
        self.image_preview_frame = ctk.CTkFrame(preview_content, fg_color="transparent")
        self.image_preview_frame.pack(fill="x", pady=(10, 0))
        
        self.image_preview_label = ctk.CTkLabel(
            self.image_preview_frame,
            text="",
            fg_color=Colors.BG_TERTIARY,
            corner_radius=8
        )
        
        # OCR section
        self.ocr_frame = ctk.CTkFrame(preview_content, fg_color="transparent")
        self.ocr_frame.pack(fill="x", pady=(10, 0))
        
        ocr_header = ctk.CTkFrame(self.ocr_frame, fg_color="transparent")
        ocr_header.pack(fill="x")
        
        ctk.CTkLabel(
            ocr_header,
            text="📝 Extracted Text",
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL, "bold"),
            text_color=Colors.TEXT_SECONDARY
        ).pack(side="left")
        
        self.ocr_btn = ctk.CTkButton(
            ocr_header,
            text="Extract Text (OCR)",
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
            fg_color=Colors.ACCENT_SECONDARY,
            hover_color=Colors.INFO,
            corner_radius=6,
            height=28,
            width=130,
            command=self._run_ocr
        )
        self.ocr_btn.pack(side="right")
        
        self.ocr_status = ctk.CTkLabel(
            ocr_header,
            text="",
            font=(Fonts.FAMILY, Fonts.SIZE_CAPTION),
            text_color=Colors.TEXT_MUTED
        )
        self.ocr_status.pack(side="right", padx=(0, 10))
        
        self.ocr_text = ctk.CTkTextbox(
            self.ocr_frame,
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
            fg_color=Colors.BG_SECONDARY,
            text_color=Colors.TEXT_PRIMARY,
            corner_radius=8,
            height=100
        )
        self.ocr_text.pack(fill="x", pady=(5, 0))
    
    def _create_details_section(self, parent):
        """Create note details input section"""
        details_frame = ctk.CTkFrame(parent, fg_color="transparent")
        details_frame.pack(fill="x", pady=(0, 15))
        
        # Title
        ctk.CTkLabel(
            details_frame,
            text="Title",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY, "bold"),
            text_color=Colors.TEXT_SECONDARY
        ).pack(anchor="w", pady=(0, 5))
        
        self.title_entry = ctk.CTkEntry(
            details_frame,
            placeholder_text="Enter note title...",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY),
            fg_color=Colors.BG_SECONDARY,
            border_color=Colors.BORDER,
            text_color=Colors.TEXT_PRIMARY,
            corner_radius=10,
            height=42
        )
        self.title_entry.pack(fill="x", pady=(0, 10))
        
        # Subject dropdown
        row = ctk.CTkFrame(details_frame, fg_color="transparent")
        row.pack(fill="x")
        
        subject_frame = ctk.CTkFrame(row, fg_color="transparent")
        subject_frame.pack(side="left", fill="x", expand=True, padx=(0, 10))
        
        ctk.CTkLabel(
            subject_frame,
            text="Subject",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY, "bold"),
            text_color=Colors.TEXT_SECONDARY
        ).pack(anchor="w", pady=(0, 5))
        
        subjects = SubjectModel.get_all()
        subject_names = ["None"] + [s['name'] for s in subjects]
        self.subject_map = {s['name']: s['id'] for s in subjects}
        
        self.subject_dropdown = ctk.CTkComboBox(
            subject_frame,
            values=subject_names,
            font=(Fonts.FAMILY, Fonts.SIZE_BODY),
            fg_color=Colors.BG_SECONDARY,
            border_color=Colors.BORDER,
            button_color=Colors.ACCENT_PRIMARY,
            dropdown_fg_color=Colors.BG_SECONDARY,
            text_color=Colors.TEXT_PRIMARY,
            corner_radius=10,
            height=42
        )
        self.subject_dropdown.set("None")
        self.subject_dropdown.pack(fill="x")
        
        # Tags
        tags_frame = ctk.CTkFrame(row, fg_color="transparent")
        tags_frame.pack(side="left", fill="x", expand=True)
        
        ctk.CTkLabel(
            tags_frame,
            text="Tags (comma separated)",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY, "bold"),
            text_color=Colors.TEXT_SECONDARY
        ).pack(anchor="w", pady=(0, 5))
        
        self.tags_entry = ctk.CTkEntry(
            tags_frame,
            placeholder_text="e.g., exam, chapter1",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY),
            fg_color=Colors.BG_SECONDARY,
            border_color=Colors.BORDER,
            text_color=Colors.TEXT_PRIMARY,
            corner_radius=10,
            height=42
        )
        self.tags_entry.pack(fill="x")
    
    def _create_buttons(self, parent):
        """Create action buttons"""
        btn_frame = ctk.CTkFrame(parent, fg_color="transparent")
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
        
        self.save_btn = ctk.CTkButton(
            btn_frame,
            text="Create Note",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY, "bold"),
            fg_color=Colors.ACCENT_PRIMARY,
            hover_color=Colors.ACCENT_HOVER,
            text_color=Colors.TEXT_PRIMARY,
            corner_radius=10,
            height=45,
            width=130,
            command=self._save
        )
        self.save_btn.pack(side="right")
    
    def _setup_drag_drop(self):
        """Setup drag and drop bindings"""
        # Note: tkinter doesn't have native drag-drop from file explorer
        # This would require tkinterdnd2 or similar library
        # For now, we rely on the file picker
        pass
    
    def _browse_files(self):
        """Open file picker dialog"""
        filetypes = [
            ("All supported", "*.png *.jpg *.jpeg *.bmp *.gif *.webp *.txt *.md *.pdf *.docx *.pptx"),
            ("Image files", "*.png *.jpg *.jpeg *.bmp *.gif *.webp"),
            ("PDF files", "*.pdf"),
            ("Word documents", "*.docx"),
            ("PowerPoint files", "*.pptx"),
            ("Text files", "*.txt *.md"),
        ]
        
        file_path = filedialog.askopenfilename(
            title="Select a file to upload",
            filetypes=filetypes
        )
        
        if file_path:
            self._load_file(file_path)
    
    def _load_file(self, file_path: str):
        """Load and preview selected file"""
        path = Path(file_path)
        
        if not path.exists():
            messagebox.showerror("Error", "File not found")
            return
        
        if not self.fm.is_supported_file(file_path):
            messagebox.showerror("Error", "Unsupported file type")
            return
        
        self.file_path = file_path
        file_type = self.fm.get_file_type(file_path)
        
        # Update UI
        self.file_name_label.configure(text=f"📄 {path.name}")
        
        # Auto-fill title if empty
        if not self.title_entry.get():
            title = path.stem.replace("_", " ").replace("-", " ").title()
            self.title_entry.delete(0, "end")
            self.title_entry.insert(0, title)
        
        # Show preview section
        self.preview_frame.pack(fill="x", pady=(0, 15), after=self.drop_zone)
        
        # Load image preview if it's an image
        if file_type == "image":
            self._load_image_preview(file_path)
            self.ocr_frame.pack(fill="x", pady=(10, 0))
            self.ocr_btn.configure(state="normal")
        else:
            self.image_preview_label.pack_forget()
            self.ocr_frame.pack_forget()
            
            # Load text content
            if file_type == "text":
                success, content = self.fm.read_text_file(file_path)
                if success:
                    self.extracted_text = content
                    self.ocr_text.delete("1.0", "end")
                    self.ocr_text.insert("1.0", content[:5000])  # Limit preview
                    self.ocr_frame.pack(fill="x", pady=(10, 0))
                    self.ocr_btn.pack_forget()
            
            # Load PDF content
            elif file_type == "pdf":
                success, content = self.fm.read_pdf_file(file_path)
                if success:
                    self.extracted_text = content
                    self.ocr_text.delete("1.0", "end")
                    self.ocr_text.insert("1.0", content[:5000])  # Limit preview
                    self.ocr_frame.pack(fill="x", pady=(10, 0))
                    self.ocr_btn.pack_forget()
                else:
                    self.ocr_text.delete("1.0", "end")
                    self.ocr_text.insert("1.0", f"Error: {content}")
                    self.ocr_frame.pack(fill="x", pady=(10, 0))
                    self.ocr_btn.pack_forget()
            
            # Load Word document content
            elif file_type == "docx":
                success, content = self.fm.read_docx_file(file_path)
                if success:
                    self.extracted_text = content
                    self.ocr_text.delete("1.0", "end")
                    self.ocr_text.insert("1.0", content[:5000])  # Limit preview
                    self.ocr_frame.pack(fill="x", pady=(10, 0))
                    self.ocr_btn.pack_forget()
                else:
                    self.ocr_text.delete("1.0", "end")
                    self.ocr_text.insert("1.0", f"Error: {content}")
                    self.ocr_frame.pack(fill="x", pady=(10, 0))
                    self.ocr_btn.pack_forget()
            
            # Load PowerPoint content
            elif file_type == "pptx":
                success, content = self.fm.read_pptx_file(file_path)
                if success:
                    self.extracted_text = content
                    self.ocr_text.delete("1.0", "end")
                    self.ocr_text.insert("1.0", content[:5000])  # Limit preview
                    self.ocr_frame.pack(fill="x", pady=(10, 0))
                    self.ocr_btn.pack_forget()
                else:
                    self.ocr_text.delete("1.0", "end")
                    self.ocr_text.insert("1.0", f"Error: {content}")
                    self.ocr_frame.pack(fill="x", pady=(10, 0))
                    self.ocr_btn.pack_forget()
        
        # Update drop zone to show selected state
        self.drop_icon.configure(text="✅")
        self.drop_label.configure(text="File selected!")
        self.drop_hint.configure(text=f"{path.name}")
        self.browse_btn.configure(text="Change File")
    
    def _load_image_preview(self, file_path: str):
        """Load and display image preview"""
        try:
            with Image.open(file_path) as img:
                # Resize for preview
                max_size = (350, 180)
                img.thumbnail(max_size, Image.Resampling.LANCZOS)
                
                # Convert to CTkImage for HighDPI support
                self.preview_image = ctk.CTkImage(
                    light_image=img,
                    dark_image=img,
                    size=(img.width, img.height)
                )
                
                self.image_preview_label.configure(image=self.preview_image, text="")
                self.image_preview_label.pack(pady=(0, 10))
        except Exception as e:
            print(f"Error loading preview: {e}")
    
    def _run_ocr(self):
        """Run OCR on the loaded image"""
        if not self.file_path:
            return
        
        self.ocr_btn.configure(state="disabled", text="Extracting...")
        self.ocr_status.configure(text="Processing...", text_color=Colors.WARNING)
        self.update()
        
        success, result = self.ocr.extract_text(self.file_path)
        
        if success:
            self.extracted_text = result
            self.ocr_text.delete("1.0", "end")
            self.ocr_text.insert("1.0", result)
            self.ocr_status.configure(text="✓ Text extracted", text_color=Colors.SUCCESS)
        else:
            self.ocr_status.configure(text=f"✗ {result[:30]}...", text_color=Colors.ERROR)
        
        self.ocr_btn.configure(state="normal", text="Extract Text (OCR)")
    
    def _clear_file(self):
        """Clear selected file"""
        self.file_path = None
        self.extracted_text = None
        self.preview_image = None
        
        # Hide preview
        self.preview_frame.pack_forget()
        
        # Reset drop zone
        self.drop_icon.configure(text="📁")
        self.drop_label.configure(text="Drag & drop file here or click to browse")
        self.drop_hint.configure(text="Supports: PNG, JPG, BMP, GIF, TXT, MD")
        self.browse_btn.configure(text="Browse Files")
        
        # Clear OCR text
        self.ocr_text.delete("1.0", "end")
        self.ocr_status.configure(text="")
    
    def _save(self):
        """Save the uploaded note"""
        title = self.title_entry.get().strip()
        
        if not title:
            messagebox.showerror("Error", "Please enter a title for the note.")
            return
        
        # Get content - use full extracted text if available, otherwise from OCR text widget
        if hasattr(self, 'extracted_text') and self.extracted_text:
            content = self.extracted_text
        else:
            content = self.ocr_text.get("1.0", "end-1c").strip()
        
        # Get subject
        subject_name = self.subject_dropdown.get()
        subject_id = self.subject_map.get(subject_name) if subject_name != "None" else None
        
        # Get tags
        tags_text = self.tags_entry.get().strip()
        tags = [t.strip() for t in tags_text.split(",") if t.strip()]
        
        # Determine note type
        note_type = "text"
        if self.file_path:
            note_type = self.fm.get_file_type(self.file_path)
        
        result = {
            'title': title,
            'content': content,
            'subject_id': subject_id,
            'tags': tags,
            'note_type': note_type,
            'file_path': self.file_path,
        }
        
        if self.on_save:
            self.on_save(result)
        
        self.destroy()
