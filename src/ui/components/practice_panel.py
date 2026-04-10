"""
Practice Panel Component
Practice questions with timer and weak area detection
"""

import customtkinter as ctk
import threading
import time
import json
from typing import Callable, Optional, List, Dict
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))
from config import Colors, Fonts
from src.database.models import NoteModel, PracticeSessionModel, WeakTopicModel, ProgressModel
from src.utils.ai_service import AIService


class PracticePanel(ctk.CTkToplevel):
    """Panel for practice questions with timer and weak area detection"""
    
    def __init__(self, parent, note_id: int = None, note_content: str = ""):
        super().__init__(parent)
        
        self.note_id = note_id
        self.note_content = note_content
        self.session_id = None
        self.questions = []
        self.current_index = 0
        self.answers = []
        self.correct_count = 0
        self.timed_mode = False
        self.time_per_question = 60
        self.time_remaining = 60
        self.time_spent = 0
        self.is_running = False
        self.timer_thread = None
        
        # Window setup
        self.title("📝 Practice Questions")
        self.geometry("600x700")
        self.configure(fg_color=Colors.BG_PRIMARY)
        
        # Center window
        self.update_idletasks()
        x = (self.winfo_screenwidth() - 600) // 2
        y = (self.winfo_screenheight() - 700) // 2
        self.geometry(f"+{x}+{y}")
        
        self.attributes("-topmost", True)
        self.protocol("WM_DELETE_WINDOW", self._on_close)
        
        self._create_widgets()
        self._show_setup_screen()
    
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
            text="📝 Practice Questions",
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
            command=self._on_close
        ).pack(side="right")
        
        # Main content
        self.content_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.content_frame.pack(fill="both", expand=True, padx=20, pady=20)
    
    def _show_setup_screen(self):
        """Show setup screen"""
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        
        # Number of questions
        ctk.CTkLabel(
            self.content_frame,
            text="Number of Questions",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY, "bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack(anchor="w", pady=(0, 10))
        
        self.num_var = ctk.IntVar(value=5)
        num_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        num_frame.pack(fill="x", pady=(0, 20))
        
        self.num_label = ctk.CTkLabel(
            num_frame,
            text="5",
            font=(Fonts.FAMILY, Fonts.SIZE_HEADER_2, "bold"),
            text_color=Colors.ACCENT_PRIMARY,
            width=50
        )
        self.num_label.pack(side="left")
        
        ctk.CTkSlider(
            num_frame,
            from_=3,
            to=15,
            number_of_steps=12,
            variable=self.num_var,
            fg_color=Colors.BG_TERTIARY,
            progress_color=Colors.ACCENT_PRIMARY,
            button_color=Colors.ACCENT_PRIMARY,
            button_hover_color=Colors.ACCENT_HOVER,
            command=lambda v: self.num_label.configure(text=str(int(v)))
        ).pack(side="left", fill="x", expand=True, padx=10)
        
        # Timed mode toggle
        ctk.CTkLabel(
            self.content_frame,
            text="Timer Mode",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY, "bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack(anchor="w", pady=(10, 10))
        
        timer_frame = ctk.CTkFrame(self.content_frame, fg_color=Colors.CARD, corner_radius=10)
        timer_frame.pack(fill="x", pady=(0, 15))
        
        timer_inner = ctk.CTkFrame(timer_frame, fg_color="transparent")
        timer_inner.pack(fill="x", padx=15, pady=12)
        
        self.timed_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(
            timer_inner,
            text="Enable timer (60 sec per question)",
            variable=self.timed_var,
            font=(Fonts.FAMILY, Fonts.SIZE_BODY),
            text_color=Colors.TEXT_PRIMARY,
            fg_color=Colors.ACCENT_PRIMARY,
            hover_color=Colors.ACCENT_HOVER,
            border_color=Colors.BORDER,
            checkmark_color=Colors.TEXT_PRIMARY
        ).pack(side="left")
        
        # Start button
        ctk.CTkButton(
            self.content_frame,
            text="🚀 Start Practice",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY, "bold"),
            fg_color=Colors.SUCCESS,
            hover_color="#16a34a",
            text_color=Colors.TEXT_PRIMARY,
            corner_radius=10,
            height=50,
            command=self._generate_questions
        ).pack(fill="x", pady=20)
        
        # Info
        ctk.CTkLabel(
            self.content_frame,
            text="💡 Questions will be generated from your note content",
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
            text_color=Colors.TEXT_MUTED
        ).pack()
    
    def _generate_questions(self):
        """Generate practice questions"""
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        
        # Loading
        ctk.CTkLabel(
            self.content_frame,
            text="🔄 Generating questions...",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY),
            text_color=Colors.TEXT_SECONDARY
        ).pack(pady=50)
        
        self.timed_mode = self.timed_var.get()
        num_questions = self.num_var.get()
        
        def generate():
            try:
                questions = AIService.generate_practice_questions(
                    self.note_content,
                    num_questions
                )
                
                if not questions:
                    raise Exception("No questions generated. Try again.")
                    
                self.questions = questions
                
                # Create session
                self.session_id = PracticeSessionModel.create(
                    self.note_id,
                    questions,
                    self.timed_mode
                )
                
                self.after(0, self._show_question_screen)
            except Exception as e:
                self.after(0, lambda: self._show_error(str(e)))
        
        threading.Thread(target=generate, daemon=True).start()
    
    def _show_error(self, message: str):
        """Show error message"""
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        
        ctk.CTkLabel(
            self.content_frame,
            text="❌ Error",
            font=(Fonts.FAMILY, Fonts.SIZE_HEADER_2, "bold"),
            text_color=Colors.ERROR
        ).pack(pady=20)
        
        ctk.CTkLabel(
            self.content_frame,
            text=message,
            font=(Fonts.FAMILY, Fonts.SIZE_BODY),
            text_color=Colors.TEXT_SECONDARY,
            wraplength=450
        ).pack()
        
        ctk.CTkButton(
            self.content_frame,
            text="Close",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY),
            fg_color=Colors.BG_TERTIARY,
            hover_color=Colors.BORDER,
            text_color=Colors.TEXT_PRIMARY,
            corner_radius=8,
            height=40,
            command=self.destroy
        ).pack(pady=20)
    
    def _show_question_screen(self):
        """Show current question"""
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        
        if self.current_index >= len(self.questions):
            self._show_results()
            return
        
        question = self.questions[self.current_index]
        
        # Progress
        progress_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        progress_frame.pack(fill="x", pady=(0, 15))
        
        ctk.CTkLabel(
            progress_frame,
            text=f"Question {self.current_index + 1} of {len(self.questions)}",
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL, "bold"),
            text_color=Colors.ACCENT_PRIMARY
        ).pack(side="left")
        
        # Timer
        if self.timed_mode:
            self.time_remaining = self.time_per_question
            self.timer_label = ctk.CTkLabel(
                progress_frame,
                text=f"⏱️ {self.time_remaining}s",
                font=(Fonts.FAMILY, Fonts.SIZE_BODY, "bold"),
                text_color=Colors.WARNING
            )
            self.timer_label.pack(side="right")
            
            self.is_running = True
            self.timer_thread = threading.Thread(target=self._run_timer, daemon=True)
            self.timer_thread.start()
        
        # Progress bar
        progress_bar = ctk.CTkProgressBar(
            self.content_frame,
            fg_color=Colors.BG_TERTIARY,
            progress_color=Colors.ACCENT_PRIMARY,
            height=6
        )
        progress_bar.pack(fill="x", pady=(0, 20))
        progress_bar.set((self.current_index + 1) / len(self.questions))
        
        # Question
        ctk.CTkLabel(
            self.content_frame,
            text=question.get('question', ''),
            font=(Fonts.FAMILY, Fonts.SIZE_HEADER_3),
            text_color=Colors.TEXT_PRIMARY,
            wraplength=520,
            justify="left",
            anchor="w"
        ).pack(fill="x", pady=(0, 20))
        
        # Answer options
        q_type = question.get('type', 'mcq')
        self.selected_answer = ctk.StringVar()
        
        if q_type == 'mcq' and 'options' in question:
            for opt in question['options']:
                opt_btn = ctk.CTkButton(
                    self.content_frame,
                    text=opt,
                    font=(Fonts.FAMILY, Fonts.SIZE_BODY),
                    fg_color=Colors.CARD,
                    hover_color=Colors.ACCENT_PRIMARY,
                    text_color=Colors.TEXT_PRIMARY,
                    corner_radius=10,
                    height=45,
                    anchor="w",
                    command=lambda o=opt: self._select_option(o)
                )
                opt_btn.pack(fill="x", pady=4)
        else:
            # Short answer
            self.answer_entry = ctk.CTkTextbox(
                self.content_frame,
                height=100,
                fg_color=Colors.CARD,
                text_color=Colors.TEXT_PRIMARY,
                font=(Fonts.FAMILY, Fonts.SIZE_BODY),
                corner_radius=10
            )
            self.answer_entry.pack(fill="x", pady=10)
            
            ctk.CTkButton(
                self.content_frame,
                text="Submit Answer →",
                font=(Fonts.FAMILY, Fonts.SIZE_BODY, "bold"),
                fg_color=Colors.ACCENT_PRIMARY,
                hover_color=Colors.ACCENT_HOVER,
                text_color=Colors.TEXT_PRIMARY,
                corner_radius=10,
                height=45,
                command=self._submit_short_answer
            ).pack(fill="x", pady=10)
    
    def _select_option(self, option: str):
        """Handle option selection"""
        self.is_running = False
        self._check_answer(option)
    
    def _submit_short_answer(self):
        """Submit short answer"""
        self.is_running = False
        answer = self.answer_entry.get("1.0", "end").strip()
        self._check_answer(answer)
    
    def _check_answer(self, user_answer: str):
        """Check the answer and show feedback"""
        question = self.questions[self.current_index]
        correct_answer = question.get('answer', '')
        topic = question.get('topic', 'General')
        
        # Simple check (case insensitive for short answers)
        is_correct = user_answer.lower().strip() == correct_answer.lower().strip()
        
        if is_correct:
            self.correct_count += 1
        else:
            # Record weak topic
            if self.note_id:
                WeakTopicModel.record_incorrect(self.note_id, topic)
        
        self.answers.append({
            'question': question.get('question', ''),
            'user_answer': user_answer,
            'correct_answer': correct_answer,
            'is_correct': is_correct,
            'topic': topic
        })
        
        # Show feedback
        self._show_feedback(is_correct, correct_answer)
    
    def _show_feedback(self, is_correct: bool, correct_answer: str):
        """Show answer feedback"""
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        
        # Result icon
        if is_correct:
            ctk.CTkLabel(
                self.content_frame,
                text="✅",
                font=(Fonts.FAMILY, 64),
                text_color=Colors.SUCCESS
            ).pack(pady=20)
            
            ctk.CTkLabel(
                self.content_frame,
                text="Correct!",
                font=(Fonts.FAMILY, Fonts.SIZE_HEADER_2, "bold"),
                text_color=Colors.SUCCESS
            ).pack()
        else:
            ctk.CTkLabel(
                self.content_frame,
                text="❌",
                font=(Fonts.FAMILY, 64),
                text_color=Colors.ERROR
            ).pack(pady=20)
            
            ctk.CTkLabel(
                self.content_frame,
                text="Incorrect",
                font=(Fonts.FAMILY, Fonts.SIZE_HEADER_2, "bold"),
                text_color=Colors.ERROR
            ).pack()
            
            ctk.CTkLabel(
                self.content_frame,
                text=f"Correct answer: {correct_answer}",
                font=(Fonts.FAMILY, Fonts.SIZE_BODY),
                text_color=Colors.TEXT_SECONDARY,
                wraplength=450
            ).pack(pady=10)
        
        # Next button
        btn_text = "Next Question →" if self.current_index < len(self.questions) - 1 else "See Results"
        ctk.CTkButton(
            self.content_frame,
            text=btn_text,
            font=(Fonts.FAMILY, Fonts.SIZE_BODY, "bold"),
            fg_color=Colors.ACCENT_PRIMARY,
            hover_color=Colors.ACCENT_HOVER,
            text_color=Colors.TEXT_PRIMARY,
            corner_radius=10,
            height=50,
            command=self._next_question
        ).pack(fill="x", pady=30)
    
    def _next_question(self):
        """Go to next question"""
        self.current_index += 1
        self._show_question_screen()
    
    def _run_timer(self):
        """Run the question timer"""
        while self.is_running and self.time_remaining > 0:
            time.sleep(1)
            if self.is_running:
                self.time_remaining -= 1
                self.time_spent += 1
                self.after(0, lambda: self.timer_label.configure(
                    text=f"⏱️ {self.time_remaining}s",
                    text_color=Colors.ERROR if self.time_remaining <= 10 else Colors.WARNING
                ))
        
        # Time up
        if self.time_remaining <= 0 and self.is_running:
            self.is_running = False
            self.after(0, lambda: self._check_answer(""))
    
    def _show_results(self):
        """Show practice results"""
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        
        # Save session
        PracticeSessionModel.complete(
            self.session_id,
            self.correct_count,
            len(self.questions),
            self.time_spent,
            self.answers
        )
        
        total = len(self.questions)
        score = int((self.correct_count / total) * 100) if total > 0 else 0
        
        # Log quiz activity for recent activity tracking
        try:
            note = NoteModel.get_by_id(self.note_id) if self.note_id else None
            ProgressModel.create(
                activity_type='quiz',
                note_id=self.note_id,
                subject_id=note.get('subject_id') if note else None,
                duration_minutes=self.time_spent // 60,
                score=float(score),
                details=f"Practice: {self.correct_count}/{len(self.questions)} correct ({score}%)"
            )
        except Exception:
            pass  # Don't fail if progress logging fails
        
        # Results header
        ctk.CTkLabel(
            self.content_frame,
            text="🎉" if score >= 70 else "📊",
            font=(Fonts.FAMILY, 64)
        ).pack(pady=15)
        
        ctk.CTkLabel(
            self.content_frame,
            text="Practice Complete!",
            font=(Fonts.FAMILY, Fonts.SIZE_HEADER_2, "bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack()
        
        # Score
        score_color = Colors.SUCCESS if score >= 70 else (Colors.WARNING if score >= 50 else Colors.ERROR)
        ctk.CTkLabel(
            self.content_frame,
            text=f"{score}%",
            font=(Fonts.FAMILY, 48, "bold"),
            text_color=score_color
        ).pack(pady=10)
        
        ctk.CTkLabel(
            self.content_frame,
            text=f"{self.correct_count} of {len(self.questions)} correct",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY),
            text_color=Colors.TEXT_SECONDARY
        ).pack()
        
        # Weak topics
        weak_topics = WeakTopicModel.get_by_note(self.note_id) if self.note_id else []
        if weak_topics:
            ctk.CTkLabel(
                self.content_frame,
                text="⚠️ Weak Areas",
                font=(Fonts.FAMILY, Fonts.SIZE_BODY, "bold"),
                text_color=Colors.WARNING
            ).pack(pady=(20, 10))
            
            for topic in weak_topics[:5]:
                ctk.CTkLabel(
                    self.content_frame,
                    text=f"• {topic['topic']} ({topic['incorrect_count']} mistakes)",
                    font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
                    text_color=Colors.TEXT_MUTED
                ).pack(anchor="w", padx=20)
        
        # Recommendations
        if score < 70:
            ctk.CTkLabel(
                self.content_frame,
                text="💡 Recommendation: Review your flashcards and retry!",
                font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
                text_color=Colors.ACCENT_PRIMARY
            ).pack(pady=15)
        
        # Done button
        ctk.CTkButton(
            self.content_frame,
            text="✓ Done",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY, "bold"),
            fg_color=Colors.ACCENT_PRIMARY,
            hover_color=Colors.ACCENT_HOVER,
            text_color=Colors.TEXT_PRIMARY,
            corner_radius=10,
            height=50,
            command=self.destroy
        ).pack(fill="x", pady=20)
    
    def _on_close(self):
        """Handle window close"""
        self.is_running = False
        self.destroy()
