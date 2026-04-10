"""
Image Viewer Panel
Canvas-based image display with zoom, pan, rotate, and layer controls
"""

import customtkinter as ctk
from tkinter import Canvas
from typing import Callable, Optional, Tuple
from pathlib import Path
from PIL import Image, ImageTk, ImageEnhance

import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))
from config import Colors, Fonts


class ImageViewerPanel(ctk.CTkFrame):
    """Advanced image viewer with zoom, pan, rotate, and overlay support"""
    
    def __init__(self, parent, image_path: str = None, ocr_text: str = "",
                 on_region_select: Optional[Callable] = None, **kwargs):
        super().__init__(parent, fg_color=Colors.BG_SECONDARY, corner_radius=12, **kwargs)
        
        self.image_path = image_path
        self.ocr_text = ocr_text
        self.on_region_select = on_region_select
        
        # Image state
        self.original_image: Optional[Image.Image] = None
        self.display_image: Optional[ImageTk.PhotoImage] = None
        self.rotation = 0
        self.zoom_level = 1.0
        self.brightness = 1.0
        self.contrast = 1.0
        
        # Pan state
        self.pan_x = 0
        self.pan_y = 0
        self.drag_start_x = 0
        self.drag_start_y = 0
        
        # View mode: 'image', 'text', 'overlay'
        self.view_mode = 'image'
        
        # Create UI
        self._create_toolbar()
        self._create_canvas()
        
        # Load image if provided
        if image_path:
            self.load_image(image_path)
    
    def _create_toolbar(self):
        """Create image controls toolbar"""
        toolbar = ctk.CTkFrame(self, fg_color=Colors.BG_TERTIARY, height=50, corner_radius=0)
        toolbar.pack(fill="x", padx=10, pady=(10, 0))
        toolbar.pack_propagate(False)
        
        content = ctk.CTkFrame(toolbar, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=10, pady=8)
        
        # Left: View mode toggle
        mode_frame = ctk.CTkFrame(content, fg_color="transparent")
        mode_frame.pack(side="left")
        
        self.mode_var = ctk.StringVar(value="image")
        
        modes = [("🖼️ Image", "image"), ("📝 Text", "text")]
        for text, mode in modes:
            btn = ctk.CTkButton(
                mode_frame,
                text=text,
                font=(Fonts.FAMILY, 11),
                fg_color=Colors.ACCENT_PRIMARY if mode == "image" else Colors.BG_SECONDARY,
                hover_color=Colors.ACCENT_HOVER,
                text_color=Colors.TEXT_PRIMARY,
                width=80,
                height=30,
                corner_radius=6,
                command=lambda m=mode: self._set_view_mode(m)
            )
            btn.pack(side="left", padx=2)
            setattr(self, f"mode_btn_{mode}", btn)
        
        # Center: Zoom controls
        zoom_frame = ctk.CTkFrame(content, fg_color="transparent")
        zoom_frame.pack(side="left", padx=30)
        
        ctk.CTkButton(
            zoom_frame,
            text="−",
            font=(Fonts.FAMILY, 16, "bold"),
            fg_color=Colors.BG_SECONDARY,
            hover_color=Colors.BORDER,
            text_color=Colors.TEXT_PRIMARY,
            width=32,
            height=30,
            corner_radius=6,
            command=self._zoom_out
        ).pack(side="left")
        
        self.zoom_label = ctk.CTkLabel(
            zoom_frame,
            text="100%",
            font=(Fonts.FAMILY, 12),
            text_color=Colors.TEXT_SECONDARY,
            width=50
        )
        self.zoom_label.pack(side="left", padx=5)
        
        ctk.CTkButton(
            zoom_frame,
            text="+",
            font=(Fonts.FAMILY, 16, "bold"),
            fg_color=Colors.BG_SECONDARY,
            hover_color=Colors.BORDER,
            text_color=Colors.TEXT_PRIMARY,
            width=32,
            height=30,
            corner_radius=6,
            command=self._zoom_in
        ).pack(side="left")
        
        ctk.CTkButton(
            zoom_frame,
            text="Fit",
            font=(Fonts.FAMILY, 11),
            fg_color=Colors.BG_SECONDARY,
            hover_color=Colors.BORDER,
            text_color=Colors.TEXT_SECONDARY,
            width=40,
            height=30,
            corner_radius=6,
            command=self._zoom_fit
        ).pack(side="left", padx=(10, 0))
        
        # Right: Rotation & adjustments
        adjust_frame = ctk.CTkFrame(content, fg_color="transparent")
        adjust_frame.pack(side="right")
        
        # Re-run OCR
        ctk.CTkButton(
            adjust_frame,
            text="🔄 OCR",
            font=(Fonts.FAMILY, 11),
            fg_color=Colors.WARNING,
            hover_color="#d97706",
            text_color="#000000",
            width=60,
            height=30,
            corner_radius=6,
            command=self._rerun_ocr
        ).pack(side="left", padx=(0, 10))
        
        # Brightness
        ctk.CTkLabel(
            adjust_frame,
            text="☀️",
            font=(Fonts.FAMILY, 14)
        ).pack(side="left")
        
        self.brightness_slider = ctk.CTkSlider(
            adjust_frame,
            from_=0.5,
            to=1.5,
            number_of_steps=20,
            width=80,
            height=16,
            fg_color=Colors.BORDER,
            progress_color=Colors.ACCENT_PRIMARY,
            button_color=Colors.ACCENT_PRIMARY,
            command=self._on_brightness_change
        )
        self.brightness_slider.set(1.0)
        self.brightness_slider.pack(side="left", padx=(5, 15))
        
        # Rotate buttons
        ctk.CTkButton(
            adjust_frame,
            text="↺",
            font=(Fonts.FAMILY, 16),
            fg_color=Colors.BG_SECONDARY,
            hover_color=Colors.BORDER,
            text_color=Colors.TEXT_PRIMARY,
            width=32,
            height=30,
            corner_radius=6,
            command=self._rotate_left
        ).pack(side="left", padx=2)
        
        ctk.CTkButton(
            adjust_frame,
            text="↻",
            font=(Fonts.FAMILY, 16),
            fg_color=Colors.BG_SECONDARY,
            hover_color=Colors.BORDER,
            text_color=Colors.TEXT_PRIMARY,
            width=32,
            height=30,
            corner_radius=6,
            command=self._rotate_right
        ).pack(side="left", padx=2)
    
    def _create_canvas(self):
        """Create the image canvas"""
        canvas_frame = ctk.CTkFrame(self, fg_color="transparent")
        canvas_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Canvas for image display
        # Canvas for image display
        # Handle tuple colors for standard tkinter Canvas
        bg_color = Colors.BG_PRIMARY
        if isinstance(bg_color, (tuple, list)):
            mode = ctk.get_appearance_mode().lower()
            bg_color = bg_color[1] if mode == "dark" else bg_color[0]
            
        self.canvas = Canvas(
            canvas_frame,
            bg=bg_color,
            highlightthickness=0
        )
        self.canvas.pack(fill="both", expand=True)
        
        # Bind mouse events
        self.canvas.bind("<MouseWheel>", self._on_mouse_wheel)
        self.canvas.bind("<ButtonPress-1>", self._on_drag_start)
        self.canvas.bind("<B1-Motion>", self._on_drag)
        self.canvas.bind("<ButtonRelease-1>", self._on_drag_end)
        self.canvas.bind("<Configure>", self._on_canvas_resize)
        
        # Text display (for text-only mode)
        self.text_display = ctk.CTkTextbox(
            canvas_frame,
            font=(Fonts.FAMILY, 14),
            fg_color=Colors.BG_SECONDARY,
            text_color=Colors.TEXT_PRIMARY,
            corner_radius=8,
            wrap="word"
        )
        # Don't pack yet - only shown in text mode
    
    def load_image(self, image_path: str):
        """Load and display an image"""
        self.image_path = image_path
        
        try:
            from PIL import UnidentifiedImageError
            import os
            
            # Try to handle path
            if not os.path.exists(image_path):
                # Try relative to CWD
                abs_path = os.path.abspath(image_path)
                if os.path.exists(abs_path):
                    image_path = abs_path
                else:
                    raise FileNotFoundError(f"File not found: {image_path}")
            
            self.original_image = Image.open(image_path)
            self.rotation = 0
            self.zoom_level = 1.0
            self.pan_x = 0
            self.pan_y = 0
            self._zoom_fit()
        except Exception as e:
            # Show error on canvas
            self.canvas.delete("all")
            self.canvas.create_text(
                self.canvas.winfo_width() // 2,
                self.canvas.winfo_height() // 2,
                text=f"Error loading image:\n{str(e)}",
                fill=Colors.ERROR,
                justify="center",
                font=(Fonts.FAMILY, 14)
            )
            print(f"Error loading image: {e}")
    
    def set_ocr_text(self, text: str):
        """Set OCR text for overlay"""
        self.ocr_text = text
        if self.view_mode in ['text', 'overlay']:
            self._update_display()
    
    def _set_view_mode(self, mode: str):
        """Set view mode"""
        self.view_mode = mode
        
        # Update button styles
        for m in ['image', 'text', 'overlay']:
            btn = getattr(self, f"mode_btn_{m}", None)
            if btn:
                if m == mode:
                    btn.configure(fg_color=Colors.ACCENT_PRIMARY)
                else:
                    btn.configure(fg_color=Colors.BG_SECONDARY)
        
        self._update_display()
    
    def _update_display(self):
        """Update the display based on current state"""
        if self.view_mode == 'text':
            # Hide canvas, show text
            self.canvas.pack_forget()
            self.text_display.pack(fill="both", expand=True)
            self.text_display.delete("1.0", "end")
            self.text_display.insert("1.0", self.ocr_text or "(No OCR text available)")
        else:
            # Show canvas
            self.text_display.pack_forget()
            self.canvas.pack(fill="both", expand=True)
            self._render_image()
    
    def _render_image(self):
        """Render the image on canvas"""
        if not self.original_image:
            return
        
        # Clear canvas
        self.canvas.delete("all")
        
        # Apply transformations
        img = self.original_image.copy()
        
        # Rotation
        if self.rotation != 0:
            img = img.rotate(-self.rotation, expand=True, resample=Image.Resampling.BICUBIC)
        
        # Brightness/Contrast
        if self.brightness != 1.0:
            enhancer = ImageEnhance.Brightness(img)
            img = enhancer.enhance(self.brightness)
        
        if self.contrast != 1.0:
            enhancer = ImageEnhance.Contrast(img)
            img = enhancer.enhance(self.contrast)
        
        # Zoom
        new_width = int(img.width * self.zoom_level)
        new_height = int(img.height * self.zoom_level)
        
        if new_width > 0 and new_height > 0:
            img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
        
        # Convert to PhotoImage
        self.display_image = ImageTk.PhotoImage(img)
        
        # Calculate position (centered + pan)
        canvas_w = self.canvas.winfo_width()
        canvas_h = self.canvas.winfo_height()
        x = (canvas_w - new_width) // 2 + self.pan_x
        y = (canvas_h - new_height) // 2 + self.pan_y
        
        # Draw image
        self.canvas.create_image(x, y, anchor="nw", image=self.display_image, tags="image")
        
        # Draw overlay if in overlay mode
        if self.view_mode == 'overlay' and self.ocr_text:
            self._draw_text_overlay(x, y, new_width, new_height)
    
    def _draw_text_overlay(self, img_x: int, img_y: int, img_w: int, img_h: int):
        """Draw semi-transparent text overlay"""
        # Simple overlay - just show text in center of image
        # (Full implementation would use OCR bounding boxes)
        
        # Draw semi-transparent background
        overlay_x = img_x + img_w // 4
        overlay_y = img_y + 20
        overlay_w = img_w // 2
        
        self.canvas.create_rectangle(
            overlay_x, overlay_y,
            overlay_x + overlay_w, overlay_y + 100,
            fill="#000000",
            stipple="gray50",
            outline=""
        )
        
        # Draw text preview
        preview = self.ocr_text[:100] + "..." if len(self.ocr_text) > 100 else self.ocr_text
        self.canvas.create_text(
            overlay_x + 10, overlay_y + 10,
            text=preview,
            anchor="nw",
            fill="#ffffff",
            font=(Fonts.FAMILY, 10),
            width=overlay_w - 20
        )
    
    # === Zoom Controls ===
    
    def _zoom_in(self):
        """Zoom in"""
        if self.zoom_level < 4.0:
            self.zoom_level *= 1.25
            self._update_zoom_label()
            self._render_image()
    
    def _zoom_out(self):
        """Zoom out"""
        if self.zoom_level > 0.1:
            self.zoom_level /= 1.25
            self._update_zoom_label()
            self._render_image()
    
    def _zoom_fit(self):
        """Fit image to canvas"""
        if not self.original_image:
            return
        
        canvas_w = max(self.canvas.winfo_width(), 400)
        canvas_h = max(self.canvas.winfo_height(), 300)
        
        img_w = self.original_image.width
        img_h = self.original_image.height
        
        # Account for rotation
        if self.rotation in [90, 270]:
            img_w, img_h = img_h, img_w
        
        # Calculate fit zoom
        zoom_w = (canvas_w - 40) / img_w
        zoom_h = (canvas_h - 40) / img_h
        self.zoom_level = min(zoom_w, zoom_h, 1.0)  # Don't exceed 100%
        
        self.pan_x = 0
        self.pan_y = 0
        self._update_zoom_label()
        self._render_image()
    
    def _update_zoom_label(self):
        """Update zoom percentage display"""
        percent = int(self.zoom_level * 100)
        self.zoom_label.configure(text=f"{percent}%")
    
    # === Rotation ===
    
    def _rotate_left(self):
        """Rotate 90° counter-clockwise"""
        self.rotation = (self.rotation - 90) % 360
        self._render_image()
    
    def _rotate_right(self):
        """Rotate 90° clockwise"""
        self.rotation = (self.rotation + 90) % 360
        self._render_image()
    
    # === Brightness ===
    
    def _on_brightness_change(self, value):
        """Handle brightness slider change"""
        self.brightness = value
        self._render_image()
    
    # === Mouse Events ===
    
    def _on_mouse_wheel(self, event):
        """Handle mouse wheel for zoom"""
        if event.delta > 0:
            self._zoom_in()
        else:
            self._zoom_out()
    
    def _on_drag_start(self, event):
        """Start pan drag"""
        self.drag_start_x = event.x - self.pan_x
        self.drag_start_y = event.y - self.pan_y
    
    def _on_drag(self, event):
        """Handle pan drag"""
        self.pan_x = event.x - self.drag_start_x
        self.pan_y = event.y - self.drag_start_y
        self._render_image()
    
    def _on_drag_end(self, event):
        """End pan drag"""
        pass
    
    def _on_canvas_resize(self, event):
        """Handle canvas resize"""
        if self.original_image:
            self._render_image()
    
    # === OCR ===
    
    def _rerun_ocr(self):
        """Re-run OCR on the image"""
        if not self.image_path:
            return
        
        from src.utils.ocr_manager import get_ocr_manager
        
        ocr = get_ocr_manager()
        if ocr.is_available:
            success, text = ocr.extract_text(self.image_path)
            if success:
                self.ocr_text = text
                
                # Notify parent if callback set
                if hasattr(self, 'on_ocr_complete') and self.on_ocr_complete:
                    self.on_ocr_complete(text)
            
            # Update if in text/overlay mode
            if self.view_mode in ['text', 'overlay']:
                self._update_display()
    
    # === Public Methods ===
    
    def get_current_text(self) -> str:
        """Get the OCR text"""
        return self.ocr_text
    
    def set_on_ocr_complete(self, callback: Callable):
        """Set callback for OCR completion"""
        self.on_ocr_complete = callback
