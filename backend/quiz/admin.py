from django.contrib import admin
from django.utils.html import format_html
from .models import Quiz, Question, QuestionChoice


@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):
    """Admin interface for Quiz model."""
    
    list_display = [
        'title',
        'created_by',
        'status_badge',
        'total_questions',
        'total_points',
        'passing_score',
        'created_at'
    ]
    list_filter = ['status', 'is_active', 'created_at', 'shuffle_questions']
    search_fields = ['title', 'description', 'created_by__username']
    readonly_fields = ['id', 'created_at', 'updated_at', 'published_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('id', 'title', 'description', 'created_by')
        }),
        ('Settings', {
            'fields': (
                'status',
                'duration_minutes',
                'passing_score',
                'attempts_allowed',
                'show_results_immediately',
                'show_correct_answers'
            )
        }),
        ('Randomization', {
            'fields': ('shuffle_questions', 'shuffle_choices'),
            'classes': ('collapse',)
        }),
        ('Status', {
            'fields': ('is_active', 'created_at', 'updated_at', 'published_at'),
            'classes': ('collapse',)
        })
    )
    
    def status_badge(self, obj):
        """Display status as colored badge."""
        colors = {
            'draft': '#FFC107',
            'published': '#28A745',
            'archived': '#DC3545'
        }
        color = colors.get(obj.status, '#6C757D')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 8px; '
            'border-radius: 3px; font-weight: bold;">{}</span>',
            color,
            obj.get_status_display()
        )
    status_badge.short_description = 'Status'


class QuestionChoiceInline(admin.TabularInline):
    """Inline admin for QuestionChoice within Question."""
    
    model = QuestionChoice
    extra = 1
    fields = ['order', 'text', 'is_correct']
    ordering = ['order']


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    """Admin interface for Question model."""
    
    list_display = [
        'question_text',
        'quiz',
        'type_badge',
        'order',
        'points',
        'is_required',
        'created_at'
    ]
    list_filter = ['type', 'quiz', 'is_required', 'is_active', 'created_at']
    search_fields = ['text', 'quiz__title']
    readonly_fields = ['id', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Question Details', {
            'fields': ('id', 'quiz', 'type', 'text', 'order', 'points', 'is_required')
        }),
        ('Feedback', {
            'fields': ('explanation',),
            'classes': ('collapse',)
        }),
        ('Status', {
            'fields': ('is_active', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )
    
    inlines = [QuestionChoiceInline]
    
    def question_text(self, obj):
        """Display truncated question text."""
        return obj.text[:60] + '...' if len(obj.text) > 60 else obj.text
    question_text.short_description = 'Question'
    
    def type_badge(self, obj):
        """Display question type as badge."""
        colors = {
            'mcq': '#007BFF',
            'true_false': '#17A2B8',
            'short_answer': '#6C757D'
        }
        color = colors.get(obj.type, '#6C757D')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 8px; '
            'border-radius: 3px; font-weight: bold;">{}</span>',
            color,
            obj.get_type_display()
        )
    type_badge.short_description = 'Type'


@admin.register(QuestionChoice)
class QuestionChoiceAdmin(admin.ModelAdmin):
    """Admin interface for QuestionChoice model."""
    
    list_display = ['text', 'question', 'order', 'correct_badge', 'created_at']
    list_filter = ['is_correct', 'question__quiz']
    search_fields = ['text', 'question__text']
    readonly_fields = ['id', 'created_at']
    
    fieldsets = (
        ('Choice Details', {
            'fields': ('id', 'question', 'text', 'order', 'is_correct')
        }),
        ('Status', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        })
    )
    
    def correct_badge(self, obj):
        """Display correct answer status."""
        if obj.is_correct:
            return format_html(
                '<span style="background-color: #28A745; color: white; padding: 3px 8px; '
                'border-radius: 3px; font-weight: bold;">✓ Correct</span>'
            )
        return format_html(
            '<span style="background-color: #DC3545; color: white; padding: 3px 8px; '
            'border-radius: 3px; font-weight: bold;">✗ Incorrect</span>'
        )
    correct_badge.short_description = 'Is Correct?'

