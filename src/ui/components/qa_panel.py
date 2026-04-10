"""
Q&A Panel Component
Ask questions and get AI answers based on note content
"""

import customtkinter as ctk
import threading
from typing import Callable, Optional
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))
from config import Colors, Fonts


class QAPanel(ctk.CTkToplevel):
    """Q&A Panel for asking questions about note content"""
    
    def __init__(self, parent, note_id: int, note_content: str):
        super().__init__(parent)
        
        self.note_id = note_id
        self.note_content = note_content
        self.current_answer = None
        
        # Window setup
        self.title("❓ Ask Questions")
        self.geometry("550x700")
        self.configure(fg_color=Colors.BG_PRIMARY)
        
        # Center on screen
        self.update_idletasks()
        screen_w = self.winfo_screenwidth()
        screen_h = self.winfo_screenheight()
        x = (screen_w - 550) // 2
        y = (screen_h - 700) // 2
        self.geometry(f"+{x}+{y}")
        
        self.attributes("-topmost", True)
        
        self._create_widgets()
        self._load_history()
    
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
            text="❓ Ask Questions",
            font=(Fonts.FAMILY, Fonts.SIZE_HEADER_3, "bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack(side="left")
        
        # Close button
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
        
        # Question input section
        input_frame = ctk.CTkFrame(self, fg_color="transparent")
        input_frame.pack(fill="x", padx=15, pady=15)
        
        ctk.CTkLabel(
            input_frame,
            text="Ask about this note:",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY, "bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack(anchor="w", pady=(0, 8))
        
        self.question_entry = ctk.CTkEntry(
            input_frame,
            font=(Fonts.FAMILY, Fonts.SIZE_BODY),
            fg_color=Colors.BG_SECONDARY,
            border_color=Colors.BORDER,
            text_color=Colors.TEXT_PRIMARY,
            placeholder_text="Type your question here...",
            corner_radius=8,
            height=40
        )
        self.question_entry.pack(fill="x", pady=(0, 10))
        self.question_entry.bind("<Return>", lambda e: self._ask_question())
        
        self.ask_btn = ctk.CTkButton(
            input_frame,
            text="🔍 Ask",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY, "bold"),
            fg_color=Colors.ACCENT_PRIMARY,
            hover_color=Colors.ACCENT_HOVER,
            text_color=Colors.TEXT_PRIMARY,
            corner_radius=8,
            height=40,
            command=self._ask_question
        )
        self.ask_btn.pack(fill="x")
        
        # Answer section
        answer_frame = ctk.CTkFrame(self, fg_color="transparent")
        answer_frame.pack(fill="both", expand=True, padx=15, pady=(0, 15))
        
        ctk.CTkLabel(
            answer_frame,
            text="Answer:",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY, "bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack(anchor="w", pady=(0, 8))
        
        # Loading indicator
        self.loading_frame = ctk.CTkFrame(answer_frame, fg_color="transparent")
        
        self.loading_label = ctk.CTkLabel(
            self.loading_frame,
            text="🤔 Thinking...",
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
        
        # Answer display
        self.answer_display = ctk.CTkTextbox(
            answer_frame,
            font=(Fonts.FAMILY, Fonts.SIZE_BODY),
            fg_color=Colors.BG_SECONDARY,
            text_color=Colors.TEXT_PRIMARY,
            corner_radius=12,
            wrap="word"
        )
        self.answer_display.pack(fill="both", expand=True)
        self.answer_display.configure(state="disabled")
        
        # Action buttons
        action_frame = ctk.CTkFrame(answer_frame, fg_color="transparent")
        action_frame.pack(fill="x", pady=(10, 0))
        
        self.save_btn = ctk.CTkButton(
            action_frame,
            text="💾 Save Q&A",
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
            fg_color=Colors.BG_TERTIARY,
            hover_color=Colors.BORDER,
            text_color=Colors.TEXT_SECONDARY,
            corner_radius=8,
            height=32,
            width=100,
            command=self._save_qa,
            state="disabled"
        )
        self.save_btn.pack(side="left")
        
        self.copy_btn = ctk.CTkButton(
            action_frame,
            text="📋 Copy",
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
            fg_color=Colors.BG_TERTIARY,
            hover_color=Colors.BORDER,
            text_color=Colors.TEXT_SECONDARY,
            corner_radius=8,
            height=32,
            width=80,
            command=self._copy_answer,
            state="disabled"
        )
        self.copy_btn.pack(side="left", padx=5)
        
        # History section
        history_frame = ctk.CTkFrame(self, fg_color="transparent")
        history_frame.pack(fill="x", padx=15, pady=(0, 15))
        
        ctk.CTkLabel(
            history_frame,
            text="📚 Previous Questions",
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL, "bold"),
            text_color=Colors.TEXT_SECONDARY
        ).pack(anchor="w", pady=(0, 5))
        
        self.history_container = ctk.CTkScrollableFrame(
            history_frame,
            fg_color=Colors.BG_SECONDARY,
            corner_radius=8,
            height=100
        )
        self.history_container.pack(fill="x")
    
    def _load_history(self):
        """Load Q&A history for this note"""
        from src.database.models import QAPairModel
        
        history = QAPairModel.get_by_note(self.note_id, limit=10)
        
        if not history:
            ctk.CTkLabel(
                self.history_container,
                text="No previous questions",
                font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
                text_color=Colors.TEXT_MUTED
            ).pack(pady=10)
        else:
            for qa in history:
                self._add_history_item(qa['question'], qa['answer'])
    
    def _add_history_item(self, question: str, answer: str):
        """Add an item to history"""
        item = ctk.CTkFrame(self.history_container, fg_color="transparent")
        item.pack(fill="x", pady=2)
        
        q_label = ctk.CTkLabel(
            item,
            text=f"Q: {question[:50]}{'...' if len(question) > 50 else ''}",
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
            text_color=Colors.TEXT_PRIMARY,
            anchor="w"
        )
        q_label.pack(fill="x")
        
        # Click to show full Q&A
        def show_qa(q=question, a=answer):
            self.question_entry.delete(0, "end")
            self.question_entry.insert(0, q)
            self._show_answer(a)
        
        q_label.bind("<Button-1>", lambda e: show_qa())
    
    def _show_loading(self):
        """Show loading state"""
        self.answer_display.pack_forget()
        self.loading_frame.pack(fill="both", expand=True)
        self.loading_spinner.start()
        self.ask_btn.configure(state="disabled", text="Thinking...")
        self.save_btn.configure(state="disabled")
        self.copy_btn.configure(state="disabled")
    
    def _show_answer(self, answer: str):
        """Display the answer"""
        self.loading_spinner.stop()
        self.loading_frame.pack_forget()
        
        self.answer_display.pack(fill="both", expand=True)
        self.answer_display.configure(state="normal")
        self.answer_display.delete("1.0", "end")
        self.answer_display.insert("1.0", answer)
        self.answer_display.configure(state="disabled")
        
        self.ask_btn.configure(state="normal", text="🔍 Ask")
        self.save_btn.configure(state="normal")
        self.copy_btn.configure(state="normal")
        
        self.current_answer = answer
    
    def _ask_question(self):
        """Ask the AI a question"""
        question = self.question_entry.get().strip()
        
        if not question:
            return
        
        self.current_question = question
        self._show_loading()
        
        def get_answer():
            try:
                from src.utils.ai_service import get_ai_service
                
                ai = get_ai_service()
                result = ai.answer_question(self.note_content, question)
                
                if result:
                    self.after(0, lambda: self._show_answer(result))
                else:
                    self.after(0, lambda: self._show_answer("Sorry, I couldn't find an answer. Please try rephrasing."))
                    
            except Exception as e:
                self.after(0, lambda: self._show_answer(f"Error: {str(e)}"))
        
        thread = threading.Thread(target=get_answer, daemon=True)
        thread.start()
    
    def _save_qa(self):
        """Save Q&A pair to database"""
        if hasattr(self, 'current_question') and self.current_answer:
            from src.database.models import QAPairModel
            
            QAPairModel.create(
                note_id=self.note_id,
                question=self.current_question,
                answer=self.current_answer
            )
            
            # Inline feedback
            self.save_btn.configure(text="✓ Saved!", fg_color=Colors.SUCCESS)
            self.after(1500, lambda: self.save_btn.configure(
                text="💾 Save Q&A", 
                fg_color=Colors.BG_TERTIARY
            ))
            
            # Add to history
            self._add_history_item(self.current_question, self.current_answer)
    
    def _copy_answer(self):
        """Copy answer to clipboard"""
        if self.current_answer:
            self.clipboard_clear()
            self.clipboard_append(self.current_answer)
            
            # Inline feedback
            self.copy_btn.configure(text="✓ Copied!")
            self.after(1500, lambda: self.copy_btn.configure(text="📋 Copy"))
