"""
Settings Screen
Application settings and preferences
"""

import customtkinter as ctk
from typing import Optional

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))
from config import Colors, Fonts, Dimens, APP_NAME, APP_VERSION, TESSERACT_PATH, DATABASE_PATH, DATA_DIR
from src.utils.file_manager import FileManager


class SettingsScreen(ctk.CTkFrame):
    """Settings and preferences screen"""
    
    def __init__(self, parent, **kwargs):
        super().__init__(parent, fg_color=Colors.BG_PRIMARY, **kwargs)
        
        self._create_widgets()
    
    def _create_widgets(self):
        """Create screen widgets"""
        
        # Scrollable container
        scroll = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            scrollbar_button_color=Colors.BORDER,
            scrollbar_button_hover_color=Colors.ACCENT_PRIMARY
        )
        scroll.pack(fill="both", expand=True, padx=30, pady=20)
        
        # Header
        ctk.CTkLabel(
            scroll,
            text="Settings",
            font=(Fonts.FAMILY, Fonts.SIZE_HEADER_1, "bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack(anchor="w", pady=(0, Dimens.PAD))
        
        ctk.CTkLabel(
            scroll,
            text="Customize your StudyScan experience.",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY),
            text_color=Colors.TEXT_SECONDARY
        ).pack(anchor="w", pady=(0, 25))
        
        # Appearance section
        self._create_appearance_section(scroll)
        
        # Study & Revision section
        self._create_study_section(scroll)
        
        # AI Features section
        self._create_ai_section(scroll)
        
        # Storage section
        self._create_storage_section(scroll)
        
        # OCR section
        self._create_ocr_section(scroll)
        
        # About section
        self._create_about_section(scroll)
    
    def _create_section_header(self, parent, title: str):
        """Create a section header"""
        header = ctk.CTkFrame(parent, fg_color="transparent")
        header.pack(fill="x", pady=(Dimens.PAD_LG, Dimens.PAD))
        
        ctk.CTkLabel(
            header,
            text=title,
            font=(Fonts.FAMILY, Fonts.SIZE_HEADER_3, "bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack(anchor="w")
    
    def _create_setting_row(self, parent, label: str, description: str = None):
        """Create a setting row"""
        row = ctk.CTkFrame(
            parent,
            fg_color=Colors.CARD,
            corner_radius=12
        )
        row.pack(fill="x", pady=5)
        
        content = ctk.CTkFrame(row, fg_color="transparent")
        content.pack(fill="x", padx=20, pady=15)
        
        text_frame = ctk.CTkFrame(content, fg_color="transparent")
        text_frame.pack(side="left", fill="x", expand=True)
        
        ctk.CTkLabel(
            text_frame,
            text=label,
            font=(Fonts.FAMILY, Fonts.SIZE_BODY, "bold"),
            text_color=Colors.TEXT_PRIMARY,
            anchor="w"
        ).pack(fill="x")
        
        if description:
            ctk.CTkLabel(
                text_frame,
                text=description,
                font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
                text_color=Colors.TEXT_SECONDARY,
                anchor="w"
            ).pack(fill="x")
        
        return content
    
    def _create_appearance_section(self, parent):
        """Create appearance settings section"""
        self._create_section_header(parent, "Appearance")
        
        # Theme setting
        row = self._create_setting_row(
            parent, 
            "Theme Mode",
            "Select interface color theme"
        )
        
        self.theme_switch = ctk.CTkSegmentedButton(
            row,
            values=["Light", "Dark"],
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
            fg_color=Colors.BG_TERTIARY,
            selected_color=Colors.ACCENT_PRIMARY,
            selected_hover_color=Colors.ACCENT_HOVER,
            unselected_color=Colors.BG_TERTIARY,
            unselected_hover_color=Colors.BORDER,
            text_color=Colors.TEXT_PRIMARY,
            corner_radius=8,
            command=self._on_theme_change
        )
        # Get current theme
        current = ctk.get_appearance_mode()
        self.theme_switch.set(current.capitalize() if current in ["dark", "light"] else "Dark")
        self.theme_switch.pack(side="right")
        

        

    
    def _create_study_section(self, parent):
        """Create study & revision settings section"""
        self._create_section_header(parent, "Study & Revision")
        
        # Session duration
        row = self._create_setting_row(
            parent,
            "Session Duration",
            "Duration for study sessions"
        )
        
        self.session_duration = ctk.CTkComboBox(
            row,
            values=["25 min", "45 min", "60 min", "90 min"],
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
            fg_color=Colors.BG_TERTIARY,
            border_color=Colors.BORDER,
            button_color=Colors.ACCENT_PRIMARY,
            button_hover_color=Colors.ACCENT_HOVER,
            dropdown_fg_color=Colors.CARD,
            dropdown_hover_color=Colors.BG_TERTIARY,
            width=120,
            state="readonly"
        )
        self.session_duration.set("25 min")
        self.session_duration.pack(side="right")
        
        # Flashcard timing
        row = self._create_setting_row(
            parent,
            "Flashcard Reveal Time",
            "Seconds before hint can be shown"
        )
        
        self.flashcard_time = ctk.CTkComboBox(
            row,
            values=["3 sec", "5 sec", "10 sec", "No limit"],
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
            fg_color=Colors.BG_TERTIARY,
            border_color=Colors.BORDER,
            button_color=Colors.ACCENT_PRIMARY,
            button_hover_color=Colors.ACCENT_HOVER,
            dropdown_fg_color=Colors.CARD,
            dropdown_hover_color=Colors.BG_TERTIARY,
            width=120,
            state="readonly"
        )
        self.flashcard_time.set("5 sec")
        self.flashcard_time.pack(side="right")
        
        # Spaced repetition
        row = self._create_setting_row(
            parent,
            "Spaced Repetition",
            "Smart scheduling for flashcard review"
        )
        
        self.spaced_rep = ctk.CTkSwitch(
            row,
            text="",
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
            fg_color=Colors.BG_TERTIARY,
            progress_color=Colors.ACCENT_PRIMARY,
            button_color=Colors.TEXT_PRIMARY,
            button_hover_color=Colors.TEXT_SECONDARY
        )
        self.spaced_rep.select()
        self.spaced_rep.pack(side="right")
    
    
    def _create_ai_section(self, parent):
        """Create AI features settings section"""
        self._create_section_header(parent, "AI Features")
        
        # Summary length
        row = self._create_setting_row(
            parent,
            "Summary Length",
            "Target length for generated summaries"
        )
        
        self.summary_length = ctk.CTkComboBox(
            row,
            values=["Brief", "Standard", "Detailed"],
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
            fg_color=Colors.BG_TERTIARY,
            border_color=Colors.BORDER,
            button_color=Colors.ACCENT_PRIMARY,
            button_hover_color=Colors.ACCENT_HOVER,
            dropdown_fg_color=Colors.CARD,
            dropdown_hover_color=Colors.BG_TERTIARY,
            width=120,
            state="readonly"
        )
        self.summary_length.set("Standard")
        self.summary_length.pack(side="right")
        
        # Quiz difficulty
        row = self._create_setting_row(
            parent,
            "Quiz Difficulty",
            "Default difficulty for generated quizzes"
        )
        
        self.quiz_difficulty = ctk.CTkComboBox(
            row,
            values=["Easy", "Medium", "Hard", "Mixed"],
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
            fg_color=Colors.BG_TERTIARY,
            border_color=Colors.BORDER,
            button_color=Colors.ACCENT_PRIMARY,
            button_hover_color=Colors.ACCENT_HOVER,
            dropdown_fg_color=Colors.CARD,
            dropdown_hover_color=Colors.BG_TERTIARY,
            width=120,
            state="readonly"
        )
        self.quiz_difficulty.set("Medium")
        self.quiz_difficulty.pack(side="right")
        
        # Question count
        row = self._create_setting_row(
            parent,
            "Default Question Count",
            "Number of questions per quiz"
        )
        
        self.question_count = ctk.CTkComboBox(
            row,
            values=["5", "10", "15", "20"],
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
            fg_color=Colors.BG_TERTIARY,
            border_color=Colors.BORDER,
            button_color=Colors.ACCENT_PRIMARY,
            button_hover_color=Colors.ACCENT_HOVER,
            dropdown_fg_color=Colors.CARD,
            dropdown_hover_color=Colors.BG_TERTIARY,
            width=120,
            state="readonly"
        )
        self.question_count.set("10")
        self.question_count.pack(side="right")
    
    def _create_storage_section(self, parent):
        """Create storage settings section"""
        self._create_section_header(parent, "Storage")
        
        # Storage info
        fm = FileManager()
        stats = fm.get_storage_stats()
        
        row = self._create_setting_row(
            parent,
            "Storage Usage",
            f"{stats['total_files']} files • {stats['total_size_mb']} MB"
        )
        
        ctk.CTkButton(
            row,
            text="Clear Cache",
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
            fg_color=Colors.BG_TERTIARY,
            hover_color=Colors.BORDER,
            text_color=Colors.TEXT_SECONDARY,
            command=self._on_clear_cache
        ).pack(side="right")
        
        # Export data
        row = self._create_setting_row(
            parent,
            "Export Data",
            "Export all application data as a backup .zip file"
        )
        
        ctk.CTkButton(
            row,
            text="Export",
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
            fg_color=Colors.ACCENT_PRIMARY,
            hover_color=Colors.ACCENT_HOVER,
            text_color="#FFFFFF",
            corner_radius=Dimens.RADIUS_BTN,
            height=Dimens.HEIGHT_BTN,
            width=100,
            command=self._on_export_data
        ).pack(side="right")
        
        # Import data
        row = self._create_setting_row(
            parent,
            "Import Data",
            "Restore from a previously exported backup file"
        )
        
        ctk.CTkButton(
            row,
            text="Import",
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
            fg_color=Colors.BG_TERTIARY,
            hover_color=Colors.BORDER,
            text_color=Colors.TEXT_SECONDARY,
            corner_radius=Dimens.RADIUS_BTN,
            height=Dimens.HEIGHT_BTN,
            width=100,
            command=self._on_import_data
        ).pack(side="right")
    
    def _create_ocr_section(self, parent):
        """Create OCR settings section"""
        self._create_section_header(parent, "OCR Settings")
        
        # Tesseract path
        row = self._create_setting_row(
            parent,
            "Tesseract Path",
            TESSERACT_PATH
        )
        
        # Check if Tesseract is installed
        tesseract_exists = Path(TESSERACT_PATH).exists()
        status_color = Colors.SUCCESS if tesseract_exists else Colors.ERROR
        status_text = "Installed" if tesseract_exists else "Not Found"
        
        ctk.CTkLabel(
            row,
            text=status_text,
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL, "bold"),
            text_color=status_color
        ).pack(side="right")
        
        # OCR Language
        row = self._create_setting_row(
            parent,
            "OCR Language",
            "Primary OCR language"
        )
        
        lang_dropdown = ctk.CTkComboBox(
            row,
            values=["English", "Spanish", "French", "German", "Chinese"],
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
            fg_color=Colors.BG_TERTIARY,
            border_color=Colors.BORDER,
            dropdown_fg_color=Colors.BG_SECONDARY,
            text_color=Colors.TEXT_PRIMARY,
            corner_radius=8,
            height=32,
            width=120
        )
        lang_dropdown.set("English")
        lang_dropdown.pack(side="right")
    
    def _create_about_section(self, parent):
        """Create about section"""
        from PIL import Image
        
        self._create_section_header(parent, "About")
        
        about_card = ctk.CTkFrame(
            parent,
            fg_color=Colors.CARD,
            corner_radius=16,
            border_width=1,
            border_color=Colors.BORDER
        )
        about_card.pack(fill="x", pady=10)
        
        content = ctk.CTkFrame(about_card, fg_color="transparent")
        content.pack(fill="x", padx=20, pady=20)
        
        # App logo and name
        header = ctk.CTkFrame(content, fg_color="transparent")
        header.pack(fill="x")
        
        center_frame = ctk.CTkFrame(header, fg_color="transparent")
        center_frame.pack(anchor="center")
        
        # Load logo images - USE LIGHT LOGO FOR BOTH MODES per user request
        media_path = Path(__file__).parent.parent.parent / "media"
        # dark_logo_path = media_path / "StudyScan_Logo.png" 
        light_logo_path = media_path / "StudyScan_Logo_light.png"
        
        if light_logo_path.exists():
            try:
                logo_img = Image.open(light_logo_path)
                
                aspect = logo_img.width / logo_img.height
                new_height = 60
                new_width = int(new_height * aspect)
                
                # Resize logo
                logo_resized = logo_img.resize((new_width, new_height), Image.Resampling.LANCZOS)
                
                self.about_logo = ctk.CTkImage(
                    light_image=logo_resized,
                    dark_image=logo_resized, # Use same light logo for dark mode
                    size=(new_width, new_height)
                )
                
                ctk.CTkLabel(
                    center_frame,
                    image=self.about_logo,
                    text=""
                ).pack(pady=(0, 10))
            except:
                ctk.CTkLabel(
                    center_frame,
                    text="📖",
                    font=(Fonts.FAMILY, 50)
                ).pack(pady=(0, 10))
        else:
            ctk.CTkLabel(
                center_frame,
                text="📖",
                font=(Fonts.FAMILY, 50)
            ).pack(pady=(0, 10))
        
        ctk.CTkLabel(
            center_frame,
            text=APP_NAME,
            font=(Fonts.FAMILY, Fonts.SIZE_HEADER_2, "bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack()
        
        ctk.CTkLabel(
            center_frame,
            text=f"Version {APP_VERSION}",
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
            text_color=Colors.TEXT_SECONDARY
        ).pack(pady=(2, 0))
        
        # Description
        ctk.CTkLabel(
            content,
            text="StudyScan is your intelligent study companion. Scan documents, create notes, and use AI to generate summaries, Q&A, and quizzes.",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY),
            text_color=Colors.TEXT_SECONDARY,
            wraplength=500,
            justify="center"
        ).pack(fill="x", pady=(Dimens.PAD_LG, 0))
        
        # Tech stack
        tech_frame = ctk.CTkFrame(content, fg_color="transparent")
        tech_frame.pack(pady=(20, 0))
        
        techs = ["Python", "CustomTkinter", "SQLite", "Tesseract OCR"]
        for tech in techs:
            ctk.CTkLabel(
                tech_frame,
                text=tech,
                font=(Fonts.FAMILY, Fonts.SIZE_CAPTION),
                text_color=Colors.ACCENT_SECONDARY,
                fg_color=Colors.BG_TERTIARY,
                corner_radius=6,
                padx=10,
                pady=4
            ).pack(side="left", padx=4)
        
        # Copyright
        ctk.CTkLabel(
            content,
            text="© 2026 Vihanga Wimalaweera. All rights reserved.",
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
            text_color=Colors.TEXT_MUTED
        ).pack(fill="x", pady=(25, 0))
    
    def _on_theme_change(self, value):
        """Handle theme change"""
        from config import set_theme, DATA_DIR
        import customtkinter as ctk
        
        mode = value.lower()
        
        # Set customtkinter appearance - happens instantly due to tuple colors
        ctk.set_appearance_mode(mode)
        
        # Update current theme variable
        set_theme(mode)
        
        # Save theme preference
        try:
            theme_file = DATA_DIR / "theme.txt"
            theme_file.write_text(mode)
        except:
            pass
            
        # Re-apply app icon as it might reset on theme change
        try:
            icon_path = Path(__file__).parent.parent.parent / "media" / "StudyScan_Logo.ico"
            if icon_path.exists():
                self.winfo_toplevel().iconbitmap(str(icon_path))
        except:
            pass
        
        # Force redraw of TopBar logo if possible
        try:
            top_bar = self.winfo_toplevel().nametowidget(".!topbar")
            if hasattr(top_bar, '_create_logo_section'):
                # This might be tricky to update instantly, but colors will update
                pass
        except:
            pass

    def _on_brand_change(self, value):
        """Handle theme brand change"""
        from config import set_theme, DATA_DIR
        
        brand = value.lower()
        set_theme(brand=brand)
        
        # Save brand preference
        try:
            brand_file = DATA_DIR / "brand.txt"
            brand_file.write_text(brand)
        except:
            pass
            
        # Trigger instant UI reload
        app = self.winfo_toplevel()
        if hasattr(app, 'reload_ui'):
            app.reload_ui()

    def _on_clear_cache(self):
        """Handle clear cache / reset data"""
        from tkinter import messagebox
        from src.database.db_manager import get_db
        import shutil
        import os
        
        # Confirm action
        if not messagebox.askyesno(
            "Reset Application Data", 
            "This will delete ALL your notes, subjects, flashcards, and study history.\n\n"
            "This action cannot be undone.\n"
            "Are you sure you want to completely reset the application?"
        ):
            return
            
        try:
            # 1. Close database connection
            db = get_db()
            db.close()
            
            # 2. Delete database file
            if DATABASE_PATH.exists():
                try:
                    os.remove(DATABASE_PATH)
                except Exception as e:
                    print(f"Error deleting DB: {e}")
            
            # 3. Clear data directory (retain settings)
            if DATA_DIR.exists():
                for item in DATA_DIR.iterdir():
                    # Skip settings files
                    if item.name in ['theme.txt', 'brand.txt']:
                        continue
                        
                    try:
                        if item.is_file():
                            item.unlink()
                        elif item.is_dir():
                            shutil.rmtree(item)
                    except Exception as e:
                        print(f"Error clearing {item}: {e}")
            
            # 4. Re-initialize database
            # Reset initialization flag to force re-creation of tables
            db._initialized = False
            # Re-run init to create tables and directories
            db.__init__()
            
            # 5. Reload UI
            app = self.winfo_toplevel()
            if hasattr(app, 'reload_ui'):
                app.reload_ui()
                
            messagebox.showinfo("Success", "Application data has been successfully reset.")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to reset data: {str(e)}")
    
    def _on_export_data(self):
        """Export all application data to a .zip file"""
        from tkinter import messagebox, filedialog
        from datetime import datetime
        import zipfile
        import os
        
        # Ask user where to save
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        default_name = f"StudyScan_Backup_{timestamp}.zip"
        
        save_path = filedialog.asksaveasfilename(
            title="Export StudyScan Data",
            defaultextension=".zip",
            filetypes=[("ZIP Archive", "*.zip")],
            initialfile=default_name
        )
        
        if not save_path:
            return  # User cancelled
        
        try:
            # Create progress indicator
            progress_win = ctk.CTkToplevel(self)
            progress_win.title("Exporting...")
            progress_win.geometry("350x120")
            progress_win.resizable(False, False)
            progress_win.transient(self.winfo_toplevel())
            progress_win.grab_set()
            
            # Center on parent
            progress_win.update_idletasks()
            x = self.winfo_toplevel().winfo_x() + (self.winfo_toplevel().winfo_width() // 2) - 175
            y = self.winfo_toplevel().winfo_y() + (self.winfo_toplevel().winfo_height() // 2) - 60
            progress_win.geometry(f"+{x}+{y}")
            
            ctk.CTkLabel(
                progress_win,
                text="📦 Exporting data...",
                font=(Fonts.FAMILY, Fonts.SIZE_BODY, "bold"),
                text_color=Colors.TEXT_PRIMARY
            ).pack(pady=(20, 5))
            
            status_label = ctk.CTkLabel(
                progress_win,
                text="Packaging files...",
                font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
                text_color=Colors.TEXT_SECONDARY
            )
            status_label.pack(pady=5)
            progress_win.update()
            
            # Create zip file
            data_path = Path(str(DATA_DIR))
            file_count = 0
            
            with zipfile.ZipFile(save_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                for root, dirs, files in os.walk(data_path):
                    for file in files:
                        file_path = Path(root) / file
                        arcname = file_path.relative_to(data_path)
                        zipf.write(file_path, arcname)
                        file_count += 1
                        status_label.configure(text=f"Packed {file_count} files...")
                        progress_win.update()
            
            progress_win.destroy()
            
            # Show success with file size
            zip_size = Path(save_path).stat().st_size
            if zip_size > 1024 * 1024:
                size_str = f"{zip_size / (1024 * 1024):.1f} MB"
            else:
                size_str = f"{zip_size / 1024:.0f} KB"
            
            messagebox.showinfo(
                "Export Successful",
                f"Data exported successfully!\n\n"
                f"📁 {file_count} files\n"
                f"💾 {size_str}\n"
                f"📍 {save_path}"
            )
            
        except Exception as e:
            try:
                progress_win.destroy()
            except:
                pass
            messagebox.showerror("Export Failed", f"Failed to export data:\n{str(e)}")
    
    def _on_import_data(self):
        """Import application data from a .zip backup"""
        from tkinter import messagebox, filedialog
        from src.database.db_manager import get_db
        import zipfile
        import shutil
        import os
        
        # Ask user for backup file
        file_path = filedialog.askopenfilename(
            title="Import StudyScan Backup",
            filetypes=[("ZIP Archive", "*.zip"), ("All files", "*.*")]
        )
        
        if not file_path:
            return  # User cancelled
        
        # Validate zip file
        if not zipfile.is_zipfile(file_path):
            messagebox.showerror("Invalid File", "The selected file is not a valid ZIP archive.")
            return
        
        # Check zip contains expected data
        with zipfile.ZipFile(file_path, 'r') as zipf:
            names = zipf.namelist()
            has_db = any("studyscan.db" in n for n in names)
        
        if not has_db:
            messagebox.showwarning(
                "Invalid Backup",
                "This ZIP file does not appear to be a valid StudyScan backup.\n"
                "(No database file found)"
            )
            return
        
        # Confirm with user
        if not messagebox.askyesno(
            "Import Data",
            "⚠️ Importing will REPLACE all current data with the backup.\n\n"
            "This includes:\n"
            "• All notes and subjects\n"
            "• Flashcards and quiz history\n"
            "• Study progress and attachments\n"
            "• Settings and preferences\n\n"
            "This action cannot be undone.\n"
            "Do you want to continue?"
        ):
            return
        
        try:
            # Create progress indicator
            progress_win = ctk.CTkToplevel(self)
            progress_win.title("Importing...")
            progress_win.geometry("350x120")
            progress_win.resizable(False, False)
            progress_win.transient(self.winfo_toplevel())
            progress_win.grab_set()
            
            progress_win.update_idletasks()
            x = self.winfo_toplevel().winfo_x() + (self.winfo_toplevel().winfo_width() // 2) - 175
            y = self.winfo_toplevel().winfo_y() + (self.winfo_toplevel().winfo_height() // 2) - 60
            progress_win.geometry(f"+{x}+{y}")
            
            ctk.CTkLabel(
                progress_win,
                text="📥 Importing data...",
                font=(Fonts.FAMILY, Fonts.SIZE_BODY, "bold"),
                text_color=Colors.TEXT_PRIMARY
            ).pack(pady=(20, 5))
            
            status_label = ctk.CTkLabel(
                progress_win,
                text="Preparing...",
                font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
                text_color=Colors.TEXT_SECONDARY
            )
            status_label.pack(pady=5)
            progress_win.update()
            
            # 1. Close database connection
            status_label.configure(text="Closing database...")
            progress_win.update()
            try:
                db = get_db()
                db.close()
            except:
                pass
            
            # 2. Clear existing data directory (keep the directory itself)
            status_label.configure(text="Clearing existing data...")
            progress_win.update()
            data_path = Path(str(DATA_DIR))
            if data_path.exists():
                for item in data_path.iterdir():
                    try:
                        if item.is_file():
                            item.unlink()
                        elif item.is_dir():
                            shutil.rmtree(item)
                    except Exception as e:
                        print(f"Error clearing {item}: {e}")
            
            # 3. Extract backup
            status_label.configure(text="Extracting backup...")
            progress_win.update()
            
            with zipfile.ZipFile(file_path, 'r') as zipf:
                zipf.extractall(data_path)
            
            # 4. Re-initialize database
            status_label.configure(text="Re-initializing database...")
            progress_win.update()
            try:
                db = get_db()
                db._initialized = False
                db.__init__()
            except:
                pass
            
            # 5. Reload UI
            status_label.configure(text="Reloading application...")
            progress_win.update()
            
            progress_win.destroy()
            
            app = self.winfo_toplevel()
            if hasattr(app, 'reload_ui'):
                app.reload_ui()
            
            messagebox.showinfo(
                "Import Successful",
                "Data imported successfully!\n\n"
                "All your notes, subjects, flashcards, and study\n"
                "history have been restored from the backup."
            )
            
        except Exception as e:
            try:
                progress_win.destroy()
            except:
                pass
            messagebox.showerror("Import Failed", f"Failed to import data:\n{str(e)}")


