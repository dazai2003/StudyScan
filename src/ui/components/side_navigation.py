"""
Side Navigation Component
Sidebar with navigation buttons and active state
"""

import customtkinter as ctk
from typing import Callable, Optional

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))
from config import Colors, Fonts, Dimens, NAV_ITEMS


class NavButton(ctk.CTkButton):
    """Custom navigation button with active state"""
    
    def __init__(self, parent, icon: str, label: str, nav_id: str,
                 on_click: Optional[Callable] = None, **kwargs):
        
        self.nav_id = nav_id
        self.on_click = on_click
        self._is_active = False
        
        # Format text based on icon presence
        if icon and icon.strip():
            display_text = f"  {icon}   {label}"
        else:
            display_text = f"  {label}"
            
        super().__init__(
            parent,
            text=display_text,
            font=(Fonts.FAMILY, Fonts.SIZE_BODY),
            fg_color="transparent",
            hover_color=Colors.BG_TERTIARY,
            text_color=Colors.TEXT_SECONDARY,
            anchor="w",
            corner_radius=Dimens.RADIUS_BTN,
            height=48,
            command=self._handle_click,
            **kwargs
        )
    
    def _handle_click(self):
        """Handle button click"""
        if self.on_click:
            self.on_click(self.nav_id)
    
    def set_active(self, active: bool):
        """Set button active state"""
        self._is_active = active
        
        if active:
            self.configure(
                fg_color=Colors.ACCENT_PRIMARY,
                text_color="#FFFFFF",
                hover_color=Colors.ACCENT_HOVER
            )
        else:
            self.configure(
                fg_color="transparent",
                text_color=Colors.TEXT_SECONDARY,
                hover_color=Colors.BG_TERTIARY
            )
    
    @property
    def is_active(self) -> bool:
        return self._is_active


class SideNavigation(ctk.CTkFrame):
    """Side navigation panel with navigation buttons"""
    
    def __init__(self, parent, on_navigate: Optional[Callable] = None, **kwargs):
        super().__init__(
            parent,
            fg_color=Colors.SIDEBAR,
            corner_radius=0,
            width=240,
            **kwargs
        )
        
        self.on_navigate = on_navigate
        self.nav_buttons: dict[str, NavButton] = {}
        self.current_nav = "dashboard"
        
        # Prevent frame from shrinking
        self.pack_propagate(False)
        self.grid_propagate(False)
        
        self._create_widgets()
    
    def _create_widgets(self):
        """Create navigation widgets"""
        
        # Navigation section label
        nav_label = ctk.CTkLabel(
            self,
            text="MENU",
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL, "bold"),
            text_color=Colors.TEXT_MUTED,
            anchor="w"
        )
        nav_label.pack(padx=20, pady=(30, 15), anchor="w")
        
        # Create navigation buttons
        for item in NAV_ITEMS:
            btn = NavButton(
                self,
                icon=item["icon"],
                label=item["label"],
                nav_id=item["id"],
                on_click=self._handle_nav_click
            )
            btn.pack(padx=15, pady=4, fill="x")
            self.nav_buttons[item["id"]] = btn
        
        # Set initial active state
        self.set_active("dashboard")
        
        # Add spacer
        spacer = ctk.CTkFrame(self, fg_color="transparent", height=20)
        spacer.pack(fill="x", expand=True)
        
        # Bottom section - Stats or info
        self._create_bottom_section()
    
    def _create_bottom_section(self):
        """Create bottom section with app info"""
        bottom_frame = ctk.CTkFrame(
            self,
            fg_color=Colors.BG_TERTIARY,
            corner_radius=12
        )
        bottom_frame.pack(padx=15, pady=(20, 10), fill="x", side="bottom")
        
        # Copyright notice
        ctk.CTkLabel(
            bottom_frame,
            text="© 2026 Vihanga Wimalaweera",
            font=(Fonts.FAMILY, Fonts.SIZE_CAPTION),
            text_color=Colors.TEXT_MUTED,
            anchor="center"
        ).pack(padx=10, pady=10)
    
    def _handle_nav_click(self, nav_id: str):
        """Handle navigation button click"""
        self.set_active(nav_id)
        
        if self.on_navigate:
            self.on_navigate(nav_id)
    
    def set_active(self, nav_id: str):
        """Set active navigation item"""
        self.current_nav = nav_id
        
        for btn_id, btn in self.nav_buttons.items():
            btn.set_active(btn_id == nav_id)
    
    def update_stats(self, notes_count: int, subjects_count: int):
        """Update sidebar statistics (no longer used, kept for compatibility)"""
        pass
    
    def get_current_nav(self) -> str:
        """Get current active navigation"""
        return self.current_nav
