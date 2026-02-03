import uuid
from django.db import models
from django.utils import timezone
from datetime import timedelta
from django.core.validators import MinValueValidator, MaxValueValidator
from accounts.models import User
from quiz.models import Quiz, Question, QuestionChoice


class QuizAttempt(models.Model):
    """
    Quiz Attempt Model - Records when a student attempts a quiz.
    
    Attributes:
        id: UUID primary key
        quiz: Quiz being attempted
        student: Student attempting the quiz
        started_at: When attempt started
        submitted_at: When attempt was submitted
        duration_seconds: Actual time spent on quiz
        is_completed: Whether attempt was submitted
        is_passed: Whether student passed the quiz
        score_obtained: Points earned by student
        total_points: Total possible points
        score_percentage: Percentage score (0-100)
    """
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    quiz = models.ForeignKey(Quiz, on_delete=models.PROTECT, related_name='attempts')
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='quiz_attempts')
    
    # Timing
    started_at = models.DateTimeField(auto_now_add=True)
    submitted_at = models.DateTimeField(null=True, blank=True)
    duration_seconds = models.IntegerField(
        default=0,
        validators=[MinValueValidator(0)],
        help_text="Duration in seconds"
    )
    
    # Scoring
    is_completed = models.BooleanField(default=False)
    is_passed = models.BooleanField(default=False)
    score_obtained = models.IntegerField(
        default=0,
        validators=[MinValueValidator(0)]
    )
    total_points = models.IntegerField(
        default=0,
        validators=[MinValueValidator(0)]
    )
    score_percentage = models.IntegerField(
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(100)]
    )

    class Meta:
        ordering = ['-started_at']
        unique_together = [['quiz', 'student', 'started_at']]  # Allow multiple attempts
        indexes = [
            models.Index(fields=['student', 'quiz']),
            models.Index(fields=['is_completed']),
            models.Index(fields=['is_passed']),
        ]
        verbose_name = 'Quiz Attempt'
        verbose_name_plural = 'Quiz Attempts'

    def __str__(self):
        return f"{self.student.username} - {self.quiz.title} ({self.score_percentage}%)"

    @property
    def is_time_expired(self):
        """Check if time limit has expired."""
        if self.quiz.duration_minutes == 0:
            return False
        
        time_limit = timedelta(minutes=self.quiz.duration_minutes)
        elapsed = timezone.now() - self.started_at
        return elapsed > time_limit

    @property
    def time_remaining_seconds(self):
        """Calculate remaining time in seconds."""
        if self.quiz.duration_minutes == 0 or self.is_completed:
            return None
        
        time_limit_seconds = self.quiz.duration_minutes * 60
        elapsed_seconds = (timezone.now() - self.started_at).total_seconds()
        remaining = int(time_limit_seconds - elapsed_seconds)
        return max(0, remaining)

    def calculate_score(self):
        """
        Calculate score based on student answers.
        Updates score_obtained, total_points, score_percentage, and is_passed.
        """
        self.total_points = self.quiz.total_points
        
        # Calculate obtained score
        score = 0
        answers = self.answers.filter(is_valid=True)
        
        for answer in answers:
            if answer.is_correct:
                score += answer.question.points
        
        self.score_obtained = score
        
        # Calculate percentage
        if self.total_points > 0:
            self.score_percentage = int((score / self.total_points) * 100)
        
        # Check if passed
        self.is_passed = self.score_percentage >= self.quiz.passing_score
        
        return self

    def submit(self):
        """
        Mark attempt as submitted and calculate final score.
        """
        if self.is_completed:
            raise ValueError("Attempt already submitted")
        
        self.submitted_at = timezone.now()
        self.is_completed = True
        self.duration_seconds = int((self.submitted_at - self.started_at).total_seconds())
        
        self.calculate_score()
        self.save()

    def get_progress_percentage(self):
        """Calculate percentage of questions answered."""
        total_questions = self.quiz.total_questions
        if total_questions == 0:
            return 0
        
        answered = self.answers.filter(student_answer__isnull=False).count()
        return int((answered / total_questions) * 100)


class AttemptAnswer(models.Model):
    """
    Attempt Answer Model - Records student's answers to individual questions.
    
    Attributes:
        id: UUID primary key
        attempt: Parent quiz attempt
        question: Question being answered
        student_answer: Student's answer (text for short answer, UUID for choice)
        chosen_choice: The choice selected (for MCQ/True False)
        is_correct: Whether answer is marked correct
        is_valid: Whether answer was submitted properly
        answered_at: When answer was submitted/changed
    """
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    attempt = models.ForeignKey(
        QuizAttempt,
        on_delete=models.CASCADE,
        related_name='answers'
    )
    question = models.ForeignKey(Question, on_delete=models.PROTECT)
    
    # Student's response
    student_answer = models.TextField(blank=True, help_text="Raw answer text/response")
    chosen_choice = models.ForeignKey(
        QuestionChoice,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='attempt_answers'
    )
    
    # Evaluation
    is_correct = models.BooleanField(default=False)
    is_valid = models.BooleanField(default=True)  # False if answer is incomplete/invalid
    answered_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['question__order']
        unique_together = [['attempt', 'question']]
        indexes = [
            models.Index(fields=['attempt', 'is_correct']),
            models.Index(fields=['question']),
        ]
        verbose_name = 'Attempt Answer'
        verbose_name_plural = 'Attempt Answers'

    def __str__(self):
        return f"{self.attempt.student.username} - Q{self.question.order}"

    def save(self, *args, **kwargs):
        """Auto-evaluate answer based on question type."""
        self._evaluate_answer()
        super().save(*args, **kwargs)

    def _evaluate_answer(self):
        """
        Evaluate the answer based on question type.
        For MCQ/True False: Compare with correct choice
        For Short Answer: Manual review required (is_correct set to False by default)
        """
        if self.question.is_mcq or self.question.is_true_false:
            # Auto-evaluate choice-based questions
            if self.chosen_choice:
                self.is_correct = self.chosen_choice.is_correct
                self.is_valid = True
            else:
                self.is_valid = False
        
        elif self.question.is_short_answer:
            # Short answers require manual evaluation
            # is_correct must be set manually by admin
            self.is_valid = bool(self.student_answer.strip())

    def get_feedback(self):
        """Get feedback for this answer (if available)."""
        return {
            'question_text': self.question.text,
            'explanation': self.question.explanation,
            'is_correct': self.is_correct,
            'student_answer': self.student_answer,
        }

