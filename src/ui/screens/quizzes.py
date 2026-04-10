"""
Quizzes Screen
View saved quizzes and results
"""

import customtkinter as ctk
import json
from typing import Callable, Optional
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))
from config import Colors, Fonts
from src.database.models import QuizModel, QuizResultModel, NoteModel


class QuizzesScreen(ctk.CTkFrame):
    """Screen for viewing saved quizzes and results"""
    
    def __init__(self, parent, on_navigate: Optional[Callable] = None, **kwargs):
        super().__init__(parent, fg_color=Colors.BG_PRIMARY, **kwargs)
        
        self.on_navigate = on_navigate
        
        self._create_widgets()
        self.load_data()
    
    def _create_widgets(self):
        """Create screen widgets"""
        
        # Header
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=30, pady=(30, 20))
        
        ctk.CTkLabel(
            header,
            text="Quizzes",
            font=(Fonts.FAMILY, Fonts.SIZE_HEADER_1, "bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack(side="left")
        
        # Stats summary
        self.stats_frame = ctk.CTkFrame(self, fg_color=Colors.BG_SECONDARY, corner_radius=12)
        self.stats_frame.pack(fill="x", padx=30, pady=(0, 20))
        
        stats_inner = ctk.CTkFrame(self.stats_frame, fg_color="transparent")
        stats_inner.pack(fill="x", padx=20, pady=15)
        
        self.total_label = ctk.CTkLabel(
            stats_inner,
            text="Total Quizzes: 0",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY, "bold"),
            text_color=Colors.TEXT_PRIMARY
        )
        self.total_label.pack(side="left")
        
        self.avg_label = ctk.CTkLabel(
            stats_inner,
            text="Avg Score: --",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY),
            text_color=Colors.TEXT_SECONDARY
        )
        self.avg_label.pack(side="left", padx=30)
        
        # Quizzes list
        list_header = ctk.CTkFrame(self, fg_color="transparent")
        list_header.pack(fill="x", padx=30, pady=(10, 5))
        
        ctk.CTkLabel(
            list_header,
            text="Quiz History",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY, "bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack(side="left")
        
        self.list_frame = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            corner_radius=0
        )
        self.list_frame.pack(fill="both", expand=True, padx=30, pady=10)
    
    def load_data(self):
        """Load quizzes and results"""
        # Clear existing
        for widget in self.list_frame.winfo_children():
            widget.destroy()
        
        # Get stats
        stats = QuizResultModel.get_stats()
        self.total_label.configure(text=f"Total Quizzes: {stats['total_quizzes']}")
        if stats['avg_score'] > 0:
            self.avg_label.configure(text=f"Avg Score: {stats['avg_score']}%")
        
        # Get all quiz results
        from src.database.models import get_db
        db = get_db()
        cursor = db.execute("""
            SELECT qr.*, n.title as note_title, q.quiz_type,
                   (SELECT COUNT(*) FROM quiz_results WHERE quiz_id = qr.quiz_id) as attempts
            FROM quiz_results qr
            JOIN notes n ON qr.note_id = n.id
            LEFT JOIN quizzes q ON qr.quiz_id = q.id
            WHERE qr.id IN (
                SELECT MAX(id) 
                FROM quiz_results 
                GROUP BY quiz_id
            )
            ORDER BY qr.created_at DESC
            LIMIT 50
        """)
        results = [dict(row) for row in cursor.fetchall()]
        
        if not results:
            self._show_empty_state()
            return
        
        # Display results
        for result in results:
            self._create_result_card(result)
    
    def _show_empty_state(self):
        """Show empty state"""
        from src.ui.components.state_viewer import StateViewer
        
        # Clear existing
        for widget in self.list_frame.winfo_children():
            widget.destroy()
            
        self.state_viewer = StateViewer(self.list_frame)
        self.state_viewer.pack(fill="both", expand=True, pady=50)
        
        self.state_viewer.show_empty(
            title="No Quizzes Yet",
            description="Open a note and click 'Quiz Me' to generate your first quiz!",
            action_text="Go to Library",
            action_command=lambda: self.on_navigate("library") if self.on_navigate else None
        )
    
    def _create_result_card(self, result: dict):
        """Create a result card"""
        card = ctk.CTkFrame(
            self.list_frame,
            fg_color=Colors.CARD,
            corner_radius=12
        )
        card.pack(fill="x", pady=5)
        
        content = ctk.CTkFrame(card, fg_color="transparent")
        content.pack(fill="x", padx=15, pady=12)
        
        # Left: Quiz info
        left = ctk.CTkFrame(content, fg_color="transparent")
        left.pack(side="left", fill="x", expand=True)
        
        # Note title
        title_label = ctk.CTkLabel(
            left,
            text=result.get('note_title', 'Unknown Note'),
            font=(Fonts.FAMILY, Fonts.SIZE_BODY, "bold"),
            text_color=Colors.TEXT_PRIMARY,
            anchor="w"
        )
        title_label.pack(fill="x")
        
        # Quiz type and date
        quiz_type = result.get('quiz_type', 'mcq').upper()
        date_str = result.get('created_at', '')[:10] if result.get('created_at') else ''
        time_taken = result.get('time_taken', 0)
        time_str = f"{time_taken // 60}m {time_taken % 60}s" if time_taken else "--"
        
        attempts = result.get('attempts', 1)
        attempts_str = f" • {attempts} attempts" if attempts > 1 else ""
        
        info_label = ctk.CTkLabel(
            left,
            text=f"{quiz_type} • {date_str} • ⏱️ {time_str}{attempts_str}",
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
            text_color=Colors.TEXT_MUTED,
            anchor="w"
        )
        info_label.pack(fill="x")
        
        # Right: Score
        right = ctk.CTkFrame(content, fg_color="transparent")
        right.pack(side="right")
        
        score = result.get('score', 0)
        total = result.get('total_questions', 1)
        percentage = int((score / total) * 100) if total > 0 else 0
        
        score_color = Colors.SUCCESS if percentage >= 70 else (Colors.WARNING if percentage >= 50 else Colors.ERROR)
        
        ctk.CTkLabel(
            right,
            text=f"{percentage}%",
            font=(Fonts.FAMILY, Fonts.SIZE_HEADER_2, "bold"),
            text_color=score_color
        ).pack(side="right")
        
        ctk.CTkLabel(
            right,
            text=f"{score}/{total}",
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
            text_color=Colors.TEXT_MUTED
        ).pack(side="right", padx=(0, 10))
        
        # Make card clickable
        def on_click(e, r=result):
            self._show_quiz_detail(r)
        
        card.bind("<Button-1>", on_click)
        content.bind("<Button-1>", on_click)
        left.bind("<Button-1>", on_click)
        title_label.bind("<Button-1>", on_click)
        info_label.bind("<Button-1>", on_click)
        
        # Hover effect
        def on_enter(e):
            card.configure(fg_color=Colors.BG_TERTIARY)
        def on_leave(e):
            card.configure(fg_color=Colors.CARD)
        
        card.bind("<Enter>", on_enter)
        card.bind("<Leave>", on_leave)
    
    def _show_quiz_detail(self, result: dict):
        """Show quiz detail popup with questions and answers"""
        import json
        
        # Get answers from result
        answers_json = result.get('answers_json', '[]')
        try:
            answers = json.loads(answers_json) if answers_json else []
        except:
            answers = []
        
        if not answers:
            return
        
        # Create popup window
        popup = ctk.CTkToplevel(self)
        popup.title("Quiz Review")
        popup.geometry("600x700")
        popup.configure(fg_color=Colors.BG_PRIMARY)
        popup.attributes("-topmost", True)
        
        # Header
        header = ctk.CTkFrame(popup, fg_color=Colors.BG_SECONDARY, height=60)
        header.pack(fill="x")
        header.pack_propagate(False)
        
        header_content = ctk.CTkFrame(header, fg_color="transparent")
        header_content.pack(fill="both", expand=True, padx=15, pady=10)
        
        # Calculate aggregated stats
        from src.database.models import get_db
        db = get_db()
        cursor = db.execute(
            "SELECT score, total_questions FROM quiz_results WHERE quiz_id = ?", 
            (result['quiz_id'],)
        )
        attempts_data = cursor.fetchall()
        
        num_attempts = len(attempts_data)
        if num_attempts > 0:
            scores = [int((row[0] / row[1] * 100) if row[1] > 0 else 0) for row in attempts_data]
            best_score = max(scores)
            lowest_score = min(scores)
        else:
            best_score = int((result.get('score', 0) / result.get('total_questions', 1) * 100))
            lowest_score = best_score
            
        stats_text = f"Attempts: {num_attempts} • Best: {best_score}% • Worst: {lowest_score}%"
        
        info_frame = ctk.CTkFrame(header_content, fg_color="transparent")
        info_frame.pack(side="left")
        
        ctk.CTkLabel(
            info_frame,
            text="📋 Quiz Review",
            font=(Fonts.FAMILY, Fonts.SIZE_HEADER_3, "bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack(anchor="w")
        
        ctk.CTkLabel(
            info_frame,
            text=stats_text,
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
            text_color=Colors.TEXT_SECONDARY
        ).pack(anchor="w")
        
        ctk.CTkButton(
            header_content,
            text="🔄 Redo Quiz",
            font=(Fonts.FAMILY, 13),
            fg_color=Colors.ACCENT_PRIMARY,
            hover_color=Colors.ACCENT_HOVER,
            text_color=Colors.TEXT_PRIMARY,
            height=32,
            width=100,
            corner_radius=6,
            command=lambda: self._redo_quiz(result, popup)
        ).pack(side="right", padx=10)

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
            command=popup.destroy
        ).pack(side="right")
        
        # Scrollable content
        scroll = ctk.CTkScrollableFrame(popup, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=15, pady=15)
        
        # Display each question
        for i, ans in enumerate(answers):
            q_frame = ctk.CTkFrame(scroll, fg_color=Colors.CARD, corner_radius=10)
            q_frame.pack(fill="x", pady=8)
            
            inner = ctk.CTkFrame(q_frame, fg_color="transparent")
            inner.pack(fill="x", padx=15, pady=15)
            
            # Question number and status
            is_correct = ans.get('is_correct', False)
            status_icon = "✓" if is_correct else "✗"
            status_color = Colors.SUCCESS if is_correct else Colors.ERROR
            
            ctk.CTkLabel(
                inner,
                text=f"{status_icon} Question {i+1}",
                font=(Fonts.FAMILY, Fonts.SIZE_SMALL, "bold"),
                text_color=status_color
            ).pack(anchor="w")
            
            # Question text
            ctk.CTkLabel(
                inner,
                text=ans.get('question', ''),
                font=(Fonts.FAMILY, Fonts.SIZE_BODY),
                text_color=Colors.TEXT_PRIMARY,
                wraplength=500,
                justify="left",
                anchor="w"
            ).pack(fill="x", pady=(5, 10))
            
            # For MCQ - show options
            if 'selected' in ans:
                selected = ans.get('selected', -1)
                correct = ans.get('correct', -1)
                
                # Get quiz to get options
                quiz_id = result.get('quiz_id')
                if quiz_id:
                    quiz = QuizModel.get_by_id(quiz_id)
                    if quiz and quiz.get('questions_json'):
                        try:
                            questions = json.loads(quiz['questions_json'])
                            if i < len(questions):
                                options = questions[i].get('options', [])
                                labels = ['A', 'B', 'C', 'D']
                                for j, opt in enumerate(options):
                                    opt_frame = ctk.CTkFrame(inner, fg_color="transparent")
                                    opt_frame.pack(fill="x", pady=2)
                                    
                                    # Determine color
                                    if j == correct:
                                        bg = Colors.SUCCESS
                                        text = "✓ " + labels[j] + ". " + opt
                                    elif j == selected and j != correct:
                                        bg = Colors.ERROR
                                        text = "✗ " + labels[j] + ". " + opt
                                    else:
                                        bg = Colors.BG_TERTIARY
                                        text = "   " + labels[j] + ". " + opt
                                    
                                    opt_label = ctk.CTkLabel(
                                        opt_frame,
                                        text=text,
                                        font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
                                        text_color=Colors.TEXT_PRIMARY if j == correct or j == selected else Colors.TEXT_SECONDARY,
                                        fg_color=bg if j == correct or j == selected else "transparent",
                                        corner_radius=5,
                                        anchor="w"
                                    )
                                    opt_label.pack(fill="x", padx=5, pady=1)
                        except:
                            pass
            
            # For short answer - show user's answer and correct
            elif 'answer' in ans:
                ctk.CTkLabel(
                    inner,
                    text=f"Your answer:",
                    font=(Fonts.FAMILY, Fonts.SIZE_SMALL, "bold"),
                    text_color=Colors.TEXT_SECONDARY
                ).pack(anchor="w")
                
                ctk.CTkLabel(
                    inner,
                    text=ans.get('answer', ''),
                    font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
                    text_color=status_color,
                    wraplength=500,
                    anchor="w"
                ).pack(fill="x", pady=(2, 8))
                
                ctk.CTkLabel(
                    inner,
                    text=f"Correct answer:",
                    font=(Fonts.FAMILY, Fonts.SIZE_SMALL, "bold"),
                    text_color=Colors.TEXT_SECONDARY
                ).pack(anchor="w")
                
                ctk.CTkLabel(
                    inner,
                    text=ans.get('correct_answer', ''),
                    font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
                    text_color=Colors.SUCCESS,
                    wraplength=500,
                    anchor="w"
                ).pack(fill="x", pady=(2, 0))
    
    def _redo_quiz(self, result: dict, popup):
        """Redo a quiz by launching the quiz panel"""
        popup.destroy()
        
        note_id = result.get('note_id')
        quiz_id = result.get('quiz_id')
        if not note_id or not quiz_id:
            return
        
        # Get note content
        from src.database.models import NoteModel, QuizModel
        note = NoteModel.get_by_id(note_id)
        if not note:
            return
            
        # Get original quiz questions
        quiz = QuizModel.get_by_id(quiz_id)
        if not quiz or not quiz.get('questions_json'):
            return
            
        questions = json.loads(quiz['questions_json'])
        content = note.get('content', '')
        
        # Launch quiz panel with existing questions
        # Launch quiz panel with existing questions
        # Launch quiz panel with existing questions
        from src.ui.components.quiz_panel import QuizPanel
        panel = QuizPanel(self.winfo_toplevel(), note_id, content, questions=questions, quiz_type=quiz.get('quiz_type', 'mcq'), quiz_id=quiz_id)
        
        # Wait for panel to close and then refresh
        panel.wait_window()
        self.refresh()
    
    def refresh(self):
        """Refresh the screen"""
        self.load_data()
