"""
State Viewer Component
Standardized display for Loading, Empty, and Error states
aaa-quality professional state management
"""

import customtkinter as ctk
from typing import Callable, Optional
from config import Colors, Fonts, Dimens


class StateViewer(ctk.CTkFrame):
    """Component to handle different UI states (Loading, Empty, Error)"""
    
    def __init__(self, parent, **kwargs):
        super().__init__(parent, fg_color="transparent", **kwargs)
        
        # Center content
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        self.content_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.content_frame.grid(row=0, column=0, sticky="nsew")
        self.content_frame.grid_columnconfigure(0, weight=1)
        self.content_frame.grid_rowconfigure((0, 4), weight=1)  # Spacers
    
    def show_empty(self, title: str = "No Items Found", 
                  description: str = "Create your first item to get started.", 
                  action_text: Optional[str] = None,
                  action_command: Optional[Callable] = None):
        """Show empty state"""
        self._clear()
        
        # Icon (Text-based for now)
        ctk.CTkLabel(
            self.content_frame,
            text="📂",
            font=(Fonts.FAMILY, 48),
            text_color=Colors.TEXT_MUTED
        ).grid(row=1, column=0, pady=(0, Dimens.PAD_MD))
        
        # Title
        ctk.CTkLabel(
            self.content_frame,
            text=title,
            font=(Fonts.FAMILY, Fonts.SIZE_HEADER_2, "bold"),
            text_color=Colors.TEXT_PRIMARY
        ).grid(row=2, column=0, pady=(0, Dimens.PAD))
        
        # Description
        ctk.CTkLabel(
            self.content_frame,
            text=description,
            font=(Fonts.FAMILY, Fonts.SIZE_BODY),
            text_color=Colors.TEXT_SECONDARY
        ).grid(row=3, column=0, pady=(0, Dimens.PAD_LG))
        
        # Action Button
        if action_text and action_command:
            ctk.CTkButton(
                self.content_frame,
                text=action_text,
                command=action_command,
                font=(Fonts.FAMILY, Fonts.SIZE_BODY, "bold"),
                fg_color=Colors.ACCENT_PRIMARY,
                hover_color=Colors.ACCENT_HOVER,
                text_color=Colors.TEXT_PRIMARY,
                corner_radius=Dimens.RADIUS_BTN,
                height=Dimens.HEIGHT_BTN
            ).grid(row=5, column=0)
            
    def show_loading(self, message: str = "Loading..."):
        """Show loading state"""
        self._clear()
        
        # Use progress bar as spinner replacement
        progress = ctk.CTkProgressBar(
            self.content_frame,
            width=200,
            height=4,
            corner_radius=2,
            progress_color=Colors.ACCENT_PRIMARY,
            fg_color=Colors.BG_TERTIARY
        )
        progress.grid(row=2, column=0, pady=(0, Dimens.PAD_MD))
        progress.configure(mode="indeterminate")
        progress.start()
        
        # Message
        ctk.CTkLabel(
            self.content_frame,
            text=message,
            font=(Fonts.FAMILY, Fonts.SIZE_BODY),
            text_color=Colors.TEXT_SECONDARY
        ).grid(row=3, column=0)
        
    def show_error(self, message: str = "Unable to process request.", 
                  retry_command: Optional[Callable] = None):
        """Show error state"""
        self._clear()
        
        # Error Icon
        ctk.CTkLabel(
            self.content_frame,
            text="⚠️", 
            font=(Fonts.FAMILY, 48),
            text_color=Colors.ERROR
        ).grid(row=1, column=0, pady=(0, Dimens.PAD_MD))
        
        # Message
        ctk.CTkLabel(
            self.content_frame,
            text=message,
            font=(Fonts.FAMILY, Fonts.SIZE_BODY),
            text_color=Colors.TEXT_PRIMARY,
            wraplength=400
        ).grid(row=2, column=0, pady=(0, Dimens.PAD_LG))
        
        # Retry Button
        if retry_command:
            ctk.CTkButton(
                self.content_frame,
                text="Try Again",
                command=retry_command,
                font=(Fonts.FAMILY, Fonts.SIZE_BODY),
                fg_color="transparent",
                border_width=1,
                border_color=Colors.BORDER,
                text_color=Colors.TEXT_PRIMARY,
                hover_color=Colors.BG_TERTIARY,
                corner_radius=Dimens.RADIUS_BTN,
                height=Dimens.HEIGHT_BTN
            ).grid(row=3, column=0)
            
    def _clear(self):
        """Clear current content"""
        for widget in self.content_frame.winfo_children():
            widget.destroy()
