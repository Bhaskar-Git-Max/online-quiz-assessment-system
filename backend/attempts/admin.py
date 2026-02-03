from django.contrib import admin
from django.utils.html import format_html
from .models import QuizAttempt, AttemptAnswer


class AttemptAnswerInline(admin.TabularInline):
    """Inline admin for AttemptAnswer within QuizAttempt."""
    
    model = AttemptAnswer
    extra = 0
    fields = ['question', 'student_answer', 'chosen_choice', 'is_correct', 'is_valid']
    readonly_fields = ['question', 'student_answer', 'chosen_choice', 'answered_at']
    can_delete = False


@admin.register(QuizAttempt)
class QuizAttemptAdmin(admin.ModelAdmin):
    """Admin interface for QuizAttempt model."""
    
    list_display = [
        'student',
        'quiz',
        'status_badge',
        'score_display',
        'completion_time',
        'started_at'
    ]
    list_filter = ['is_completed', 'is_passed', 'quiz', 'started_at']
    search_fields = ['student__username', 'quiz__title']
    readonly_fields = ['id', 'started_at', 'submitted_at', 'duration_seconds']
    
    fieldsets = (
        ('Attempt Info', {
            'fields': ('id', 'student', 'quiz', 'started_at', 'submitted_at')
        }),
        ('Timing', {
            'fields': ('duration_seconds',),
            'classes': ('collapse',)
        }),
        ('Scoring', {
            'fields': ('score_obtained', 'total_points', 'score_percentage', 'is_passed')
        }),
        ('Status', {
            'fields': ('is_completed',),
            'classes': ('collapse',)
        })
    )
    
    inlines = [AttemptAnswerInline]
    
    def status_badge(self, obj):
        """Display attempt status as badge."""
        if obj.is_completed:
            if obj.is_passed:
                color = '#28A745'
                status = '✓ Passed'
            else:
                color = '#DC3545'
                status = '✗ Failed'
        else:
            color = '#FFC107'
            status = '⏳ In Progress'
        
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 8px; '
            'border-radius: 3px; font-weight: bold;">{}</span>',
            color,
            status
        )
    status_badge.short_description = 'Status'
    
    def score_display(self, obj):
        """Display score with color coding."""
        color = '#28A745' if obj.is_passed else '#DC3545'
        return format_html(
            '<span style="background-color: {}; color: white; padding: 5px 10px; '
            'border-radius: 3px; font-weight: bold;">{}/{}  ({}%)</span>',
            color,
            obj.score_obtained,
            obj.total_points,
            obj.score_percentage
        )
    score_display.short_description = 'Score'
    
    def completion_time(self, obj):
        """Display time taken to complete attempt."""
        if obj.is_completed and obj.duration_seconds:
            hours = obj.duration_seconds // 3600
            minutes = (obj.duration_seconds % 3600) // 60
            seconds = obj.duration_seconds % 60
            
            if hours > 0:
                return f"{hours}h {minutes}m {seconds}s"
            elif minutes > 0:
                return f"{minutes}m {seconds}s"
            else:
                return f"{seconds}s"
        return "Not completed"
    completion_time.short_description = 'Time Taken'


@admin.register(AttemptAnswer)
class AttemptAnswerAdmin(admin.ModelAdmin):
    """Admin interface for AttemptAnswer model."""
    
    list_display = [
        'question_display',
        'student_display',
        'answer_preview',
        'correct_badge',
        'answered_at'
    ]
    list_filter = ['is_correct', 'is_valid', 'question__type', 'answered_at']
    search_fields = ['attempt__student__username', 'question__text', 'student_answer']
    readonly_fields = ['id', 'answered_at', 'attempt', 'question']
    
    fieldsets = (
        ('Answer Details', {
            'fields': ('id', 'attempt', 'question')
        }),
        ('Student Response', {
            'fields': ('student_answer', 'chosen_choice')
        }),
        ('Evaluation', {
            'fields': ('is_correct', 'is_valid')
        }),
        ('Status', {
            'fields': ('answered_at',),
            'classes': ('collapse',)
        })
    )
    
    def question_display(self, obj):
        """Display question text."""
        return f"Q{obj.question.order}: {obj.question.text[:50]}..."
    question_display.short_description = 'Question'
    
    def student_display(self, obj):
        """Display student name."""
        return obj.attempt.student.get_full_name() or obj.attempt.student.username
    student_display.short_description = 'Student'
    
    def answer_preview(self, obj):
        """Display answer preview based on question type."""
        if obj.chosen_choice:
            return f"Selected: {obj.chosen_choice.text[:40]}..."
        elif obj.student_answer:
            return obj.student_answer[:50] + "..." if len(obj.student_answer) > 50 else obj.student_answer
        return "No answer"
    answer_preview.short_description = 'Answer'
    
    def correct_badge(self, obj):
        """Display correctness status."""
        if not obj.is_valid:
            color = '#6C757D'
            status = '⚠ Invalid'
        elif obj.is_correct:
            color = '#28A745'
            status = '✓ Correct'
        else:
            color = '#DC3545'
            status = '✗ Incorrect'
        
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 8px; '
            'border-radius: 3px; font-weight: bold;">{}</span>',
            color,
            status
        )
    correct_badge.short_description = 'Correct?'

