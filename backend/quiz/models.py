import uuid
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
from accounts.models import User


class Quiz(models.Model):
    """
    Quiz Model - Represents a quiz/assessment created by an admin.
    
    Attributes:
        id: UUID primary key
        title: Name of the quiz
        description: Detailed description
        created_by: Admin who created the quiz
        status: draft, published, or archived
        duration_minutes: Time allowed to complete the quiz (0 = unlimited)
        passing_score: Minimum percentage required to pass (0-100)
        show_results_immediately: Whether to show results after submission
        show_correct_answers: Whether to reveal correct answers
        attempts_allowed: Number of attempts per student (0 = unlimited)
        shuffle_questions: Randomize question order
        shuffle_choices: Randomize answer choices for MCQ
        is_active: Soft delete flag
    """
    
    STATUS_CHOICES = (
        ('draft', 'Draft'),
        ('published', 'Published'),
        ('archived', 'Archived'),
    )
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=255, unique=True)
    description = models.TextField(blank=True)
    created_by = models.ForeignKey(User, on_delete=models.PROTECT, related_name='quizzes_created')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    
    # Quiz Settings
    duration_minutes = models.IntegerField(
        default=0,
        validators=[MinValueValidator(0)],
        help_text="0 means unlimited time"
    )
    passing_score = models.IntegerField(
        default=50,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text="Percentage required to pass (0-100)"
    )
    show_results_immediately = models.BooleanField(default=True)
    show_correct_answers = models.BooleanField(default=True)
    attempts_allowed = models.IntegerField(
        default=0,
        validators=[MinValueValidator(0)],
        help_text="0 means unlimited attempts"
    )
    shuffle_questions = models.BooleanField(default=False)
    shuffle_choices = models.BooleanField(default=False)
    
    # Audit Fields
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    published_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['created_by', 'status']),
            models.Index(fields=['status']),
            models.Index(fields=['is_active']),
        ]
        verbose_name = 'Quiz'
        verbose_name_plural = 'Quizzes'

    def __str__(self):
        return f"{self.title} ({self.get_status_display()})"

    def save(self, *args, **kwargs):
        """Auto-set published_at when status changes to published."""
        if self.status == 'published' and self.published_at is None:
            self.published_at = timezone.now()
        super().save(*args, **kwargs)

    @property
    def total_questions(self):
        """Count total questions in this quiz."""
        return self.questions.filter(is_active=True).count()

    @property
    def total_points(self):
        """Calculate total points for all questions."""
        return self.questions.filter(is_active=True).aggregate(
            total=models.Sum('points')
        )['total'] or 0

    @property
    def is_published(self):
        """Check if quiz is published."""
        return self.status == 'published'


class Question(models.Model):
    """
    Question Model - Individual questions within a quiz.
    
    Attributes:
        id: UUID primary key
        quiz: Parent quiz
        type: MCQ, True/False, or Short Answer
        text: Question content
        explanation: Explanation shown after answer
        order: Display order in quiz
        points: Points awarded for correct answer
        is_required: Whether answer is mandatory
    """
    
    QUESTION_TYPES = (
        ('mcq', 'Multiple Choice'),
        ('true_false', 'True/False'),
        ('short_answer', 'Short Answer'),
    )
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name='questions')
    type = models.CharField(max_length=20, choices=QUESTION_TYPES, default='mcq')
    text = models.TextField()
    explanation = models.TextField(blank=True, help_text="Shown after submission")
    order = models.PositiveIntegerField(default=0)
    points = models.IntegerField(
        default=1,
        validators=[MinValueValidator(0), MaxValueValidator(1000)]
    )
    is_required = models.BooleanField(default=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['quiz', 'order']
        unique_together = ['quiz', 'order']
        indexes = [
            models.Index(fields=['quiz', 'is_active']),
        ]
        verbose_name = 'Question'
        verbose_name_plural = 'Questions'

    def __str__(self):
        return f"Q{self.order}: {self.text[:50]}..."

    @property
    def is_mcq(self):
        """Check if question is multiple choice."""
        return self.type == 'mcq'

    @property
    def is_true_false(self):
        """Check if question is true/false."""
        return self.type == 'true_false'

    @property
    def is_short_answer(self):
        """Check if question is short answer."""
        return self.type == 'short_answer'


class QuestionChoice(models.Model):
    """
    Question Choice Model - Answer options for MCQ and True/False questions.
    
    Attributes:
        id: UUID primary key
        question: Parent question
        text: Choice text/label
        is_correct: Mark correct answer
        order: Display order
    """
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    question = models.ForeignKey(
        Question,
        on_delete=models.CASCADE,
        related_name='choices',
        limit_choices_to={'type__in': ['mcq', 'true_false']}
    )
    text = models.CharField(max_length=500)
    is_correct = models.BooleanField(default=False)
    order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['question', 'order']
        unique_together = ['question', 'order']
        indexes = [
            models.Index(fields=['question', 'is_correct']),
        ]
        verbose_name = 'Question Choice'
        verbose_name_plural = 'Question Choices'

    def __str__(self):
        return f"{self.text[:50]}... {'✓' if self.is_correct else '✗'}"

    def save(self, *args, **kwargs):
        """Ensure only one correct answer exists for True/False questions."""
        if self.question.is_true_false and self.is_correct:
            # Unmark other choices
            QuestionChoice.objects.filter(question=self.question).update(is_correct=False)
        super().save(*args, **kwargs)

