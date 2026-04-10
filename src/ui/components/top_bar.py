"""
Top Bar Component
Application header with macOS/iOS inspired design
"""

import customtkinter as ctk
from typing import Callable, Optional
from datetime import datetime
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))
from config import Colors, Fonts, APP_NAME


class TopBar(ctk.CTkFrame):
    """Top navigation bar with macOS/iOS inspired design"""
    
    def __init__(self, parent, on_new_note: Optional[Callable] = None,
                 on_search: Optional[Callable] = None, **kwargs):
        super().__init__(
            parent,
            fg_color=Colors.BG_SECONDARY,
            corner_radius=0,
            height=70,
            **kwargs
        )
        
        self.on_new_note = on_new_note
        self.on_search = on_search
        self.clock_update_id = None
        
        # Prevent frame from shrinking
        self.pack_propagate(False)
        self.grid_propagate(False)
        
        self._create_widgets()
        self._start_clock()
    
    def _create_widgets(self):
        """Create top bar widgets with macOS alignment"""
        
        # Configure grid - single row, balanced columns
        self.grid_columnconfigure(0, weight=1)  # Logo (left)
        self.grid_columnconfigure(1, weight=1)  # Clock (center)
        self.grid_columnconfigure(2, weight=1)  # Profile (right)
        
        # All elements in single row with vertical centering
        self.grid_rowconfigure(0, weight=1)
        
        # Left section - App title/logo
        self._create_logo_section()
        
        # Center section - Real-time clock
        self._create_clock_section()
        
        # Right section - Profile picture
        self._create_profile_section()
    
    def _create_logo_section(self):
        """Create logo section aligned left"""
        from PIL import Image
        
        logo_frame = ctk.CTkFrame(self, fg_color="transparent")
        logo_frame.grid(row=0, column=0, padx=(24, 0), sticky="w")
        
        # Load logo images for both themes
        media_path = Path(__file__).parent.parent.parent / "media"
        dark_logo_path = media_path / "StudyScan_Logo.png"
        light_logo_path = media_path / "StudyScan_Logo_light.png"
        
        if dark_logo_path.exists():
            try:
                dark_logo_img = Image.open(dark_logo_path)
                
                # Scale to fit height of 40px
                aspect = dark_logo_img.width / dark_logo_img.height
                new_height = 40
                new_width = int(new_height * aspect)
                
                # Resize dark logo
                dark_logo_resized = dark_logo_img.resize((new_width, new_height), Image.Resampling.LANCZOS)
                
                # Load and resize light logo to match
                if light_logo_path.exists():
                    light_logo_img = Image.open(light_logo_path)
                    light_logo_resized = light_logo_img.resize((new_width, new_height), Image.Resampling.LANCZOS)
                else:
                    light_logo_resized = dark_logo_resized
                
                self.logo_image = ctk.CTkImage(
                    light_image=light_logo_resized,
                    dark_image=dark_logo_resized,
                    size=(new_width, new_height)
                )
                
                logo_label = ctk.CTkLabel(
                    logo_frame,
                    image=self.logo_image,
                    text=""
                )
                logo_label.pack()
            except Exception as e:
                print(f"Error loading logo: {e}")
                self._create_fallback_logo(logo_frame)
        else:
            self._create_fallback_logo(logo_frame)
    
    def _create_fallback_logo(self, parent):
        """Create fallback text logo if image not found"""
        ctk.CTkLabel(
            parent,
            text="📖 StudyScan",
            font=(Fonts.FAMILY, 16, "bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack()
    
    def _create_clock_section(self):
        """Create center-aligned clock display with macOS styling"""
        clock_frame = ctk.CTkFrame(self, fg_color="transparent")
        clock_frame.grid(row=0, column=1, sticky="")
        
        # macOS-style clock container (pill shape) - auto-sizing
        clock_container = ctk.CTkFrame(
            clock_frame,
            fg_color=("#e8e8e8", "#2a2d3a"),  # Light/Dark mode colors
            corner_radius=20
        )
        clock_container.pack()
        
        # Inner container for content with proper padding
        content_frame = ctk.CTkFrame(clock_container, fg_color="transparent")
        content_frame.pack(padx=20, pady=10)
        
        # Time display
        self.time_label = ctk.CTkLabel(
            content_frame,
            text="00:00:00 PM",
            font=(Fonts.FAMILY, 13, "bold"),
            text_color=Colors.ACCENT_PRIMARY
        )
        self.time_label.pack(side="left", padx=(0, 12))
        
        # Subtle separator
        separator = ctk.CTkLabel(
            content_frame,
            text="•",
            font=(Fonts.FAMILY, 10),
            text_color=("#999999", "#666666")
        )
        separator.pack(side="left", padx=(0, 12))
        
        # Date display
        self.date_label = ctk.CTkLabel(
            content_frame,
            text="Wednesday, Jan 28",
            font=(Fonts.FAMILY, 13),
            text_color=Colors.TEXT_SECONDARY
        )
        self.date_label.pack(side="left")
    
    def _create_profile_section(self):
        """Create right-aligned perfectly circular profile picture"""
        from PIL import Image
        from src.utils.user_profile import get_profile
        
        profile_frame = ctk.CTkFrame(self, fg_color="transparent")
        profile_frame.grid(row=0, column=2, padx=(0, 24), sticky="e")
        
        self.profile = get_profile()
        
        # Use CTkLabel with circular image instead of button for perfect circle
        self.profile_label = ctk.CTkLabel(
            profile_frame,
            text="",
            fg_color="transparent"
        )
        self.profile_label.pack()
        
        # Bind click event
        self.profile_label.bind("<Button-1>", lambda e: self._show_profile_dialog())
        self.profile_label.configure(cursor="hand2")  # Change cursor on hover
        
        # Update profile picture if exists
        self._update_profile_button()
    
    def _update_profile_button(self):
        """Create perfectly circular profile picture with ring effect"""
        from PIL import Image, ImageDraw
        from src.utils.user_profile import get_profile
        
        profile = get_profile()
        pic_path = profile.get("profile_picture", "")
        
        if pic_path and Path(pic_path).exists():
            try:
                # Load image
                img = Image.open(pic_path).convert('RGB')
                
                # Crop to square from center
                min_dim = min(img.width, img.height)
                left = (img.width - min_dim) // 2
                top = (img.height - min_dim) // 2
                img = img.crop((left, top, left + min_dim, top + min_dim))
                
                # Create larger image for better quality
                size = 120
                img = img.resize((size, size), Image.Resampling.LANCZOS)
                
                # Create circular mask
                mask = Image.new('L', (size, size), 0)
                draw = ImageDraw.Draw(mask)
                draw.ellipse((0, 0, size, size), fill=255)
                
                # Apply mask to create circular image
                output = Image.new('RGB', (size, size), (42, 45, 58))  # Background color
                output.paste(img, (0, 0))
                
                # Apply circular mask
                circular = Image.new('RGB', (size, size), (42, 45, 58))
                circular.paste(output, mask=mask)
                
                # Add ring effect
                ring_width = 4
                draw = ImageDraw.Draw(circular)
                draw.ellipse(
                    (ring_width//2, ring_width//2, size - ring_width//2, size - ring_width//2),
                    outline=(61, 138, 247),  # Accent blue
                    width=ring_width
                )
                
                # Create CTkImage
                self.profile_image = ctk.CTkImage(
                    light_image=circular,
                    dark_image=circular,
                    size=(48, 48)
                )
                
                # Update label
                self.profile_label.configure(image=self.profile_image, text="")
                
            except Exception as e:
                print(f"Error loading profile pic: {e}")
                self._reset_profile_button()
        else:
            self._reset_profile_button()
    
    def _reset_profile_button(self):
        """Reset profile to default icon"""
        # Create default circular icon
        from PIL import Image, ImageDraw
        
        size = 120
        img = Image.new('RGB', (size, size), (61, 138, 247))  # Accent color
        draw = ImageDraw.Draw(img)
        
        # Draw simple user icon
        # Head circle
        head_size = 30
        head_x = size // 2
        head_y = size // 2 - 10
        draw.ellipse(
            (head_x - head_size//2, head_y - head_size//2, 
             head_x + head_size//2, head_y + head_size//2),
            fill='white'
        )
        
        # Body arc
        body_width = 50
        body_height = 40
        body_y = head_y + head_size//2 - 5
        draw.ellipse(
            (head_x - body_width//2, body_y, 
             head_x + body_width//2, body_y + body_height),
            fill='white'
        )
        
        # Make circular
        mask = Image.new('L', (size, size), 0)
        draw_mask = ImageDraw.Draw(mask)
        draw_mask.ellipse((0, 0, size, size), fill=255)
        
        circular = Image.new('RGB', (size, size), (42, 45, 58))
        circular.paste(img, mask=mask)
        
        # Add ring
        draw = ImageDraw.Draw(circular)
        draw.ellipse((2, 2, size-2, size-2), outline=(61, 138, 247), width=3)
        
        self.profile_image = ctk.CTkImage(
            light_image=circular,
            dark_image=circular,
            size=(48, 48)
        )
        
        self.profile_label.configure(image=self.profile_image, text="")
    
    def _start_clock(self):
        """Start the real-time clock update"""
        self._update_clock()
    
    def _update_clock(self):
        """Update clock display with current time and date"""
        now = datetime.now()
        
        # Format time (12-hour format with AM/PM)
        time_str = now.strftime("%I:%M:%S %p").lstrip("0")  # Remove leading zero
        
        # Format date (e.g., "Wednesday, Jan 28")
        date_str = now.strftime("%A, %b %d")
        
        # Update labels
        self.time_label.configure(text=time_str)
        self.date_label.configure(text=date_str)
        
        # Schedule next update (1000ms = 1 second)
        self.clock_update_id = self.after(1000, self._update_clock)
    
    def _show_profile_dialog(self):
        """Show profile edit dialog"""
        from src.ui.components.profile_dialog import ProfileDialog
        
        def on_save(profile):
            self._update_profile_button()
            # Try to update dashboard if available
            try:
                main_window = self.winfo_toplevel()
                if hasattr(main_window, 'refresh_dashboard'):
                    main_window.refresh_dashboard()
            except:
                pass
        
        ProfileDialog(self.winfo_toplevel(), on_save=on_save)
    
    def destroy(self):
        """Clean up clock timer when widget is destroyed"""
        if self.clock_update_id:
            self.after_cancel(self.clock_update_id)
        super().destroy()