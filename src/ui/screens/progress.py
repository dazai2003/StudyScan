"""
Progress Screen
Study progress and statistics display
"""

import customtkinter as ctk
from typing import Optional

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))
from config import Colors, Fonts
from src.ui.components.card import StatCard
from src.database.models import ProgressModel, NoteModel, SubjectModel


class ProgressScreen(ctk.CTkFrame):
    """Progress and statistics screen"""
    
    def __init__(self, parent, **kwargs):
        super().__init__(parent, fg_color=Colors.BG_PRIMARY, **kwargs)
        
        self._create_widgets()
        self.refresh_stats()
    
    def _create_widgets(self):
        """Create screen widgets"""
        
        # Scrollable container
        self.scroll = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            scrollbar_button_color=Colors.BORDER,
            scrollbar_button_hover_color=Colors.ACCENT_PRIMARY
        )
        self.scroll.pack(fill="both", expand=True, padx=30, pady=20)
        
        # Header
        header = ctk.CTkFrame(self.scroll, fg_color="transparent")
        header.pack(fill="x", pady=(0, 25))
        
        ctk.CTkLabel(
            header,
            text="Study Progress",
            font=(Fonts.FAMILY, Fonts.SIZE_HEADER_1, "bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack(anchor="w")
        
        ctk.CTkLabel(
            header,
            text="Track your study activity and progress over time.",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY),
            text_color=Colors.TEXT_SECONDARY
        ).pack(anchor="w", pady=(5, 0))
        
        # Stats overview
        self._create_stats_section()
        
        # Recent activity section
        self._create_activity_section()
    
    def _create_stats_section(self):
        """Create stats cards section"""
        ctk.CTkLabel(
            self.scroll,
            text="📈 Overview",
            font=(Fonts.FAMILY, Fonts.SIZE_HEADER_3, "bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack(anchor="w", pady=(0, 15))
        
        stats_frame = ctk.CTkFrame(self.scroll, fg_color="transparent")
        stats_frame.pack(fill="x", pady=(0, 30))
        stats_frame.grid_columnconfigure((0, 1, 2, 3), weight=1, uniform="stats")
        
        # Total Study Time
        self.stat_time = StatCard(
            stats_frame,
            title="Study Hours",
            value="0",
            icon="⏱️",
            color=Colors.ACCENT_PRIMARY
        )
        self.stat_time.grid(row=0, column=0, padx=(0, 10), sticky="nsew")
        
        # Total Notes
        self.stat_notes = StatCard(
            stats_frame,
            title="Total Notes",
            value="0",
            icon="📝",
            color=Colors.SUCCESS
        )
        self.stat_notes.grid(row=0, column=1, padx=10, sticky="nsew")
        
        # Quizzes Taken
        self.stat_quizzes = StatCard(
            stats_frame,
            title="Quizzes",
            value="0",
            icon="✅",
            color=Colors.WARNING
        )
        self.stat_quizzes.grid(row=0, column=2, padx=10, sticky="nsew")
        
        # Average Score
        self.stat_score = StatCard(
            stats_frame,
            title="Avg Score",
            value="0%",
            icon="🎯",
            color=Colors.ACCENT_SECONDARY
        )
        self.stat_score.grid(row=0, column=3, padx=(10, 0), sticky="nsew")
    
    def _create_activity_section(self):
        """Create recent activity section"""
        ctk.CTkLabel(
            self.scroll,
            text="📋 Recent Activity",
            font=(Fonts.FAMILY, Fonts.SIZE_HEADER_3, "bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack(anchor="w", pady=(0, 15))
        
        self.activity_container = ctk.CTkFrame(
            self.scroll,
            fg_color=Colors.CARD,
            corner_radius=16,
            border_width=1,
            border_color=Colors.BORDER
        )
        self.activity_container.pack(fill="x", pady=(0, 30))
    
    def _create_coming_soon_section(self):
        """Create coming soon placeholder"""
        coming_soon = ctk.CTkFrame(
            self.scroll,
            fg_color=Colors.BG_TERTIARY,
            corner_radius=16
        )
        coming_soon.pack(fill="x")
        
        content = ctk.CTkFrame(coming_soon, fg_color="transparent")
        content.pack(fill="x", padx=30, pady=30)
        
        ctk.CTkLabel(
            content,
            text="🚀 More Coming Soon!",
            font=(Fonts.FAMILY, Fonts.SIZE_HEADER_2, "bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack()
        
        ctk.CTkLabel(
            content,
            text="Detailed analytics, study streaks, and AI-powered insights will be available in future updates.",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY),
            text_color=Colors.TEXT_SECONDARY,
            wraplength=500
        ).pack(pady=(10, 0))
        
        features = [
            "📊 Study time charts and graphs",
            "🔥 Daily study streaks",
            "🎯 Goal setting and tracking",
            "🤖 AI-powered study recommendations"
        ]
        
        features_frame = ctk.CTkFrame(content, fg_color="transparent")
        features_frame.pack(pady=(20, 0))
        
        for feature in features:
            ctk.CTkLabel(
                features_frame,
                text=feature,
                font=(Fonts.FAMILY, Fonts.SIZE_BODY),
                text_color=Colors.TEXT_SECONDARY
            ).pack(pady=3)
    
    def refresh_stats(self):
        """Refresh statistics"""
        # Get stats
        stats = ProgressModel.get_stats()
        notes_count = NoteModel.get_count()
        
        # Get quiz stats from QuizResultModel
        from src.database.models import QuizResultModel
        quiz_stats = QuizResultModel.get_stats()
        
        # Update stat cards
        self.stat_time.update_value(str(stats.get('total_study_hours', 0)))
        self.stat_notes.update_value(str(notes_count))
        self.stat_quizzes.update_value(str(quiz_stats.get('total_quizzes', 0)))
        self.stat_score.update_value(f"{quiz_stats.get('avg_score', 0)}%")
        
        # Update activity list
        self._update_activity_list()
    
    def _update_activity_list(self):
        """Update recent activity list"""
        # Clear existing
        for widget in self.activity_container.winfo_children():
            widget.destroy()
        
        activities = ProgressModel.get_recent_activity(limit=5)
        
        if not activities:
            ctk.CTkLabel(
                self.activity_container,
                text="No activity yet. Start studying to track your progress!",
                font=(Fonts.FAMILY, Fonts.SIZE_BODY),
                text_color=Colors.TEXT_MUTED
            ).pack(padx=20, pady=30)
            return
        
        for i, activity in enumerate(activities):
            self._create_activity_item(activity, i == len(activities) - 1)
    
    def _create_activity_item(self, activity: dict, is_last: bool):
        """Create an activity list item"""
        item = ctk.CTkFrame(self.activity_container, fg_color="transparent")
        item.pack(fill="x", padx=20, pady=15)
        
        # Icon based on activity type
        icons = {
            'study': '📖',
            'quiz': '✅',
            'review': '🔄'
        }
        icon = icons.get(activity.get('activity_type', ''), '📝')
        
        ctk.CTkLabel(
            item,
            text=icon,
            font=(Fonts.FAMILY, 20)
        ).pack(side="left", padx=(0, 15))
        
        # Activity details
        details = ctk.CTkFrame(item, fg_color="transparent")
        details.pack(side="left", fill="x", expand=True)
        
        activity_type = activity.get('activity_type', 'Activity').title()
        note_title = activity.get('note_title', 'Untitled')
        
        ctk.CTkLabel(
            details,
            text=f"{activity_type}: {note_title}",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY, "bold"),
            text_color=Colors.TEXT_PRIMARY,
            anchor="w"
        ).pack(fill="x")
        
        duration = activity.get('duration_minutes', 0)
        score = activity.get('score')
        info_text = f"{duration} minutes"
        if score is not None:
            info_text += f" • Score: {score}%"
        
        ctk.CTkLabel(
            details,
            text=info_text,
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
            text_color=Colors.TEXT_SECONDARY,
            anchor="w"
        ).pack(fill="x")
        
        # Date
        created = activity.get('created_at', '')
        date_str = str(created).split('T')[0] if 'T' in str(created) else str(created)[:10]
        
        ctk.CTkLabel(
            item,
            text=date_str,
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
            text_color=Colors.TEXT_MUTED
        ).pack(side="right")
        
        # Separator
        if not is_last:
            sep = ctk.CTkFrame(
                self.activity_container,
                fg_color=Colors.BORDER,
                height=1
            )
            sep.pack(fill="x", padx=20)
