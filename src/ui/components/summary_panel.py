"""
Summary Panel Component
Side panel for displaying AI-generated summaries
"""

import customtkinter as ctk
import threading
from typing import Callable, Optional
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))
from config import Colors, Fonts


class SummaryPanel(ctk.CTkToplevel):
    """Side panel showing AI-generated summary"""
    
    def __init__(self, parent, note_id: int, note_content: str,
                 summary_type: str = "full", selection_text: str = None):
        super().__init__(parent)
        
        self.note_id = note_id
        self.note_content = note_content
        self.summary_type = summary_type
        self.selection_text = selection_text
        self.current_style = "bullet"
        
        # Window setup
        self.title("✨ AI Summary")
        self.geometry("500x650")
        self.configure(fg_color=Colors.BG_PRIMARY)
        
        # Center on screen
        self.update_idletasks()
        screen_w = self.winfo_screenwidth()
        screen_h = self.winfo_screenheight()
        x = (screen_w - 500) // 2
        y = (screen_h - 650) // 2
        self.geometry(f"+{x}+{y}")
        
        self.attributes("-topmost", True)
        
        self._create_widgets()
        self._load_or_generate_summary()
    
    def _create_widgets(self):
        """Create panel widgets"""
        
        # Header
        header = ctk.CTkFrame(self, fg_color=Colors.BG_SECONDARY, height=60)
        header.pack(fill="x")
        header.pack_propagate(False)
        
        header_content = ctk.CTkFrame(header, fg_color="transparent")
        header_content.pack(fill="both", expand=True, padx=15, pady=10)
        
        ctk.CTkLabel(
            header_content,
            text="✨ AI Summary",
            font=(Fonts.FAMILY, Fonts.SIZE_HEADER_3, "bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack(side="left")
        
        # Close button
        ctk.CTkButton(
            header_content,
            text="✕",
            font=(Fonts.FAMILY, 14),
            fg_color="transparent",
            hover_color=Colors.ERROR,
            text_color=Colors.TEXT_MUTED,
            width=30,
            height=30,
            corner_radius=6,
            command=self.destroy
        ).pack(side="right")
        
        # Summary type tabs
        tabs_frame = ctk.CTkFrame(self, fg_color="transparent")
        tabs_frame.pack(fill="x", padx=15, pady=10)
        
        self.tab_buttons = {}
        tabs = [
            ("Bullet Points", "bullet"),
            ("Key Points", "key_points"),
            ("Paragraph", "paragraph")
        ]
        
        for label, tab_type in tabs:
            btn = ctk.CTkButton(
                tabs_frame,
                text=label,
                font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
                fg_color=Colors.ACCENT_PRIMARY if tab_type == "bullet" else Colors.BG_TERTIARY,
                hover_color=Colors.ACCENT_HOVER,
                text_color=Colors.TEXT_PRIMARY,
                corner_radius=6,
                height=32,
                command=lambda t=tab_type: self._change_style(t)
            )
            btn.pack(side="left", padx=2)
            self.tab_buttons[tab_type] = btn
        
        # Content area
        content_frame = ctk.CTkFrame(self, fg_color="transparent")
        content_frame.pack(fill="both", expand=True, padx=15, pady=(0, 15))
        
        # Loading indicator
        self.loading_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
        
        self.loading_label = ctk.CTkLabel(
            self.loading_frame,
            text="✨ Generating summary...",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY),
            text_color=Colors.ACCENT_PRIMARY
        )
        self.loading_label.pack(pady=20)
        
        self.loading_spinner = ctk.CTkProgressBar(
            self.loading_frame,
            mode="indeterminate",
            progress_color=Colors.ACCENT_PRIMARY,
            fg_color=Colors.BG_TERTIARY,
            width=200
        )
        self.loading_spinner.pack()
        
        # Summary display
        self.summary_display = ctk.CTkTextbox(
            content_frame,
            font=(Fonts.FAMILY, Fonts.SIZE_BODY),
            fg_color=Colors.BG_SECONDARY,
            text_color=Colors.TEXT_PRIMARY,
            corner_radius=12,
            wrap="word"
        )
        
        # Action buttons
        self.action_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.action_frame.pack(fill="x", padx=15, pady=(0, 15))
        
        self.copy_btn = ctk.CTkButton(
            self.action_frame,
            text="📋 Copy",
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
            fg_color=Colors.BG_TERTIARY,
            hover_color=Colors.BORDER,
            text_color=Colors.TEXT_SECONDARY,
            corner_radius=8,
            height=36,
            width=80,
            command=self._copy_summary
        )
        self.copy_btn.pack(side="left", padx=5)
        
        self.save_btn = ctk.CTkButton(
            self.action_frame,
            text="💾 Save",
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
            fg_color=Colors.ACCENT_PRIMARY,
            hover_color=Colors.ACCENT_HOVER,
            text_color=Colors.TEXT_PRIMARY,
            corner_radius=8,
            height=36,
            width=80,
            command=self._save_summary
        )
        self.save_btn.pack(side="left", padx=5)
        
        ctk.CTkButton(
            self.action_frame,
            text="🔄 Regenerate",
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
            fg_color=Colors.BG_TERTIARY,
            hover_color=Colors.BORDER,
            text_color=Colors.TEXT_SECONDARY,
            corner_radius=8,
            height=36,
            width=100,
            command=self._regenerate
        ).pack(side="right", padx=5)
        
        # Status label for inline feedback (no popups)
        self.status_label = ctk.CTkLabel(
            self,
            text="",
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
            text_color=Colors.SUCCESS
        )
        
        # Initially hide action buttons
        self.action_frame.pack_forget()
    
    def _show_loading(self):
        """Show loading state"""
        self.summary_display.pack_forget()
        self.action_frame.pack_forget()
        self.loading_frame.pack(fill="both", expand=True)
        self.loading_spinner.start()
    
    def _show_summary(self, text: str, from_cache: bool = False):
        """Show summary content"""
        self.loading_spinner.stop()
        self.loading_frame.pack_forget()
        
        self.summary_display.pack(fill="both", expand=True)
        self.summary_display.configure(state="normal")
        self.summary_display.delete("1.0", "end")
        
        # Add cache indicator
        if from_cache:
            self.summary_display.insert("1.0", "📌 Saved Summary\n\n" + text)
        else:
            self.summary_display.insert("1.0", text)
        
        self.summary_display.configure(state="disabled")
        
        self.action_frame.pack(fill="x", padx=15, pady=(0, 15))
        
        self.current_summary = text
        self.is_from_cache = from_cache
    
    def _show_error(self, message: str):
        """Show error message"""
        self.loading_spinner.stop()
        self.loading_frame.pack_forget()
        
        self.summary_display.pack(fill="both", expand=True)
        self.summary_display.configure(state="normal")
        self.summary_display.delete("1.0", "end")
        self.summary_display.insert("1.0", f"❌ Error: {message}")
        self.summary_display.configure(state="disabled")
    
    def _load_or_generate_summary(self, style: str = "bullet"):
        """Check for saved summary first, generate if not found"""
        self.current_style = style
        
        # Don't cache selection summaries
        if self.selection_text:
            self._generate_summary(style, force_new=True)
            return
        
        # Check for saved summary
        from src.database.models import SummaryModel
        saved = SummaryModel.get_latest(self.note_id, style)
        
        if saved:
            self._show_summary(saved['content'], from_cache=True)
        else:
            self._generate_summary(style, force_new=True)
    
    def _generate_summary(self, style: str = "bullet", force_new: bool = False):
        """Generate summary in background thread"""
        self.current_style = style
        self._show_loading()
        
        def generate():
            try:
                from src.utils.ai_service import get_ai_service
                
                ai = get_ai_service()
                
                # Use selection text if available, otherwise full content
                text = self.selection_text if self.selection_text else self.note_content
                
                if self.selection_text:
                    result = ai.summarize_selection(text)
                elif style == "key_points":
                    result = ai.extract_key_points(text)
                else:
                    result = ai.generate_summary(text, style)
                
                if result:
                    self.after(0, lambda: self._show_summary(result, from_cache=False))
                else:
                    self.after(0, lambda: self._show_error("Failed to generate summary. Please try again."))
                    
            except Exception as e:
                self.after(0, lambda: self._show_error(str(e)))
        
        thread = threading.Thread(target=generate, daemon=True)
        thread.start()
    
    def _change_style(self, style: str):
        """Change summary style - load saved or generate"""
        # Update tab buttons
        for tab_type, btn in self.tab_buttons.items():
            if tab_type == style:
                btn.configure(fg_color=Colors.ACCENT_PRIMARY)
            else:
                btn.configure(fg_color=Colors.BG_TERTIARY)
        
        self._load_or_generate_summary(style)
    
    def _show_status(self, message: str, color: str = None):
        """Show inline status message that auto-fades"""
        self.status_label.configure(
            text=message,
            text_color=color or Colors.SUCCESS
        )
        self.status_label.pack(pady=(0, 10))
        
        # Auto-hide after 2 seconds
        self.after(2000, lambda: self.status_label.pack_forget())
    
    def _copy_summary(self):
        """Copy summary to clipboard"""
        if hasattr(self, 'current_summary'):
            self.clipboard_clear()
            self.clipboard_append(self.current_summary)
            
            # Inline feedback
            self.copy_btn.configure(text="✓ Copied!")
            self.after(1500, lambda: self.copy_btn.configure(text="📋 Copy"))
    
    def _save_summary(self):
        """Save summary to database"""
        if hasattr(self, 'current_summary'):
            # Don't save if already from cache
            if hasattr(self, 'is_from_cache') and self.is_from_cache:
                self._show_status("📌 Already saved!", Colors.WARNING)
                return
            
            from src.database.models import SummaryModel
            
            SummaryModel.create(
                note_id=self.note_id,
                summary_type=self.current_style,
                content=self.current_summary
            )
            
            self.is_from_cache = True
            
            # Inline feedback
            self.save_btn.configure(text="✓ Saved!", fg_color=Colors.SUCCESS)
            self.after(1500, lambda: self.save_btn.configure(text="💾 Save", fg_color=Colors.ACCENT_PRIMARY))
    
    def _regenerate(self):
        """Regenerate summary (force new)"""
        self._generate_summary(self.current_style, force_new=True)
