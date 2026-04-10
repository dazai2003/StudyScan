"""
Card Component
Reusable card for displaying notes, subjects, etc.
"""

import customtkinter as ctk
from typing import Callable, Optional

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))
from config import Colors, Fonts


class Card(ctk.CTkFrame):
    """Reusable card component for content display"""
    
    def __init__(self, parent, title: str = "", subtitle: str = "",
                 icon: str = "", color: str = None, 
                 on_click: Optional[Callable] = None,
                 show_actions: bool = True, **kwargs):
        
        super().__init__(
            parent,
            fg_color=Colors.CARD,
            corner_radius=16,
            border_width=1,
            border_color=Colors.BORDER,
            **kwargs
        )
        
        self.title = title
        self.subtitle = subtitle
        self.icon = icon
        self.color = color or Colors.ACCENT_PRIMARY
        self.on_click = on_click
        self.show_actions = show_actions
        
        self._create_widgets()
        self._setup_hover_effects()
    
    def _create_widgets(self):
        """Create card widgets"""
        
        # Main content frame
        content_frame = ctk.CTkFrame(self, fg_color="transparent")
        content_frame.pack(fill="both", expand=True, padx=16, pady=16)
        
        # Header with icon and color indicator
        header_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
        header_frame.pack(fill="x", pady=(0, 10))
        
        # Color indicator bar
        color_bar = ctk.CTkFrame(
            header_frame,
            fg_color=self.color,
            corner_radius=4,
            width=4,
            height=40
        )
        color_bar.pack(side="left", padx=(0, 12))
        
        # Icon if provided
        if self.icon:
            icon_label = ctk.CTkLabel(
                header_frame,
                text=self.icon,
                font=(Fonts.FAMILY, 24),
                text_color=Colors.TEXT_PRIMARY
            )
            icon_label.pack(side="left", padx=(0, 10))
        
        # Title and subtitle container
        text_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
        text_frame.pack(side="left", fill="x", expand=True)
        
        # Title
        self.title_label = ctk.CTkLabel(
            text_frame,
            text=self.title,
            font=(Fonts.FAMILY, Fonts.SIZE_BODY, "bold"),
            text_color=Colors.TEXT_PRIMARY,
            anchor="w"
        )
        self.title_label.pack(fill="x", anchor="w")
        
        # Subtitle
        if self.subtitle:
            self.subtitle_label = ctk.CTkLabel(
                text_frame,
                text=self.subtitle,
                font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
                text_color=Colors.TEXT_SECONDARY,
                anchor="w"
            )
            self.subtitle_label.pack(fill="x", anchor="w")
        
        # Actions area
        if self.show_actions:
            actions_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
            actions_frame.pack(fill="x", pady=(10, 0))
            
            # View button
            self.view_btn = ctk.CTkButton(
                actions_frame,
                text="View",
                font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
                fg_color=Colors.BG_TERTIARY,
                hover_color=Colors.BORDER,
                text_color=Colors.TEXT_SECONDARY,
                corner_radius=8,
                height=32,
                width=70,
                command=self._handle_click
            )
            self.view_btn.pack(side="left", padx=(0, 8))
    
    def _setup_hover_effects(self):
        """Setup hover effects for the card"""
        def on_enter(e):
            self.configure(border_color=self.color)
        
        def on_leave(e):
            self.configure(border_color=Colors.BORDER)
        
        self.bind("<Enter>", on_enter)
        self.bind("<Leave>", on_leave)
        
        # Make entire card clickable
        if self.on_click:
            self.bind("<Button-1>", lambda e: self._handle_click())
    
    def _handle_click(self):
        """Handle card click"""
        if self.on_click:
            self.on_click()
    
    def update_content(self, title: str = None, subtitle: str = None, 
                       icon: str = None, color: str = None):
        """Update card content"""
        if title:
            self.title = title
            self.title_label.configure(text=title)
        
        if subtitle and hasattr(self, 'subtitle_label'):
            self.subtitle = subtitle
            self.subtitle_label.configure(text=subtitle)
        
        if color:
            self.color = color


class StatCard(ctk.CTkFrame):
    """Statistics card for dashboard"""
    
    def __init__(self, parent, title: str, value: str, icon: str,
                 color: str = None, **kwargs):
        
        super().__init__(
            parent,
            fg_color=Colors.CARD,
            corner_radius=16,
            border_width=1,
            border_color=Colors.BORDER,
            **kwargs
        )
        
        self.color = color or Colors.ACCENT_PRIMARY
        
        self._create_widgets(title, value, icon)
    
    def _create_widgets(self, title: str, value: str, icon: str):
        """Create stat card widgets"""
        
        content = ctk.CTkFrame(self, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=24, pady=20)
        
        # Top Row: Value (Left) and Icon (Right)
        top_row = ctk.CTkFrame(content, fg_color="transparent")
        top_row.pack(fill="x", pady=(0, 4))
        
        # Value (Hero)
        self.value_label = ctk.CTkLabel(
            top_row,
            text=value,
            font=(Fonts.FAMILY, 40, "bold"),
            text_color=Colors.TEXT_PRIMARY
        )
        self.value_label.pack(side="left", anchor="w")
        
        # Icon (Subtle, colored)
        if icon:
            icon_label = ctk.CTkLabel(
                top_row,
                text=icon,
                font=(Fonts.FAMILY, 24),
                text_color=self.color  # Use category color
            )
            icon_label.pack(side="right", anchor="e")
            
        # Title (Quiet label)
        title_label = ctk.CTkLabel(
            content,
            text=title,
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
            text_color=Colors.TEXT_MUTED  # Muted color
        )
        title_label.pack(anchor="w")
    
    def update_value(self, value: str):
        """Update the stat value"""
        self.value_label.configure(text=value)


class NoteCard(ctk.CTkFrame):
    """Specialized card for displaying notes"""
    
    def __init__(self, parent, note_id: int, title: str, content: str = "",
                 subject_name: str = "", subject_color: str = "",
                 tags: list = None, created_at: str = "",
                 on_click: Optional[Callable] = None,
                 on_edit: Optional[Callable] = None,
                 on_delete: Optional[Callable] = None,
                 **kwargs):
        
        super().__init__(
            parent,
            fg_color=Colors.CARD,
            corner_radius=12,
            border_width=1,
            border_color=Colors.BORDER,
            height=140,
            **kwargs
        )
        
        self.note_id = note_id
        self.on_click = on_click
        self.on_edit = on_edit
        self.on_delete = on_delete
        self.subject_color = subject_color or Colors.ACCENT_PRIMARY
        
        self._create_widgets(title, content, subject_name, tags or [], created_at)
        self._setup_hover()
    
    def _create_widgets(self, title: str, content: str, subject_name: str,
                        tags: list, created_at: str):
        """Create note card widgets"""
        
        content_frame = ctk.CTkFrame(self, fg_color="transparent")
        content_frame.pack(fill="both", expand=True, padx=10, pady=8)
        
        # Subject indicator
        if subject_name:
            subject_frame = ctk.CTkFrame(
                content_frame,
                fg_color=self.subject_color,
                corner_radius=6,
                height=20
            )
            subject_frame.pack(anchor="w", pady=(0, 8))
            
            ctk.CTkLabel(
                subject_frame,
                text=f"  {subject_name}  ",
                font=(Fonts.FAMILY, Fonts.SIZE_CAPTION),
                text_color=Colors.TEXT_PRIMARY
            ).pack(padx=6, pady=2)
        
        # Title
        ctk.CTkLabel(
            content_frame,
            text=title,
            font=(Fonts.FAMILY, Fonts.SIZE_BODY, "bold"),
            text_color=Colors.TEXT_PRIMARY,
            anchor="w",
            wraplength=250
        ).pack(fill="x", anchor="w")
        
        # Content preview
        if content:
            # Short preview (1 line)
            preview = content[:50] + "..." if len(content) > 50 else content
            ctk.CTkLabel(
                content_frame,
                text=preview,
                font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
                text_color=Colors.TEXT_SECONDARY,
                anchor="w",
                wraplength=250,
                justify="left"
            ).pack(fill="x", anchor="w", pady=(2, 0))
        
        # Tags
        if tags:
            tags_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
            tags_frame.pack(fill="x", pady=(4, 0), anchor="w")
            
            for tag in tags[:3]:  # Show max 3 tags
                tag_label = ctk.CTkLabel(
                    tags_frame,
                    text=f"#{tag.get('name', tag) if isinstance(tag, dict) else tag}",
                    font=(Fonts.FAMILY, Fonts.SIZE_CAPTION),
                    text_color=Colors.ACCENT_SECONDARY,
                    fg_color=Colors.BG_TERTIARY,
                    corner_radius=4,
                    padx=6,
                    pady=2
                )
                tag_label.pack(side="left", padx=(0, 6))
        
        # Footer - date and actions
        footer = ctk.CTkFrame(content_frame, fg_color="transparent")
        footer.pack(fill="x", pady=(4, 0))
        
        if created_at:
            date_str = created_at.split("T")[0] if "T" in str(created_at) else str(created_at)[:10]
            ctk.CTkLabel(
                footer,
                text=date_str,
                font=(Fonts.FAMILY, Fonts.SIZE_CAPTION),
                text_color=Colors.TEXT_MUTED
            ).pack(side="left")
        
        # Action buttons
        if self.on_delete:
            ctk.CTkButton(
                footer,
                text="🗑",
                font=(Fonts.FAMILY, 14),
                fg_color="transparent",
                hover_color=Colors.ERROR,
                text_color=Colors.TEXT_MUTED,
                width=30,
                height=30,
                corner_radius=6,
                command=lambda: self.on_delete(self.note_id)
            ).pack(side="right")
        
        if self.on_edit:
            ctk.CTkButton(
                footer,
                text="✏️",
                font=(Fonts.FAMILY, 14),
                fg_color="transparent",
                hover_color=Colors.BORDER,
                text_color=Colors.TEXT_MUTED,
                width=30,
                height=30,
                corner_radius=6,
                command=lambda: self.on_edit(self.note_id)
            ).pack(side="right", padx=(0, 5))
    
    def _setup_hover(self):
        """Setup hover effects"""
        def on_enter(e):
            self.configure(border_color=self.subject_color)
        
        def on_leave(e):
            self.configure(border_color=Colors.BORDER)
        
        self.bind("<Enter>", on_enter)
        self.bind("<Leave>", on_leave)
        
        # Make entire card clickable including all children
        if self.on_click:
            self._bind_click_recursive(self)
    
    def _bind_click_recursive(self, widget):
        """Bind click event to widget and all its children, excluding buttons"""
        # Skip buttons - they have their own commands
        if isinstance(widget, ctk.CTkButton):
            return
        
        widget.bind("<Button-1>", lambda e: self.on_click(self.note_id))
        for child in widget.winfo_children():
            self._bind_click_recursive(child)
