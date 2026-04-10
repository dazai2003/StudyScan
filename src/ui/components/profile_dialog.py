"""
Profile Dialog Component
Dialog for editing user profile information
"""

import customtkinter as ctk
from tkinter import filedialog, messagebox
from typing import Callable, Optional
from pathlib import Path
from PIL import Image

import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))
from config import Colors, Fonts
from src.utils.user_profile import get_profile, save_profile, EDUCATION_LEVELS


class ProfileDialog(ctk.CTkToplevel):
    """Dialog for editing user profile"""
    
    def __init__(self, parent, on_save: Optional[Callable] = None):
        super().__init__(parent)
        
        self.on_save = on_save
        self.profile = get_profile()
        self.selected_picture = self.profile.get("profile_picture", "")
        
        # Window setup
        self.title("Edit Profile")
        self.geometry("450x520")
        self.configure(fg_color=Colors.BG_PRIMARY)
        
        # Make modal
        self.transient(parent)
        self.grab_set()
        
        # Center on parent
        self.update_idletasks()
        x = parent.winfo_x() + (parent.winfo_width() - 450) // 2
        y = parent.winfo_y() + (parent.winfo_height() - 520) // 2
        self.geometry(f"+{x}+{y}")
        
        self._create_widgets()
        self._populate_fields()
    
    def _create_widgets(self):
        """Create dialog widgets"""
        
        # Scrollable container
        scroll = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            scrollbar_button_color=Colors.BORDER
        )
        scroll.pack(fill="both", expand=True, padx=20, pady=15)
        
        # Title
        ctk.CTkLabel(
            scroll,
            text="👤 Your Profile",
            font=(Fonts.FAMILY, 24, "bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack(anchor="w", pady=(0, 20))
        
        # Profile Picture Section
        pic_frame = ctk.CTkFrame(scroll, fg_color=Colors.BG_TERTIARY, corner_radius=12)
        pic_frame.pack(fill="x", pady=(0, 20))
        
        pic_content = ctk.CTkFrame(pic_frame, fg_color="transparent")
        pic_content.pack(fill="x", padx=20, pady=20)
        
        # Picture preview
        self.picture_frame = ctk.CTkFrame(
            pic_content,
            fg_color=Colors.BORDER,
            corner_radius=50,
            width=100,
            height=100
        )
        self.picture_frame.pack(side="left")
        self.picture_frame.pack_propagate(False)
        
        self.picture_label = ctk.CTkLabel(
            self.picture_frame,
            text="👤",
            font=(Fonts.FAMILY, 40),
            text_color=Colors.TEXT_MUTED
        )
        self.picture_label.pack(expand=True)
        
        # Picture buttons
        pic_btns = ctk.CTkFrame(pic_content, fg_color="transparent")
        pic_btns.pack(side="left", padx=20)
        
        ctk.CTkButton(
            pic_btns,
            text="📷 Choose Photo",
            font=(Fonts.FAMILY, 12),
            fg_color=Colors.ACCENT_PRIMARY,
            hover_color=Colors.ACCENT_HOVER,
            text_color=Colors.TEXT_PRIMARY,
            corner_radius=8,
            height=35,
            command=self._choose_picture
        ).pack(fill="x", pady=(0, 8))
        
        ctk.CTkButton(
            pic_btns,
            text="🗑️ Remove",
            font=(Fonts.FAMILY, 12),
            fg_color=Colors.BG_TERTIARY,
            hover_color=Colors.ERROR,
            text_color=Colors.TEXT_SECONDARY,
            corner_radius=8,
            height=35,
            command=self._remove_picture
        ).pack(fill="x")
        
        # Username Field
        ctk.CTkLabel(
            scroll,
            text="Your Name",
            font=(Fonts.FAMILY, 14, "bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack(anchor="w", pady=(0, 5))
        
        self.name_entry = ctk.CTkEntry(
            scroll,
            font=(Fonts.FAMILY, 14),
            fg_color=Colors.BG_SECONDARY,
            border_color=Colors.BORDER,
            text_color=Colors.TEXT_PRIMARY,
            placeholder_text="Enter your name...",
            corner_radius=8,
            height=45
        )
        self.name_entry.pack(fill="x", pady=(0, 20))
        
        # Education Level
        ctk.CTkLabel(
            scroll,
            text="Education Level",
            font=(Fonts.FAMILY, 14, "bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack(anchor="w", pady=(0, 5))
        
        self.education_dropdown = ctk.CTkComboBox(
            scroll,
            values=["Select..."] + EDUCATION_LEVELS,
            font=(Fonts.FAMILY, 14),
            fg_color=Colors.BG_SECONDARY,
            border_color=Colors.BORDER,
            button_color=Colors.ACCENT_PRIMARY,
            dropdown_fg_color=Colors.BG_SECONDARY,
            text_color=Colors.TEXT_PRIMARY,
            corner_radius=8,
            height=45
        )
        self.education_dropdown.pack(fill="x", pady=(0, 30))
        
        # Buttons
        btn_frame = ctk.CTkFrame(scroll, fg_color="transparent")
        btn_frame.pack(fill="x", pady=(10, 0))
        
        ctk.CTkButton(
            btn_frame,
            text="Cancel",
            font=(Fonts.FAMILY, 14),
            fg_color=Colors.BG_TERTIARY,
            hover_color=Colors.BORDER,
            text_color=Colors.TEXT_SECONDARY,
            corner_radius=8,
            height=45,
            width=100,
            command=self.destroy
        ).pack(side="left")
        
        ctk.CTkButton(
            btn_frame,
            text="💾 Save Profile",
            font=(Fonts.FAMILY, 14, "bold"),
            fg_color=Colors.SUCCESS,
            hover_color="#16a34a",
            text_color=Colors.TEXT_PRIMARY,
            corner_radius=8,
            height=45,
            width=150,
            command=self._save
        ).pack(side="right")
    
    def _populate_fields(self):
        """Populate fields with current profile data"""
        # Name
        if self.profile.get("username"):
            self.name_entry.insert(0, self.profile["username"])
        
        # Education
        if self.profile.get("education_level"):
            self.education_dropdown.set(self.profile["education_level"])
        else:
            self.education_dropdown.set("Select...")
        
        # Picture
        self._update_picture_preview()
    
    def _choose_picture(self):
        """Open file dialog to choose profile picture"""
        file_path = filedialog.askopenfilename(
            title="Choose Profile Picture",
            filetypes=[
                ("Image files", "*.png *.jpg *.jpeg *.gif *.bmp"),
                ("All files", "*.*")
            ]
        )
        
        if file_path:
            self.selected_picture = file_path
            self._update_picture_preview()
    
    def _remove_picture(self):
        """Remove profile picture"""
        self.selected_picture = ""
        self._update_picture_preview()
    
    def _update_picture_preview(self):
        """Update the picture preview"""
        if self.selected_picture and Path(self.selected_picture).exists():
            try:
                img = Image.open(self.selected_picture)
                # Crop to square
                min_dim = min(img.width, img.height)
                left = (img.width - min_dim) // 2
                top = (img.height - min_dim) // 2
                img = img.crop((left, top, left + min_dim, top + min_dim))
                img = img.resize((90, 90), Image.Resampling.LANCZOS)
                
                self.picture_image = ctk.CTkImage(
                    light_image=img,
                    dark_image=img,
                    size=(90, 90)
                )
                self.picture_label.configure(image=self.picture_image, text="")
            except Exception as e:
                print(f"Error loading picture: {e}")
                self.picture_label.configure(image=None, text="👤")
        else:
            self.picture_label.configure(image=None, text="👤")
    
    def _save(self):
        """Save profile data"""
        username = self.name_entry.get().strip()
        education = self.education_dropdown.get()
        
        if education == "Select...":
            education = ""
        
        profile = {
            "username": username,
            "education_level": education,
            "profile_picture": self.selected_picture
        }
        
        if save_profile(profile):
            messagebox.showinfo("Success", "Profile saved successfully!")
            
            if self.on_save:
                self.on_save(profile)
            
            self.destroy()
        else:
            messagebox.showerror("Error", "Failed to save profile")
