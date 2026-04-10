"""
Quiz Panel Component
Generate and take quizzes from note content
"""

import customtkinter as ctk
import threading
import json
import time
from typing import Callable, Optional, List, Dict
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))
from config import Colors, Fonts


class QuizPanel(ctk.CTkToplevel):
    """Quiz Panel for generating and taking quizzes"""
    
    def __init__(self, parent, note_id: int, note_content: str, questions: List[Dict] = None, quiz_type: str = "mcq", quiz_id: int = None):
        super().__init__(parent)
        
        self.note_id = note_id
        self.note_content = note_content
        self.questions = questions or []
        self.quiz_type = ctk.StringVar(value=quiz_type)
        self.current_question = 0
        self.user_answers = []
        self.start_time = None
        self.quiz_id = quiz_id
        
        # Window setup
        title_text = "📝 Retake Quiz" if self.questions else "📝 Quiz Generator"
        self.title(title_text)
        self.geometry("600x750")
        self.configure(fg_color=Colors.BG_PRIMARY)
        
        # Center on screen
        self.update_idletasks()
        screen_w = self.winfo_screenwidth()
        screen_h = self.winfo_screenheight()
        x = (screen_w - 600) // 2
        y = (screen_h - 750) // 2
        self.geometry(f"+{x}+{y}")
        
        self.attributes("-topmost", True)
        
        self._create_widgets()
    
    def _create_widgets(self):
        """Create panel widgets"""
        
        # Header
        header = ctk.CTkFrame(self, fg_color=Colors.BG_SECONDARY, height=60)
        header.pack(fill="x")
        header.pack_propagate(False)
        
        header_content = ctk.CTkFrame(header, fg_color="transparent")
        header_content.pack(fill="both", expand=True, padx=15, pady=10)
        
        title_text = "📝 Retake Quiz" if self.questions else "📝 Quiz Generator"
        ctk.CTkLabel(
            header_content,
            text=title_text,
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
        
        # Main content frame
        self.content_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.content_frame.pack(fill="both", expand=True, padx=15, pady=15)
        
        # Show setup screen or start quiz if questions provided
        if self.questions:
            self._start_quiz()
        else:
            self._show_setup_screen()
    
    def _show_setup_screen(self):
        """Show quiz setup/configuration screen"""
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        
        # Quiz type selection
        ctk.CTkLabel(
            self.content_frame,
            text="Quiz Type:",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY, "bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack(anchor="w", pady=(0, 10))
        
        self.quiz_type = ctk.StringVar(value="mcq")
        
        type_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        type_frame.pack(fill="x", pady=(0, 20))
        
        ctk.CTkRadioButton(
            type_frame,
            text="Multiple Choice (MCQ)",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY),
            variable=self.quiz_type,
            value="mcq",
            fg_color=Colors.ACCENT_PRIMARY,
            text_color=Colors.TEXT_PRIMARY
        ).pack(side="left", padx=(0, 20))
        
        ctk.CTkRadioButton(
            type_frame,
            text="Short Answer",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY),
            variable=self.quiz_type,
            value="short",
            fg_color=Colors.ACCENT_PRIMARY,
            text_color=Colors.TEXT_PRIMARY
        ).pack(side="left")
        
        # Number of questions
        ctk.CTkLabel(
            self.content_frame,
            text="Number of Questions:",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY, "bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack(anchor="w", pady=(0, 10))
        
        self.num_questions = ctk.IntVar(value=5)
        
        slider_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        slider_frame.pack(fill="x", pady=(0, 20))
        
        self.num_label = ctk.CTkLabel(
            slider_frame,
            text="5",
            font=(Fonts.FAMILY, Fonts.SIZE_HEADER_2, "bold"),
            text_color=Colors.ACCENT_PRIMARY,
            width=40
        )
        self.num_label.pack(side="left")
        
        slider = ctk.CTkSlider(
            slider_frame,
            from_=3,
            to=10,
            number_of_steps=7,
            variable=self.num_questions,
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
            text="🎯 Generate Quiz",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY, "bold"),
            fg_color=Colors.ACCENT_PRIMARY,
            hover_color=Colors.ACCENT_HOVER,
            text_color=Colors.TEXT_PRIMARY,
            corner_radius=10,
            height=50,
            command=self._generate_quiz
        )
        self.generate_btn.pack(fill="x", pady=20)
        
        # Loading indicator
        self.loading_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        
        self.loading_label = ctk.CTkLabel(
            self.loading_frame,
            text="🧠 Generating questions...",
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
    
    def _generate_quiz(self):
        """Generate quiz questions"""
        self.generate_btn.pack_forget()
        self.loading_frame.pack(fill="x", pady=20)
        self.loading_spinner.start()
        
        quiz_type = self.quiz_type.get()
        num = self.num_questions.get()
        
        def generate():
            try:
                from src.utils.ai_service import get_ai_service
                
                ai = get_ai_service()
                
                if quiz_type == "mcq":
                    questions = ai.generate_quiz_mcq(self.note_content, num)
                else:
                    questions = ai.generate_quiz_short(self.note_content, num)
                
                if questions:
                    self.questions = questions
                    self.after(0, self._start_quiz)
                else:
                    self.after(0, lambda: self._show_error("Failed to generate quiz. Try again."))
                    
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
    
    def _start_quiz(self):
        """Start the quiz"""
        if hasattr(self, 'loading_spinner'):
            self.loading_spinner.stop()
            
        self.current_question = 0
        self.user_answers = []
        self.start_time = time.time()
        
        # Save quiz to database if new
        if not self.quiz_id:
            from src.database.models import QuizModel
            self.quiz_id = QuizModel.create(
                note_id=self.note_id,
                quiz_type=self.quiz_type.get(),
                questions_json=json.dumps(self.questions)
            )
        
        self._show_question()
    
    def _show_question(self):
        """Display current question"""
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        
        if self.current_question >= len(self.questions):
            self._show_results()
            return
        
        q = self.questions[self.current_question]
        
        # Progress indicator
        progress_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        progress_frame.pack(fill="x", pady=(0, 15))
        
        ctk.CTkLabel(
            progress_frame,
            text=f"Question {self.current_question + 1} of {len(self.questions)}",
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
        progress.set((self.current_question + 1) / len(self.questions))
        
        # Question text
        question_frame = ctk.CTkFrame(self.content_frame, fg_color=Colors.BG_SECONDARY, corner_radius=12)
        question_frame.pack(fill="x", pady=15)
        
        ctk.CTkLabel(
            question_frame,
            text=q['question'],
            font=(Fonts.FAMILY, Fonts.SIZE_BODY),
            text_color=Colors.TEXT_PRIMARY,
            wraplength=450,
            justify="left"
        ).pack(padx=20, pady=20)
        
        # Answer options
        if self.quiz_type.get() == "mcq":
            self._show_mcq_options(q)
        else:
            self._show_short_answer(q)
    
    def _show_mcq_options(self, question: Dict):
        """Show MCQ options"""
        self.selected_option = ctk.IntVar(value=-1)
        
        options_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        options_frame.pack(fill="x", pady=10)
        
        labels = ["A", "B", "C", "D"]
        for i, option in enumerate(question['options']):
            opt_frame = ctk.CTkFrame(options_frame, fg_color=Colors.BG_SECONDARY, corner_radius=8)
            opt_frame.pack(fill="x", pady=5)
            
            rb = ctk.CTkRadioButton(
                opt_frame,
                text=f"{labels[i]}. {option}",
                font=(Fonts.FAMILY, Fonts.SIZE_BODY),
                variable=self.selected_option,
                value=i,
                fg_color=Colors.ACCENT_PRIMARY,
                text_color=Colors.TEXT_PRIMARY
            )
            rb.pack(padx=15, pady=12, anchor="w")
        
        # Submit button
        ctk.CTkButton(
            self.content_frame,
            text="Next →",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY, "bold"),
            fg_color=Colors.ACCENT_PRIMARY,
            hover_color=Colors.ACCENT_HOVER,
            text_color=Colors.TEXT_PRIMARY,
            corner_radius=8,
            height=45,
            command=self._submit_mcq_answer
        ).pack(fill="x", pady=20)
    
    def _show_short_answer(self, question: Dict):
        """Show short answer input"""
        answer_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        answer_frame.pack(fill="both", expand=True, pady=10)
        
        self.answer_text = ctk.CTkTextbox(
            answer_frame,
            font=(Fonts.FAMILY, Fonts.SIZE_BODY),
            fg_color=Colors.BG_SECONDARY,
            text_color=Colors.TEXT_PRIMARY,
            corner_radius=10,
            height=100
        )
        self.answer_text.pack(fill="both", expand=True)
        
        ctk.CTkButton(
            self.content_frame,
            text="Next →",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY, "bold"),
            fg_color=Colors.ACCENT_PRIMARY,
            hover_color=Colors.ACCENT_HOVER,
            text_color=Colors.TEXT_PRIMARY,
            corner_radius=8,
            height=45,
            command=self._submit_short_answer
        ).pack(fill="x", pady=20)
    
    def _submit_mcq_answer(self):
        """Submit MCQ answer"""
        selected = self.selected_option.get()
        if selected == -1:
            return
        
        q = self.questions[self.current_question]
        is_correct = selected == q['correct']
        
        self.user_answers.append({
            "question": q['question'],
            "selected": selected,
            "correct": q['correct'],
            "is_correct": is_correct
        })
        
        self.current_question += 1
        self._show_question()
    
    def _submit_short_answer(self):
        """Submit short answer"""
        answer = self.answer_text.get("1.0", "end-1c").strip()
        if not answer:
            return
        
        q = self.questions[self.current_question]
        
        # Check if any keywords present
        keywords = q.get('keywords', [])
        matches = sum(1 for kw in keywords if kw.lower() in answer.lower())
        is_correct = matches >= len(keywords) / 2  # At least half keywords
        
        self.user_answers.append({
            "question": q['question'],
            "answer": answer,
            "correct_answer": q['answer'],
            "is_correct": is_correct
        })
        
        self.current_question += 1
        self._show_question()
    
    def _show_results(self):
        """Show quiz results"""
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        
        time_taken = int(time.time() - self.start_time)
        score = sum(1 for a in self.user_answers if a['is_correct'])
        total = len(self.questions)
        percentage = int((score / total) * 100)
        
        # Save results
        from src.database.models import QuizResultModel
        QuizResultModel.create(
            quiz_id=self.quiz_id,
            note_id=self.note_id,
            score=score,
            total_questions=total,
            time_taken=time_taken,
            answers_json=json.dumps(self.user_answers)
        )
        
        # Results header
        result_frame = ctk.CTkFrame(self.content_frame, fg_color=Colors.BG_SECONDARY, corner_radius=15)
        result_frame.pack(fill="x", pady=20)
        
        # Score circle
        score_color = Colors.SUCCESS if percentage >= 70 else (Colors.WARNING if percentage >= 50 else Colors.ERROR)
        
        ctk.CTkLabel(
            result_frame,
            text="🎉 Quiz Complete!",
            font=(Fonts.FAMILY, Fonts.SIZE_HEADER_2, "bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack(pady=(20, 10))
        
        ctk.CTkLabel(
            result_frame,
            text=f"{percentage}%",
            font=(Fonts.FAMILY, 48, "bold"),
            text_color=score_color
        ).pack()
        
        ctk.CTkLabel(
            result_frame,
            text=f"{score} out of {total} correct",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY),
            text_color=Colors.TEXT_SECONDARY
        ).pack(pady=(5, 5))
        
        ctk.CTkLabel(
            result_frame,
            text=f"⏱️ Time: {time_taken // 60}m {time_taken % 60}s",
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
            text_color=Colors.TEXT_MUTED
        ).pack(pady=(0, 20))
        
        # Review answers
        review_frame = ctk.CTkScrollableFrame(
            self.content_frame,
            fg_color="transparent",
            height=200
        )
        review_frame.pack(fill="both", expand=True, pady=10)
        
        for i, ans in enumerate(self.user_answers):
            item = ctk.CTkFrame(review_frame, fg_color=Colors.BG_SECONDARY, corner_radius=8)
            item.pack(fill="x", pady=3)
            
            icon = "✓" if ans['is_correct'] else "✗"
            color = Colors.SUCCESS if ans['is_correct'] else Colors.ERROR
            
            ctk.CTkLabel(
                item,
                text=f"{icon} Q{i+1}: {ans['question'][:50]}...",
                font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
                text_color=color,
                anchor="w"
            ).pack(padx=10, pady=8, fill="x")
        
        # Buttons
        btn_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        btn_frame.pack(fill="x", pady=15)
        
        ctk.CTkButton(
            btn_frame,
            text="🔄 Try Again",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY),
            fg_color=Colors.BG_TERTIARY,
            hover_color=Colors.BORDER,
            text_color=Colors.TEXT_SECONDARY,
            corner_radius=8,
            height=40,
            command=self._show_setup_screen
        ).pack(side="left", fill="x", expand=True, padx=(0, 5))
        
        ctk.CTkButton(
            btn_frame,
            text="✓ Done",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY),
            fg_color=Colors.SUCCESS,
            hover_color="#16a34a",
            text_color=Colors.TEXT_PRIMARY,
            corner_radius=8,
            height=40,
            command=self.destroy
        ).pack(side="right", fill="x", expand=True, padx=(5, 0))
