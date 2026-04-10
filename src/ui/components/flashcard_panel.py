"""
Flashcard Panel Component
Generate and review flashcards from note content
"""

import customtkinter as ctk
import threading
from typing import Callable, Optional, List, Dict
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))
from config import Colors, Fonts


class FlashcardPanel(ctk.CTkToplevel):
    """Panel for generating and reviewing flashcards"""
    
    def __init__(self, parent, note_id: int, note_content: str, mode: str = "generate", cards: List[dict] = None):
        super().__init__(parent)
        
        self.note_id = note_id
        self.note_content = note_content
        self.mode = mode  # "generate" or "review"
        self.cards = cards or []
        self.current_index = 0
        self.is_flipped = False
        
        # Window setup
        self.title("🃏 Flashcards")
        self.geometry("550x600")
        self.configure(fg_color=Colors.BG_PRIMARY)
        
        # Center on screen
        self.update_idletasks()
        screen_w = self.winfo_screenwidth()
        screen_h = self.winfo_screenheight()
        x = (screen_w - 550) // 2
        y = (screen_h - 600) // 2
        self.geometry(f"+{x}+{y}")
        
        self.attributes("-topmost", True)
        
        self._create_widgets()
        
        if mode == "generate":
            self._show_generate_screen()
        elif self.cards:
            self._start_review()
        else:
            self._load_cards_for_review()
    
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
            text="🃏 Flashcards",
            font=(Fonts.FAMILY, Fonts.SIZE_HEADER_3, "bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack(side="left")
        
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
        
        # Main content
        self.content_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.content_frame.pack(fill="both", expand=True, padx=15, pady=15)
    
    def _show_generate_screen(self):
        """Show flashcard generation options"""
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        
        ctk.CTkLabel(
            self.content_frame,
            text="Generate flashcards from this note",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY, "bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack(anchor="w", pady=(0, 15))
        
        # Number of cards
        ctk.CTkLabel(
            self.content_frame,
            text="Number of cards:",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY),
            text_color=Colors.TEXT_SECONDARY
        ).pack(anchor="w", pady=(0, 5))
        
        self.num_cards = ctk.IntVar(value=10)
        
        slider_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        slider_frame.pack(fill="x", pady=(0, 20))
        
        self.num_label = ctk.CTkLabel(
            slider_frame,
            text="10",
            font=(Fonts.FAMILY, Fonts.SIZE_HEADER_2, "bold"),
            text_color=Colors.ACCENT_PRIMARY,
            width=40
        )
        self.num_label.pack(side="left")
        
        slider = ctk.CTkSlider(
            slider_frame,
            from_=5,
            to=20,
            number_of_steps=15,
            variable=self.num_cards,
            fg_color=Colors.BG_TERTIARY,
            progress_color=Colors.ACCENT_PRIMARY,
            button_color=Colors.ACCENT_PRIMARY,
            button_hover_color=Colors.ACCENT_HOVER,
            command=lambda v: self.num_label.configure(text=str(int(v)))
        )
        slider.pack(side="left", fill="x", expand=True, padx=10)
        
        # Generate button
        self.generate_btn = ctk.CTkButton(
            self.content_frame,
            text="🎯 Generate Flashcards",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY, "bold"),
            fg_color=Colors.ACCENT_PRIMARY,
            hover_color=Colors.ACCENT_HOVER,
            text_color=Colors.TEXT_PRIMARY,
            corner_radius=10,
            height=50,
            command=self._generate_flashcards
        )
        self.generate_btn.pack(fill="x", pady=20)
        
        # Loading
        self.loading_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        
        self.loading_label = ctk.CTkLabel(
            self.loading_frame,
            text="🧠 Generating flashcards...",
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
    
    def _generate_flashcards(self):
        """Generate flashcards from note"""
        self.generate_btn.pack_forget()
        self.loading_frame.pack(fill="x", pady=20)
        self.loading_spinner.start()
        
        num = self.num_cards.get()
        
        def generate():
            try:
                from src.utils.ai_service import get_ai_service
                
                ai = get_ai_service()
                cards = ai.generate_flashcards(self.note_content, num)
                
                if cards:
                    # Save to database
                    from src.database.models import FlashcardModel
                    FlashcardModel.create_batch(self.note_id, cards)
                    
                    # Reload to get IDs
                    self.cards = FlashcardModel.get_by_note(self.note_id)
                    self.after(0, self._start_review)
                else:
                    self.after(0, lambda: self._show_error("Failed to generate flashcards"))
                    
            except Exception as e:
                self.after(0, lambda: self._show_error(str(e)))
        
        thread = threading.Thread(target=generate, daemon=True)
        thread.start()
    
    def _show_error(self, message: str):
        """Show error message"""
        self.loading_spinner.stop()
        self.loading_frame.pack_forget()
        self.generate_btn.pack(fill="x", pady=20)
        
        error_label = ctk.CTkLabel(
            self.content_frame,
            text=f"❌ {message}",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY),
            text_color=Colors.ERROR
        )
        error_label.pack(pady=10)
        self.after(3000, error_label.destroy)
    
    def _load_cards_for_review(self):
        """Load cards for review mode"""
        from src.database.models import FlashcardModel
        self.cards = FlashcardModel.get_by_note(self.note_id)
        
        if self.cards:
            self._start_review()
        else:
            self._show_generate_screen()
    
    def _start_review(self):
        """Start reviewing flashcards"""
        if hasattr(self, 'loading_spinner'):
            self.loading_spinner.stop()
        self.current_index = 0
        self.is_flipped = False
        self._show_card()
    
    def _show_card(self):
        """Display current flashcard"""
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        
        if self.current_index >= len(self.cards):
            self._show_complete()
            return
        
        card = self.cards[self.current_index]
        
        # Progress
        progress_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        progress_frame.pack(fill="x", pady=(0, 15))
        
        ctk.CTkLabel(
            progress_frame,
            text=f"Card {self.current_index + 1} of {len(self.cards)}",
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
            text_color=Colors.TEXT_MUTED
        ).pack(side="left")
        
        progress = ctk.CTkProgressBar(
            progress_frame,
            fg_color=Colors.BG_TERTIARY,
            progress_color=Colors.ACCENT_PRIMARY,
            height=8
        )
        progress.pack(side="right", fill="x", expand=True, padx=(15, 0))
        progress.set((self.current_index + 1) / len(self.cards))
        
        # Card container
        self.card_frame = ctk.CTkFrame(
            self.content_frame,
            fg_color=Colors.CARD,
            corner_radius=15,
            height=250
        )
        self.card_frame.pack(fill="both", expand=True, pady=10)
        self.card_frame.pack_propagate(False)
        
        # Card content (click to flip)
        self.card_frame.bind("<Button-1>", lambda e: self._flip_card())
        
        card_inner = ctk.CTkFrame(self.card_frame, fg_color="transparent")
        card_inner.pack(fill="both", expand=True, padx=20, pady=20)
        card_inner.bind("<Button-1>", lambda e: self._flip_card())
        
        # Show front or back
        if self.is_flipped:
            # Back (answer)
            ctk.CTkLabel(
                card_inner,
                text="Answer",
                font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
                text_color=Colors.SUCCESS
            ).pack(anchor="w")
            
            answer_label = ctk.CTkLabel(
                card_inner,
                text=card.get('back', ''),
                font=(Fonts.FAMILY, Fonts.SIZE_BODY),
                text_color=Colors.TEXT_PRIMARY,
                wraplength=400,
                justify="left"
            )
            answer_label.pack(fill="both", expand=True, pady=10)
            answer_label.bind("<Button-1>", lambda e: self._flip_card())
        else:
            # Front (question)
            ctk.CTkLabel(
                card_inner,
                text="Question",
                font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
                text_color=Colors.ACCENT_PRIMARY
            ).pack(anchor="w")
            
            question_label = ctk.CTkLabel(
                card_inner,
                text=card.get('front', ''),
                font=(Fonts.FAMILY, Fonts.SIZE_HEADER_3),
                text_color=Colors.TEXT_PRIMARY,
                wraplength=400,
                justify="left"
            )
            question_label.pack(fill="both", expand=True, pady=10)
            question_label.bind("<Button-1>", lambda e: self._flip_card())
            
            ctk.CTkLabel(
                card_inner,
                text="👆 Tap to reveal answer",
                font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
                text_color=Colors.TEXT_MUTED
            ).pack(side="bottom")
        
        # Difficulty buttons (only show when flipped)
        if self.is_flipped:
            btn_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
            btn_frame.pack(fill="x", pady=15)
            
            ctk.CTkLabel(
                btn_frame,
                text="How well did you know this?",
                font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
                text_color=Colors.TEXT_MUTED
            ).pack(pady=(0, 10))
            
            btns = ctk.CTkFrame(btn_frame, fg_color="transparent")
            btns.pack()
            
            # Hard button
            ctk.CTkButton(
                btns,
                text="😓 Hard",
                font=(Fonts.FAMILY, Fonts.SIZE_BODY),
                fg_color=Colors.ERROR,
                hover_color="#b91c1c",
                text_color=Colors.TEXT_PRIMARY,
                corner_radius=8,
                height=40,
                width=100,
                command=lambda: self._rate_card(3)
            ).pack(side="left", padx=5)
            
            # Medium button
            ctk.CTkButton(
                btns,
                text="🤔 Medium",
                font=(Fonts.FAMILY, Fonts.SIZE_BODY),
                fg_color=Colors.WARNING,
                hover_color="#d97706",
                text_color=Colors.BG_PRIMARY,
                corner_radius=8,
                height=40,
                width=100,
                command=lambda: self._rate_card(2)
            ).pack(side="left", padx=5)
            
            # Easy button
            ctk.CTkButton(
                btns,
                text="😊 Easy",
                font=(Fonts.FAMILY, Fonts.SIZE_BODY),
                fg_color=Colors.SUCCESS,
                hover_color="#16a34a",
                text_color=Colors.TEXT_PRIMARY,
                corner_radius=8,
                height=40,
                width=100,
                command=lambda: self._rate_card(1)
            ).pack(side="left", padx=5)
    
    def _flip_card(self):
        """Flip the current card"""
        self.is_flipped = not self.is_flipped
        self._show_card()
    
    def _rate_card(self, difficulty: int):
        """Rate card difficulty and move to next"""
        card = self.cards[self.current_index]
        
        # Update in database if it has an ID
        if 'id' in card:
            from src.database.models import FlashcardModel
            FlashcardModel.update_review(card['id'], difficulty)
        
        # Next card
        self.current_index += 1
        self.is_flipped = False
        self._show_card()
    
    def _show_complete(self):
        """Show completion screen"""
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        
        complete_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        complete_frame.pack(fill="both", expand=True)
        
        ctk.CTkLabel(
            complete_frame,
            text="🎉",
            font=(Fonts.FAMILY, 64),
            text_color=Colors.SUCCESS
        ).pack(pady=20)
        
        ctk.CTkLabel(
            complete_frame,
            text="Review Complete!",
            font=(Fonts.FAMILY, Fonts.SIZE_HEADER_2, "bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack()
        
        ctk.CTkLabel(
            complete_frame,
            text=f"You reviewed {len(self.cards)} cards",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY),
            text_color=Colors.TEXT_SECONDARY
        ).pack(pady=10)
        
        ctk.CTkButton(
            complete_frame,
            text="✓ Done",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY, "bold"),
            fg_color=Colors.SUCCESS,
            hover_color="#16a34a",
            text_color=Colors.TEXT_PRIMARY,
            corner_radius=10,
            height=45,
            width=120,
            command=self.destroy
        ).pack(pady=20)
