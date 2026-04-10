"""
Help & Support Screen
Comprehensive guide, documentation, and study mentor
"""

import customtkinter as ctk
import webbrowser
from typing import Optional

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))
from config import Colors, Fonts

class CollapsibleSection(ctk.CTkFrame):
    """A collapsible section with title and content"""
    
    def __init__(self, parent, title: str, icon: str = "", content_func=None):
        super().__init__(parent, fg_color=Colors.CARD, corner_radius=10)
        
        self.content_func = content_func
        self.is_expanded = False
        
        # Header (Clickable)
        display_text = f"  {icon}   {title}" if icon else f"  {title}"
        self.header = ctk.CTkButton(
            self,
            text=display_text,
            font=(Fonts.FAMILY, Fonts.SIZE_BODY, "bold"),
            fg_color="transparent",
            text_color=Colors.TEXT_PRIMARY,
            hover_color=Colors.BG_TERTIARY,
            anchor="w",
            height=40,
            command=self.toggle
        )
        self.header.pack(fill="x")
        
        # Content frame (Hidden by default)
        self.content_frame = ctk.CTkFrame(self, fg_color="transparent")
        
        # Expand indicator (Chevron)
        self.chevron = ctk.CTkLabel(
            self.header,
            text="▼", # Start pointing down as if it can be opened? Or side? Standard is side > then down v
            font=(Fonts.FAMILY, 12),
            text_color=Colors.TEXT_MUTED
        )
        self.chevron.place(relx=0.95, rely=0.5, anchor="center")
        self.chevron.configure(text="▶") # Start collapsed
        
    def toggle(self):
        """Toggle expansion state"""
        self.is_expanded = not self.is_expanded
        
        if self.is_expanded:
            self.chevron.configure(text="▼")
            self.content_frame.pack(fill="x", padx=20, pady=(0, 15))
            if self.content_func and not self.content_frame.winfo_children():
                self.content_func(self.content_frame)
        else:
            self.chevron.configure(text="▶")
            self.content_frame.pack_forget()


class HelpScreen(ctk.CTkFrame):
    """Help and Support Screen"""
    
    def __init__(self, parent, **kwargs):
        super().__init__(parent, fg_color=Colors.BG_PRIMARY, **kwargs)
        
        self._create_widgets()
        
    def _create_widgets(self):
        """Create screen widgets"""
        
        # Header
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=30, pady=20)
        
        ctk.CTkLabel(
            header,
            text="Help & Support",
            font=(Fonts.FAMILY, Fonts.SIZE_HEADER_1, "bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack(side="left")
        
        # Search bar
        self.search_entry = ctk.CTkEntry(
            header,
            placeholder_text="Search help topics...",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY),
            width=300
        )
        self.search_entry.pack(side="right")
        # Note: Implementing real filtered search with collapsible sections is complex (need to expand all matching). 
        # For now, this is visual/placeholder or simple filter if needed.
        
        # Introduction
        intro_frame = ctk.CTkFrame(self, fg_color="transparent")
        intro_frame.pack(fill="x", padx=30, pady=(0, 20))
        
        ctk.CTkLabel(
            intro_frame,
            text="Welcome to your study partner. Learn how to use StudyScan and master your learning.",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY),
            text_color=Colors.TEXT_SECONDARY
        ).pack(anchor="w")
        
        # Content Scroll
        self.scroll = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            scrollbar_button_color=Colors.BORDER,
            scrollbar_button_hover_color=Colors.ACCENT_PRIMARY
        )
        self.scroll.pack(fill="both", expand=True, padx=30, pady=(0, 20))
        
        # --- SECTIONS ---
        
        # 1. Getting Started
        self._add_section("Getting Started", "", self._content_getting_started)
        
        # 2. Core Features
        self._add_section("Core Features Guide", "", self._content_core_features)
        
        # 3. Study Techniques (GOLD)
        self._add_section("Study Techniques", "", self._content_study_techniques)
        
        # 4. OCR & Scanning
        self._add_section("OCR & Scanning Help", "", self._content_ocr)
        
        # 5. Troubleshooting
        self._add_section("Troubleshooting & FAQs", "", self._content_troubleshooting)
        
        # 6. Privacy
        self._add_section("Privacy & Data Safety", "", self._content_privacy)
        
        # 7. Shortcuts
        self._add_section("Keyboard Shortcuts", "", self._content_shortcuts)
        
        # 8. About
        self._add_section("About StudyScan", "", self._content_about)
        
    def _add_section(self, title, icon, content_func):
        """Add a collapsible section"""
        section = CollapsibleSection(self.scroll, title, icon, content_func)
        section.pack(fill="x", pady=5)
    
    # --- Content Generators ---
    
    def _add_text(self, parent, text, is_header=False):
        """Helper to add text with proper styling"""
        font_size = Fonts.SIZE_HEADER_3 if is_header else Fonts.SIZE_BODY
        weight = "bold" if is_header else "normal"
        color = Colors.TEXT_PRIMARY if is_header else Colors.TEXT_SECONDARY
        pady = (15, 5) if is_header else (0, 5)
        
        label = ctk.CTkLabel(
            parent,
            text=text,
            font=(Fonts.FAMILY, font_size, weight),
            text_color=color,
            wraplength=700,
            justify="left",
            anchor="w"
        )
        label.pack(fill="x", pady=pady)
        
    def _add_bullet(self, parent, text):
        """Helper for bullet points"""
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.pack(fill="x", pady=2)
        
        ctk.CTkLabel(frame, text="•", font=(Fonts.FAMILY, 14), text_color=Colors.ACCENT_PRIMARY).pack(side="left", anchor="n")
        ctk.CTkLabel(
            frame, 
            text=text, 
            font=(Fonts.FAMILY, Fonts.SIZE_BODY), 
            text_color=Colors.TEXT_SECONDARY,
            wraplength=680,
            justify="left"
        ).pack(side="left", padx=5)

    def _content_getting_started(self, parent):
        self._add_text(parent, "What is StudyScan?", True)
        self._add_text(parent, "StudyScan is an intelligent study companion that transforms your notes/images into interactive learning materials using AI.")
        
        self._add_text(parent, "How it Works", True)
        self._add_bullet(parent, "Library: Import your PDFs, images, or notes.")
        self._add_bullet(parent, "Revision: The app converts content into quizzes and flashcards.")
        self._add_bullet(parent, "Analytics: Track your progress and mastery.")
        
        self._add_text(parent, "Recommended First Steps", True)
        self._add_bullet(parent, "1. Go to Library and click 'Import'.")
        self._add_bullet(parent, "2. Select a study material file.")
        self._add_bullet(parent, "3. Open the file to generate an AI summary.")
        self._add_bullet(parent, "4. Start a Revision Session from the sidebar.")

    def _content_core_features(self, parent):
        self._add_text(parent, "Library & Notes", True)
        self._add_bullet(parent, "Supports PDF, Images (PNG/JPG), and Text files.")
        self._add_bullet(parent, "Use Tags to organize notes by topic (e.g., #history, #exam1).")
        self._add_bullet(parent, "Right-click notes to Edit or Delete.")
        
        self._add_text(parent, "Note Viewer", True)
        self._add_bullet(parent, "Switch between 'Image View' (original) and 'Text View' (OCR).")
        self._add_bullet(parent, "Highlight important text to create annotations.")
        self._add_bullet(parent, "Use the Side Panel to see AI Summaries (Points, Lists, Paragraphs).")
        
        self._add_text(parent, "Revision Mode", True)
        self._add_bullet(parent, "Structured sessions: Review -> Summary -> Quiz -> Flashcards.")
        self._add_bullet(parent, "Sessions are timed to help you focus.")
        self._add_bullet(parent, "Results are saved to your History and Insights.")

    def _content_study_techniques(self, parent):
        self._add_text(parent, "Why StudyScan works differently", True)
        self._add_text(parent, "We don't just store notes. We help you learn them using proven cognitive science principles.")
        
        self._add_text(parent, "Active Recall", True)
        self._add_text(parent, "Instead of just reading, you force your brain to retrieve information. Quizzes and Flashcards are built for this. It significantly strengthens memory pathways.")
        
        self._add_text(parent, "Spaced Repetition", True)
        self._add_text(parent, "We track what you know and what you forget. The 'Weak Areas' section highlights topics you need to review again, preventing the 'Forgetting Curve'.")
        
        self._add_text(parent, "Common Mistakes to Avoid", True)
        self._add_bullet(parent, "Passive Reading: Just looking at notes feels like learning, but isn't.")
        self._add_bullet(parent, "Cramming: Short, frequent sessions (25 mins) are better than one long marathon.")

    def _content_ocr(self, parent):
        self._add_text(parent, "Scanning Tips", True)
        self._add_bullet(parent, "Ensure good lighting when taking photos of notes.")
        self._add_bullet(parent, "Keep the page flat and avoid shadows.")
        self._add_bullet(parent, "Handwritten notes are harder for AI. Review the OCR text and manually correct errors if needed.")
        
        self._add_text(parent, "Corrections", True)
        self._add_bullet(parent, "If OCR misses a word, switch to 'Text View' and click 'Edit' to fix it manually. This improves future quizzes.")

    def _content_troubleshooting(self, parent):
        self._add_text(parent, "Common Questions", True)
        self._add_bullet(parent, "Why is AI not working? -> Ensure you are connected to the internet. AI features require online access.")
        self._add_bullet(parent, "Quizzes are too easy? -> Try editing your notes to include more details, or use 'Paragraph' summary mode.")
        self._add_bullet(parent, "Where is my data? -> All notes and images are stored locally on your device for privacy.")

    def _content_privacy(self, parent):
        self._add_text(parent, "Your Data is Yours", True)
        self._add_bullet(parent, "We store all your notes, images, and user profile data locally on your machine.")
        self._add_bullet(parent, "No automatic cloud uploads happen without your permission.")
        self._add_bullet(parent, "AI processing sends only the necessary text snippet to the optional LLM provider, not your personal files.")

    def _content_shortcuts(self, parent):
        self._add_text(parent, "Navigation", True)
        self._add_bullet(parent, "Ctrl+1: Dashboard")
        self._add_bullet(parent, "Ctrl+2: Library")
        self._add_bullet(parent, "Ctrl+S: Save Note (in editor)")

    def _content_about(self, parent):
        self._add_text(parent, "StudyScan v1.0.0", True)
        self._add_text(parent, "Designed to help students learn smarter, not harder.")
        self._add_text(parent, "Status: Online (AI Active)" if True else "Status: Offline") # In real app check connectivity
        self._add_text(parent, "Credits: Built with Python, CustomTkinter, and Tesseract OCR.")
