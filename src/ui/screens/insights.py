"""
Insights Screen
Performance metrics and learning analytics
"""

import customtkinter as ctk
from typing import Optional

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))
from config import Colors, Fonts
from src.database.models import PerformanceModel, WeakTopicModel, StudyTimeModel


class InsightsScreen(ctk.CTkFrame):
    """Performance insights and analytics screen"""
    
    def __init__(self, parent, **kwargs):
        super().__init__(parent, fg_color=Colors.BG_PRIMARY, **kwargs)
        
        # Configure grid to expand properly
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        
        self._create_widgets()
    
    def _create_widgets(self):
        """Create screen widgets"""
        # Scrollable container using grid for proper placement
        self.scroll = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            scrollbar_button_color=Colors.BORDER,
            scrollbar_button_hover_color=Colors.ACCENT_PRIMARY
        )
        self.scroll.grid(row=0, column=0, sticky="nsew", padx=30, pady=20)
        
        # Header
        ctk.CTkLabel(
            self.scroll,
            text="Performance Insights",
            font=(Fonts.FAMILY, Fonts.SIZE_HEADER_1, "bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack(anchor="w", pady=(0, 5))
        
        ctk.CTkLabel(
            self.scroll,
            text="Track your learning progress and identify areas for improvement.",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY),
            text_color=Colors.TEXT_SECONDARY
        ).pack(anchor="w", pady=(0, 20))
        
        # Stats overview
        self._create_stats_overview()
        
        # Weekly activity chart
        self._create_weekly_chart()
        
        # Personalized recommendations
        self._create_recommendations_section()
        

        
        # Subject mastery
        self._create_mastery_section()
        
        # Weak areas
        self._create_weak_areas_section()
        
        # Study time overview
        self._create_study_time_section()
    
    def _create_stats_overview(self):
        """Create stats overview cards"""
        stats_frame = ctk.CTkFrame(self.scroll, fg_color="transparent")
        stats_frame.pack(fill="x", pady=(0, 25))
        
        stats_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)
        
        # Get data
        accuracy = PerformanceModel.get_overall_accuracy()
        improvement = PerformanceModel.get_improvement_rate()
        study_stats = StudyTimeModel.get_stats()
        
        # Accuracy card
        self._create_stat_card(
            stats_frame, 0,
            "", "Accuracy",
            f"{accuracy}%",
            Colors.ACCENT_PRIMARY
        )
        
        # Improvement card
        if improvement == 0:
            imp_text = "New"
            imp_color = Colors.ACCENT_SECONDARY
        else:
            imp_color = Colors.SUCCESS if improvement >= 0 else Colors.ERROR
            imp_text = f"+{improvement}%" if improvement >= 0 else f"{improvement}%"
            
        self._create_stat_card(
            stats_frame, 1,
            "", "Improvement",
            imp_text,
            imp_color
        )
        
        # Study hours card
        self._create_stat_card(
            stats_frame, 2,
            "", "This Week",
            f"{study_stats['week_hours']}h",
            Colors.ACCENT_SECONDARY
        )
        
        # Exam Readiness card
        readiness = self._calculate_readiness()
        readiness_color = Colors.SUCCESS if readiness >= 70 else (Colors.WARNING if readiness >= 40 else Colors.ERROR)
        
        self._create_stat_card(
            stats_frame, 3,
            "", "Exam Readiness",
            f"{readiness}%",
            readiness_color
        )
    
    def _create_stat_card(self, parent, col, icon, title, value, color):
        """Create a stat card"""
        card = ctk.CTkFrame(
            parent,
            fg_color=Colors.CARD,
            corner_radius=16,
            border_width=1,
            border_color=Colors.BORDER
        )
        card.grid(row=0, column=col, padx=5, sticky="nsew")
        
        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(padx=20, pady=15)
        
        if icon:
            ctk.CTkLabel(
                inner,
                text=icon,
                font=(Fonts.FAMILY, 28)
            ).pack()
        
        ctk.CTkLabel(
            inner,
            text=value,
            font=(Fonts.FAMILY, Fonts.SIZE_HEADER_2, "bold"),
            text_color=color
        ).pack(pady=(5, 0))
        
        ctk.CTkLabel(
            inner,
            text=title,
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
            text_color=Colors.TEXT_MUTED
        ).pack()
    
    def _create_mastery_section(self):
        """Create subject mastery section"""
        ctk.CTkLabel(
            self.scroll,
            text="Subject Mastery",
            font=(Fonts.FAMILY, Fonts.SIZE_HEADER_3, "bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack(anchor="w", pady=(10, 15))
        
        mastery_data = PerformanceModel.get_subject_mastery()
        
        if not mastery_data:
            ctk.CTkLabel(
                self.scroll,
                text="No subjects yet. Add subjects and complete quizzes to see mastery levels.",
                font=(Fonts.FAMILY, Fonts.SIZE_BODY),
                text_color=Colors.TEXT_MUTED
            ).pack(anchor="w", pady=10)
            return
        
        for subject in mastery_data:
            self._create_mastery_bar(subject)
    
    def _create_mastery_bar(self, subject):
        """Create a mastery progress bar"""
        bar_frame = ctk.CTkFrame(
            self.scroll,
            fg_color=Colors.CARD,
            corner_radius=12
        )
        bar_frame.pack(fill="x", pady=4)
        
        inner = ctk.CTkFrame(bar_frame, fg_color="transparent")
        inner.pack(fill="x", padx=15, pady=12)
        
        # Subject name and percentage
        top_row = ctk.CTkFrame(inner, fg_color="transparent")
        top_row.pack(fill="x")
        
        # Color indicator
        color = subject.get('subject_color') or Colors.ACCENT_PRIMARY
        ctk.CTkFrame(
            top_row,
            width=12,
            height=12,
            fg_color=color,
            corner_radius=6
        ).pack(side="left", padx=(0, 10))
        
        ctk.CTkLabel(
            top_row,
            text=subject.get('subject_name', 'Unknown'),
            font=(Fonts.FAMILY, Fonts.SIZE_BODY, "bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack(side="left")
        
        mastery = subject.get('mastery', 0)
        mastery_color = Colors.SUCCESS if mastery >= 70 else (Colors.WARNING if mastery >= 50 else Colors.ERROR)
        
        ctk.CTkLabel(
            top_row,
            text=f"{mastery}%",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY, "bold"),
            text_color=mastery_color
        ).pack(side="right")
        
        # Progress bar
        progress_bg = ctk.CTkFrame(
            inner,
            height=8,
            fg_color=Colors.BG_TERTIARY,
            corner_radius=4
        )
        progress_bg.pack(fill="x", pady=(8, 0))
        
        if mastery > 0:
            progress_fill = ctk.CTkFrame(
                progress_bg,
                height=8,
                fg_color=mastery_color,
                corner_radius=4
            )
            progress_fill.place(relx=0, rely=0, relwidth=mastery/100, relheight=1)
    
    def _create_weak_areas_section(self):
        """Create weak areas section"""
        ctk.CTkLabel(
            self.scroll,
            text="Weak Areas",
            font=(Fonts.FAMILY, Fonts.SIZE_HEADER_3, "bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack(anchor="w", pady=(25, 15))
        
        weak_areas = PerformanceModel.get_weak_areas(limit=5)
        
        if not weak_areas:
            success_frame = ctk.CTkFrame(
                self.scroll,
                fg_color=Colors.CARD,
                corner_radius=12
            )
            success_frame.pack(fill="x", pady=5)
            
            ctk.CTkLabel(
                success_frame,
                text="No weak areas detected! Keep up the great work!",
                font=(Fonts.FAMILY, Fonts.SIZE_BODY),
                text_color=Colors.SUCCESS
            ).pack(padx=20, pady=15)
            return
        
        for area in weak_areas:
            self._create_weak_area_item(area)
    
    def _create_weak_area_item(self, area):
        """Create a weak area item"""
        item = ctk.CTkFrame(
            self.scroll,
            fg_color=Colors.CARD,
            corner_radius=10
        )
        item.pack(fill="x", pady=3)
        
        inner = ctk.CTkFrame(item, fg_color="transparent")
        inner.pack(fill="x", padx=15, pady=10)
        
        # Left side: indicator + topic info
        left = ctk.CTkFrame(inner, fg_color="transparent")
        left.pack(side="left", fill="x", expand=True)
        
        # Topic name
        ctk.CTkLabel(
            left,
            text=f"{area.get('topic', 'Unknown')}",
            font=(Fonts.FAMILY, Fonts.SIZE_BODY, "bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack(anchor="w")
        
        # Source + detail
        source = area.get('source', '')
        detail = area.get('detail', f"{area.get('incorrect_count', 0)} mistakes")
        ctk.CTkLabel(
            left,
            text=f"{source}  -  {detail}",
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
            text_color=Colors.TEXT_MUTED
        ).pack(anchor="w", pady=(2, 0))
        
        # Right side: severity badge
        weakness = area.get('weakness_score', area.get('incorrect_count', 0))
        if weakness >= 70:
            badge_color = Colors.ERROR
            badge_text = "High"
        elif weakness >= 40:
            badge_color = Colors.WARNING
            badge_text = "Medium"
        else:
            badge_color = Colors.TEXT_MUTED
            badge_text = "Low"
        
        ctk.CTkLabel(
            inner,
            text=badge_text,
            font=(Fonts.FAMILY, Fonts.SIZE_SMALL, "bold"),
            text_color=badge_color
        ).pack(side="right")
    
    def _create_study_time_section(self):
        """Create study time breakdown"""
        ctk.CTkLabel(
            self.scroll,
            text="Study Time by Activity",
            font=(Fonts.FAMILY, Fonts.SIZE_HEADER_3, "bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack(anchor="w", pady=(25, 15))
        
        activity_data = StudyTimeModel.get_by_activity()
        
        if not activity_data:
            ctk.CTkLabel(
                self.scroll,
                text="No study time recorded yet. Start reading notes!",
                font=(Fonts.FAMILY, Fonts.SIZE_BODY),
                text_color=Colors.TEXT_MUTED
            ).pack(anchor="w", pady=10)
            return
        
        # Activity icons
        activity_icons = {
            'reading': '📖',
            'flashcards': '🃏',
            'quiz': '✅',
            'practice': '📝',
            'revision': '🔄'
        }
        
        for activity in activity_data:
            activity_frame = ctk.CTkFrame(
                self.scroll,
                fg_color=Colors.CARD,
                corner_radius=10
            )
            activity_frame.pack(fill="x", pady=3)
            
            inner = ctk.CTkFrame(activity_frame, fg_color="transparent")
            inner.pack(fill="x", padx=15, pady=10)
            
            activity_type = activity.get('activity_type', 'reading')
            icon = activity_icons.get(activity_type, '📖')
            
            # No icon for cleaner look
            # ctk.CTkLabel(
            #     inner,
            #     text=icon,
            #     font=(Fonts.FAMILY, 16)
            # ).pack(side="left", padx=(0, 10))
            
            ctk.CTkLabel(
                inner,
                text=activity_type.capitalize(),
                font=(Fonts.FAMILY, Fonts.SIZE_BODY),
                text_color=Colors.TEXT_PRIMARY
            ).pack(side="left")
            
            # Format time
            seconds = activity.get('total_seconds', 0)
            if seconds >= 3600:
                time_str = f"{seconds // 3600}h {(seconds % 3600) // 60}m"
            else:
                time_str = f"{seconds // 60}m"
            
            ctk.CTkLabel(
                inner,
                text=time_str,
                font=(Fonts.FAMILY, Fonts.SIZE_BODY, "bold"),
                text_color=Colors.ACCENT_PRIMARY
            ).pack(side="right")
    
    def _create_weekly_chart(self):
        """Create weekly activity bar chart"""
        ctk.CTkLabel(
            self.scroll,
            text="Weekly Activity",
            font=(Fonts.FAMILY, Fonts.SIZE_HEADER_3, "bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack(anchor="w", pady=(10, 15))
        
        chart_frame = ctk.CTkFrame(
            self.scroll,
            fg_color=Colors.CARD,
            corner_radius=12
        )
        chart_frame.pack(fill="x", pady=(0, 20))
        
        chart_inner = ctk.CTkFrame(chart_frame, fg_color="transparent")
        chart_inner.pack(fill="x", padx=20, pady=15)
        
        # Get daily data
        daily_data = StudyTimeModel.get_daily_breakdown(7)
        
        # Day labels
        days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
        from datetime import datetime, timedelta
        
        # Create bar chart
        bars_frame = ctk.CTkFrame(chart_inner, fg_color="transparent", height=120)
        bars_frame.pack(fill="x")
        bars_frame.pack_propagate(False)
        
        # Find max for scaling
        max_time = max([d.get('total_seconds', 0) for d in daily_data]) if daily_data else 60
        if max_time == 0:
            max_time = 60
        
        # Create date lookup
        date_times = {}
        for d in daily_data:
            date_times[d['date']] = d['total_seconds']
        
        for i in range(7):
            day_date = (datetime.now() - timedelta(days=6-i)).strftime('%Y-%m-%d')
            seconds = date_times.get(day_date, 0)
            height_pct = min(seconds / max_time, 1.0) if max_time > 0 else 0
            
            bar_container = ctk.CTkFrame(bars_frame, fg_color="transparent")
            bar_container.pack(side="left", fill="both", expand=True, padx=3)
            
            # Bar
            bar_height = max(int(80 * height_pct), 4)
            bar = ctk.CTkFrame(
                bar_container,
                height=bar_height,
                fg_color=Colors.ACCENT_PRIMARY if seconds > 0 else Colors.BG_TERTIARY,
                corner_radius=4
            )
            bar.pack(side="bottom", fill="x", pady=(0, 5))
            
            # Day label
            day_name = (datetime.now() - timedelta(days=6-i)).strftime('%a')
            ctk.CTkLabel(
                bar_container,
                text=day_name,
                font=(Fonts.FAMILY, Fonts.SIZE_CAPTION),
                text_color=Colors.TEXT_MUTED
            ).pack(side="bottom")
    
    def _create_recommendations_section(self):
        """Create personalized recommendations"""
        ctk.CTkLabel(
            self.scroll,
            text="Recommendations",
            font=(Fonts.FAMILY, Fonts.SIZE_HEADER_3, "bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack(anchor="w", pady=(10, 15))
        
        recommendations = self._generate_recommendations()
        
        for rec in recommendations:
            rec_frame = ctk.CTkFrame(
                self.scroll,
                fg_color=Colors.CARD,
                corner_radius=10
            )
            rec_frame.pack(fill="x", pady=3)
            
            inner = ctk.CTkFrame(rec_frame, fg_color="transparent")
            inner.pack(fill="x", padx=15, pady=12)
            
            if rec.get('icon'):
                 ctk.CTkLabel(
                    inner,
                    text=rec.get('icon'),
                    font=(Fonts.FAMILY, 18)
                ).pack(side="left", padx=(0, 12))
            
            text_frame = ctk.CTkFrame(inner, fg_color="transparent")
            text_frame.pack(side="left", fill="x", expand=True)
            
            ctk.CTkLabel(
                text_frame,
                text=rec.get('title', ''),
                font=(Fonts.FAMILY, Fonts.SIZE_BODY, "bold"),
                text_color=Colors.TEXT_PRIMARY
            ).pack(anchor="w")
            
            ctk.CTkLabel(
                text_frame,
                text=rec.get('description', ''),
                font=(Fonts.FAMILY, Fonts.SIZE_SMALL),
                text_color=Colors.TEXT_MUTED
            ).pack(anchor="w")
    
    def _generate_recommendations(self):
        """Generate personalized recommendations"""
        recommendations = []
        
        # Check study time
        stats = StudyTimeModel.get_stats()
        if stats['today_seconds'] < 1800:  # Less than 30 min
            recommendations.append({
                'icon': '',
                'title': 'Study More Today',
                'description': 'Try to study for at least 30 minutes daily for best results.'
            })
        
        # Check weak areas
        weak_areas = PerformanceModel.get_weak_areas(3)
        if weak_areas:
            recommendations.append({
                'icon': '',
                'title': f"Focus on {weak_areas[0].get('topic', 'weak topics')}",
                'description': 'This topic needs more practice based on your performance.'
            })
        
        # Check accuracy
        accuracy = PerformanceModel.get_overall_accuracy()
        if accuracy < 70 and accuracy > 0:
            recommendations.append({
                'icon': '',
                'title': 'Review Your Notes',
                'description': 'Your accuracy is below 70%. Review notes before quizzes.'
            })
        
        # Check flashcards
        from src.database.models import FlashcardModel
        due_count = FlashcardModel.get_due_count()
        if due_count > 0:
            recommendations.append({
                'icon': '',
                'title': f'{due_count} Flashcards Due',
                'description': 'Review your flashcards to maintain memory.'
            })
        
        if not recommendations:
            recommendations.append({
                'icon': '',
                'title': 'Great Progress!',
                'description': 'Keep up the consistent study habits.'
            })
        
        return recommendations
    
    def _create_readiness_section(self):
        """Create exam readiness indicator"""
        ctk.CTkLabel(
            self.scroll,
            text="Exam Readiness",
            font=(Fonts.FAMILY, Fonts.SIZE_HEADER_3, "bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack(anchor="w", pady=(10, 15))
        
        readiness = self._calculate_readiness()
        
        readiness_frame = ctk.CTkFrame(
            self.scroll,
            fg_color=Colors.CARD,
            corner_radius=12
        )
        readiness_frame.pack(fill="x", pady=(0, 15))
        
        inner = ctk.CTkFrame(readiness_frame, fg_color="transparent")
        inner.pack(fill="x", padx=20, pady=15)
        
        # Readiness score
        score_color = Colors.SUCCESS if readiness >= 70 else (Colors.WARNING if readiness >= 40 else Colors.ERROR)
        
        left = ctk.CTkFrame(inner, fg_color="transparent")
        left.pack(side="left")
        
        ctk.CTkLabel(
            left,
            text=f"{readiness}%",
            font=(Fonts.FAMILY, 36, "bold"),
            text_color=score_color
        ).pack()
        
        status = "Ready!" if readiness >= 70 else ("Almost There" if readiness >= 40 else "Keep Studying")
        ctk.CTkLabel(
            left,
            text=status,
            font=(Fonts.FAMILY, Fonts.SIZE_BODY),
            text_color=Colors.TEXT_SECONDARY
        ).pack()
        
        # Progress bar
        progress_frame = ctk.CTkFrame(inner, fg_color="transparent")
        progress_frame.pack(side="right", fill="x", expand=True, padx=(20, 0))
        
        progress_bg = ctk.CTkFrame(
            progress_frame,
            height=12,
            fg_color=Colors.BG_TERTIARY,
            corner_radius=6
        )
        progress_bg.pack(fill="x")
        
        if readiness > 0:
            progress_fill = ctk.CTkFrame(
                progress_bg,
                height=12,
                fg_color=score_color,
                corner_radius=6
            )
            progress_fill.place(relx=0, rely=0, relwidth=readiness/100, relheight=1)
    
    def _calculate_readiness(self):
        """Calculate exam readiness score"""
        # Weighted factors
        accuracy = PerformanceModel.get_overall_accuracy()
        study_stats = StudyTimeModel.get_stats()
        mastery_data = PerformanceModel.get_subject_mastery()
        
        # Average mastery
        avg_mastery = sum(s.get('mastery', 0) for s in mastery_data) / len(mastery_data) if mastery_data else 0
        
        # Study consistency (hours this week)
        study_factor = min(study_stats['week_hours'] / 10 * 100, 100)  # 10h/week = 100%
        
        # Calculate weighted score
        readiness = int((accuracy * 0.4) + (avg_mastery * 0.4) + (study_factor * 0.2))
        return min(readiness, 100)

    def refresh_data(self):
        """Refresh insights data"""
        # Recreate widgets
        for widget in self.scroll.winfo_children():
            widget.destroy()
        self._create_widgets()
