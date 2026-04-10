"""
Flashcards Screen
View and manage flashcard decks, review due cards
"""

import customtkinter as ctk
from typing import Callable, Optional
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))
from config import Colors, Fonts
from src.database.models import FlashcardModel, NoteModel


class FlashcardsScreen(ctk.CTkFrame):
    """Screen for viewing and managing flashcards"""
    
    def __init__(self, parent, on_navigate: Optional[Callable] = None, **kwargs):
        super().__init__(parent, fg_color=Colors.BG_PRIMARY, **kwargs)
        
        self.on_navigate = on_navigate
        self.current_filter = "all"  # all, due, reviewed
        self.current_sort = "newest"  # newest, oldest, note
        
        self._create_widgets()
        self.load_data()
    
    def _create_widgets(self):
        """Create screen widgets"""
        
        # Header
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=30, pady=(30, 20))
        
        ctk.CTkLabel(
            header,
            text="Flashcards",
            font=(Fonts.FAMILY, Fonts.SIZE_HEADER_1, "bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack(side="left")
        
        # Review due button
        self.review_btn = ctk.CTkButton(
            header,
            text="📖 Review Due Cards",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY),
            fg_color=Colors.SUCCESS,
            hover_color="#16a34a",
            text_color=Colors.TEXT_PRIMARY,
            corner_radius=8,
            height=40,
            command=self._review_due
        )
        self.review_btn.pack(side="right")
        
        # Stats summary
        self.stats_frame = ctk.CTkFrame(self, fg_color=Colors.BG_SECONDARY, corner_radius=12)
        self.stats_frame.pack(fill="x", padx=30, pady=(0, 15))
        
        stats_inner = ctk.CTkFrame(self.stats_frame, fg_color="transparent")
        stats_inner.pack(fill="x", padx=20, pady=15)
        
        self.total_label = ctk.CTkLabel(
            stats_inner,
            text="Total Cards: 0",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY, "bold"),
            text_color=Colors.TEXT_PRIMARY
        )
        self.total_label.pack(side="left")
        
        self.due_label = ctk.CTkLabel(
            stats_inner,
            text="Due: 0",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY),
            text_color=Colors.WARNING
        )
        self.due_label.pack(side="left", padx=30)
        
        self.reviewed_label = ctk.CTkLabel(
            stats_inner,
            text="Reviewed: 0",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY),
            text_color=Colors.SUCCESS
        )
        self.reviewed_label.pack(side="left")
        
        # Filter tabs
        filter_frame = ctk.CTkFrame(self, fg_color="transparent")
        filter_frame.pack(fill="x", padx=30, pady=(0, 10))
        
        self.filter_buttons = {}
        filters = [
            ("all", "📋 All Cards"),
            ("due", "⏰ Due Now"),
            ("reviewed", "✅ Reviewed")
        ]
        
        for filter_id, label in filters:
            btn = ctk.CTkButton(
                filter_frame,
                text=label,
                font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
                fg_color=Colors.ACCENT_PRIMARY if filter_id == "all" else Colors.BG_TERTIARY,
                hover_color=Colors.ACCENT_HOVER if filter_id == "all" else Colors.BORDER,
                text_color=Colors.TEXT_PRIMARY,
                corner_radius=8,
                height=32,
                command=lambda f=filter_id: self._set_filter(f)
            )
            btn.pack(side="left", padx=(0, 8))
            self.filter_buttons[filter_id] = btn
        
        # Sort dropdown
        sort_frame = ctk.CTkFrame(filter_frame, fg_color="transparent")
        sort_frame.pack(side="right")
        
        ctk.CTkLabel(
            sort_frame,
            text="Sort:",
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
            text_color=Colors.TEXT_MUTED
        ).pack(side="left", padx=(0, 5))
        
        self.sort_menu = ctk.CTkOptionMenu(
            sort_frame,
            values=["Newest", "Oldest", "By Note"],
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
            fg_color=Colors.BG_TERTIARY,
            button_color=Colors.BG_TERTIARY,
            button_hover_color=Colors.BORDER,
            dropdown_fg_color=Colors.BG_SECONDARY,
            dropdown_hover_color=Colors.BG_TERTIARY,
            text_color=Colors.TEXT_PRIMARY,
            width=100,
            command=self._set_sort
        )
        self.sort_menu.pack(side="left")
        
        # List header
        list_header = ctk.CTkFrame(self, fg_color="transparent")
        list_header.pack(fill="x", padx=30, pady=(5, 5))
        
        self.list_title = ctk.CTkLabel(
            list_header,
            text="All Flashcards",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY, "bold"),
            text_color=Colors.TEXT_PRIMARY
        )
        self.list_title.pack(side="left")
        
        self.list_frame = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            corner_radius=0
        )
        self.list_frame.pack(fill="both", expand=True, padx=30, pady=10)
    
    def _set_filter(self, filter_id: str):
        """Set current filter"""
        self.current_filter = filter_id
        
        # Update button styles
        for fid, btn in self.filter_buttons.items():
            if fid == filter_id:
                btn.configure(fg_color=Colors.ACCENT_PRIMARY, hover_color=Colors.ACCENT_HOVER)
            else:
                btn.configure(fg_color=Colors.BG_TERTIARY, hover_color=Colors.BORDER)
        
        # Update title
        titles = {"all": "All Flashcards", "due": "Due for Review", "reviewed": "Reviewed Cards"}
        self.list_title.configure(text=titles.get(filter_id, "Flashcards"))
        
        self._load_cards()
    
    def _set_sort(self, value: str):
        """Set current sort"""
        sort_map = {"Newest": "newest", "Oldest": "oldest", "By Note": "note"}
        self.current_sort = sort_map.get(value, "newest")
        self._load_cards()
    
    def load_data(self):
        """Load flashcard data"""
        # Get stats
        stats = FlashcardModel.get_stats()
        self.total_label.configure(text=f"Total Cards: {stats['total']}")
        self.due_label.configure(text=f"Due: {stats['due']}")
        self.reviewed_label.configure(text=f"Reviewed: {stats['reviewed']}")
        
        # Update review button
        if stats['due'] > 0:
            self.review_btn.configure(text=f"📖 Review {stats['due']} Due")
        else:
            self.review_btn.configure(text="📖 No Cards Due")
        
        self._load_cards()
    
    def _load_cards(self):
        """Load cards based on current filter and sort"""
        # Clear existing
        for widget in self.list_frame.winfo_children():
            widget.destroy()
        
        # Get cards from database
        from src.database.models import get_db
        db = get_db()
        
        # Base query
        if self.current_filter == "due":
            query = """
                SELECT f.*, n.title as note_title
                FROM flashcards f
                JOIN notes n ON f.note_id = n.id
                WHERE f.next_review <= datetime('now')
            """
        elif self.current_filter == "reviewed":
            query = """
                SELECT f.*, n.title as note_title
                FROM flashcards f
                JOIN notes n ON f.note_id = n.id
                WHERE f.review_count > 0
            """
        else:
            query = """
                SELECT f.*, n.title as note_title
                FROM flashcards f
                JOIN notes n ON f.note_id = n.id
            """
        
        # Add sorting
        if self.current_sort == "oldest":
            query += " ORDER BY f.created_at ASC"
        elif self.current_sort == "note":
            query += " ORDER BY n.title ASC, f.created_at DESC"
        else:
            query += " ORDER BY f.created_at DESC"
        
        query += " LIMIT 100"
        
        cursor = db.execute(query)
        cards = [dict(row) for row in cursor.fetchall()]
        
        if not cards:
            self._show_empty_state()
            return
        
        # Display cards
        for card in cards:
            self._create_card_item(card)
    
    def _show_empty_state(self):
        """Show empty state"""
        empty_frame = ctk.CTkFrame(self.list_frame, fg_color="transparent")
        empty_frame.pack(fill="both", expand=True, pady=50)
        
        ctk.CTkLabel(
            empty_frame,
            text="🃏",
            font=(Fonts.FAMILY, 48),
            text_color=Colors.TEXT_MUTED
        ).pack()
        
        messages = {
            "all": "No flashcards yet!",
            "due": "No cards due for review!",
            "reviewed": "No reviewed cards yet!"
        }
        
        ctk.CTkLabel(
            empty_frame,
            text=messages.get(self.current_filter, "No flashcards!"),
            font=(Fonts.FAMILY, Fonts.SIZE_BODY),
            text_color=Colors.TEXT_MUTED
        ).pack(pady=10)
        
        ctk.CTkLabel(
            empty_frame,
            text="Open a note and click Flashcards to create some.",
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
            text_color=Colors.TEXT_MUTED
        ).pack()
    
    def _create_card_item(self, card: dict):
        """Create a flashcard item"""
        item = ctk.CTkFrame(
            self.list_frame,
            fg_color=Colors.CARD,
            corner_radius=10
        )
        item.pack(fill="x", pady=4)
        
        content = ctk.CTkFrame(item, fg_color="transparent")
        content.pack(fill="x", padx=12, pady=10)
        
        # Left: Card info
        left = ctk.CTkFrame(content, fg_color="transparent")
        left.pack(side="left", fill="x", expand=True)
        
        # Front (question)
        front_text = card.get('front', '')[:80]
        if len(card.get('front', '')) > 80:
            front_text += "..."
        
        ctk.CTkLabel(
            left,
            text=front_text,
            font=(Fonts.FAMILY, Fonts.SIZE_BODY),
            text_color=Colors.TEXT_PRIMARY,
            anchor="w"
        ).pack(fill="x")
        
        # Meta info
        note_title = card.get('note_title', 'Unknown')[:30]
        is_due = card.get('next_review', '') <= str(__import__('datetime').datetime.now())
        review_count = card.get('review_count', 0)
        
        status = "⏰ Due" if is_due else f"✅ Reviewed {review_count}x"
        status_color = Colors.WARNING if is_due else Colors.SUCCESS
        
        meta_frame = ctk.CTkFrame(left, fg_color="transparent")
        meta_frame.pack(fill="x")
        
        ctk.CTkLabel(
            meta_frame,
            text=f"📚 {note_title}",
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
            text_color=Colors.TEXT_MUTED
        ).pack(side="left")
        
        ctk.CTkLabel(
            meta_frame,
            text=f" • {status}",
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
            text_color=status_color
        ).pack(side="left")
        
        # Memory strength indicator
        difficulty = card.get('difficulty', 0)
        review_count = card.get('review_count', 0)
        
        # Calculate mastery: based on difficulty and reviews
        mastery = min(100, review_count * 20 + (3 - difficulty) * 10)
        
        # Color based on mastery
        if mastery >= 70:
            strength_color = Colors.SUCCESS
            strength_text = "Strong"
        elif mastery >= 40:
            strength_color = Colors.WARNING
            strength_text = "Medium"
        else:
            strength_color = Colors.ERROR
            strength_text = "Weak"
        
        strength_frame = ctk.CTkFrame(left, fg_color="transparent")
        strength_frame.pack(fill="x", pady=(3, 0))
        
        # Strength bar
        bar_bg = ctk.CTkFrame(strength_frame, fg_color=Colors.BG_TERTIARY, height=6, corner_radius=3)
        bar_bg.pack(side="left", fill="x", expand=True, padx=(0, 10))
        
        bar_fill = ctk.CTkFrame(bar_bg, fg_color=strength_color, height=6, corner_radius=3)
        bar_fill.place(relx=0, rely=0, relwidth=mastery/100, relheight=1)
        
        ctk.CTkLabel(
            strength_frame,
            text=f"{strength_text} {mastery}%",
            font=(Fonts.FAMILY, 10),
            text_color=strength_color,
            width=70
        ).pack(side="right")
        
        # Right: View button
        ctk.CTkButton(
            content,
            text="View",
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
            fg_color=Colors.BG_TERTIARY,
            hover_color=Colors.BORDER,
            text_color=Colors.TEXT_SECONDARY,
            corner_radius=6,
            height=28,
            width=60,
            command=lambda c=card: self._show_card_detail(c)
        ).pack(side="right")
        
        # Hover effect
        def on_enter(e):
            item.configure(fg_color=Colors.BG_TERTIARY)
        def on_leave(e):
            item.configure(fg_color=Colors.CARD)
        
        item.bind("<Enter>", on_enter)
        item.bind("<Leave>", on_leave)
    
    def _show_card_detail(self, card: dict):
        """Show card detail popup with flip-to-reveal"""
        popup = ctk.CTkToplevel(self)
        popup.title("Flashcard")
        popup.geometry("500x400")
        popup.configure(fg_color=Colors.BG_PRIMARY)
        popup.attributes("-topmost", True)
        
        # Track if answer was revealed
        self._answer_revealed = False
        
        # Header
        header = ctk.CTkFrame(popup, fg_color=Colors.BG_SECONDARY, height=50)
        header.pack(fill="x")
        header.pack_propagate(False)
        
        header_inner = ctk.CTkFrame(header, fg_color="transparent")
        header_inner.pack(fill="both", expand=True, padx=15, pady=10)
        
        ctk.CTkLabel(
            header_inner,
            text=f"📚 {card.get('note_title', '')}",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY, "bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack(side="left")
        
        def on_close():
            # Mark as reviewed if answer was revealed
            if self._answer_revealed and card.get('id'):
                FlashcardModel.update_review(card['id'], FlashcardModel.MEDIUM)
                self.load_data()  # Refresh the list
            popup.destroy()
        
        ctk.CTkButton(
            header_inner,
            text="✕",
            font=(Fonts.FAMILY, 12),
            fg_color="transparent",
            hover_color=Colors.ERROR,
            text_color=Colors.TEXT_MUTED,
            width=25,
            height=25,
            command=on_close
        ).pack(side="right")
        
        # Content container
        content = ctk.CTkFrame(popup, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Question section
        ctk.CTkLabel(
            content,
            text="Question:",
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL, "bold"),
            text_color=Colors.ACCENT_PRIMARY
        ).pack(anchor="w")
        
        ctk.CTkLabel(
            content,
            text=card.get('front', ''),
            font=(Fonts.FAMILY, Fonts.SIZE_HEADER_3),
            text_color=Colors.TEXT_PRIMARY,
            wraplength=420,
            justify="left",
            anchor="w"
        ).pack(fill="x", pady=(5, 20))
        
        # Answer container (initially hidden)
        answer_frame = ctk.CTkFrame(content, fg_color="transparent")
        
        ctk.CTkLabel(
            answer_frame,
            text="Answer:",
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL, "bold"),
            text_color=Colors.SUCCESS
        ).pack(anchor="w")
        
        ctk.CTkLabel(
            answer_frame,
            text=card.get('back', ''),
            font=(Fonts.FAMILY, Fonts.SIZE_BODY),
            text_color=Colors.TEXT_PRIMARY,
            wraplength=420,
            justify="left",
            anchor="w"
        ).pack(fill="x", pady=(5, 0))
        
        # Reveal button
        reveal_btn = ctk.CTkButton(
            content,
            text="👆 Click to Reveal Answer",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY, "bold"),
            fg_color=Colors.ACCENT_PRIMARY,
            hover_color=Colors.ACCENT_HOVER,
            text_color=Colors.TEXT_PRIMARY,
            corner_radius=10,
            height=50,
            command=lambda: self._reveal_answer(reveal_btn, answer_frame)
        )
        reveal_btn.pack(fill="x", pady=10)
        
        # Close with review button (hidden initially)
        self.done_btn = ctk.CTkButton(
            content,
            text="✓ Done - Mark as Reviewed",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY, "bold"),
            fg_color=Colors.SUCCESS,
            hover_color="#16a34a",
            text_color=Colors.TEXT_PRIMARY,
            corner_radius=10,
            height=45,
            command=on_close
        )
    
    def _reveal_answer(self, reveal_btn, answer_frame):
        """Reveal the answer"""
        self._answer_revealed = True
        reveal_btn.pack_forget()
        answer_frame.pack(fill="x")
        self.done_btn.pack(fill="x", pady=(15, 0))
    
    def _review_due(self):
        """Open review for all due cards"""
        from src.ui.components.flashcard_panel import FlashcardPanel
        
        due_cards = FlashcardModel.get_due(limit=50)
        if due_cards:
            panel = FlashcardPanel(self, 0, "", mode="review")
            panel.cards = due_cards
            panel._start_review()
    
    def refresh(self):
        """Refresh the screen"""
        self.load_data()
