# Database Models Design - Online Quiz & Assessment System

## Overview
Clean architecture with domain-separated apps. All models use UUID primary keys for scalability.

---

## 1. User Model (accounts.models.User)

**Purpose**: Extended Django User with role-based access control.

### Fields
| Field | Type | Description |
|-------|------|-------------|
| `id` | UUID | Primary key |
| `username` | CharField | Django built-in |
| `email` | EmailField | Django built-in |
| `password` | CharField | Django built-in (hashed) |
| `first_name` | CharField | Django built-in |
| `last_name` | CharField | Django built-in |
| `role` | CharField | 'admin' or 'student' (default: 'student') |
| `is_active` | Boolean | Account status (default: True) |
| `created_at` | DateTime | Auto-set on creation |
| `updated_at` | DateTime | Auto-updated on save |

### Key Methods
- `is_admin`: Property to check if user is admin
- `is_student`: Property to check if user is student

### Relationships
- **One-to-Many**: User → Quiz (user creates quizzes)
- **One-to-Many**: User → QuizAttempt (student attempts quizzes)

---

## 2. Quiz Model (quiz.models.Quiz)

**Purpose**: Represents a quiz/assessment created by admins.

### Fields
| Field | Type | Description |
|-------|------|-------------|
| `id` | UUID | Primary key |
| `title` | CharField(255) | Quiz name (unique) |
| `description` | TextField | Detailed description |
| `created_by` | ForeignKey(User) | Admin who created quiz (PROTECT) |
| `status` | CharField | 'draft', 'published', or 'archived' |
| `duration_minutes` | Integer | Time limit (0 = unlimited) |
| `passing_score` | Integer | Percentage to pass (0-100, default: 50) |
| `show_results_immediately` | Boolean | Show results after submission (default: True) |
| `show_correct_answers` | Boolean | Reveal correct answers (default: True) |
| `attempts_allowed` | Integer | Attempts per student (0 = unlimited, default: 0) |
| `shuffle_questions` | Boolean | Randomize question order (default: False) |
| `shuffle_choices` | Boolean | Randomize MCQ choices (default: False) |
| `is_active` | Boolean | Soft delete flag (default: True) |
| `created_at` | DateTime | Auto-set on creation |
| `updated_at` | DateTime | Auto-updated on save |
| `published_at` | DateTime | When published (auto-set) |

### Key Properties
- `total_questions`: Count of active questions
- `total_points`: Sum of all question points
- `is_published`: Check if quiz is published

### Key Methods
- `save()`: Auto-set published_at when status → published

### Relationships
- **Many-to-One**: Quiz ← User (created_by)
- **One-to-Many**: Quiz → Question
- **One-to-Many**: Quiz → QuizAttempt

### Indexes
- `(created_by, status)`
- `(status)`
- `(is_active)`

---

## 3. Question Model (quiz.models.Question)

**Purpose**: Individual questions within a quiz.

### Fields
| Field | Type | Description |
|-------|------|-------------|
| `id` | UUID | Primary key |
| `quiz` | ForeignKey(Quiz) | Parent quiz (CASCADE) |
| `type` | CharField | 'mcq', 'true_false', or 'short_answer' |
| `text` | TextField | Question content |
| `explanation` | TextField | Shown after submission |
| `order` | PositiveInteger | Display order in quiz |
| `points` | Integer | Points for correct answer (0-1000, default: 1) |
| `is_required` | Boolean | Must be answered (default: True) |
| `is_active` | Boolean | Active flag (default: True) |
| `created_at` | DateTime | Auto-set on creation |
| `updated_at` | DateTime | Auto-updated on save |

### Key Properties
- `is_mcq`: Check if multiple choice
- `is_true_false`: Check if true/false
- `is_short_answer`: Check if short answer

### Relationships
- **Many-to-One**: Question ← Quiz
- **One-to-Many**: Question → QuestionChoice
- **One-to-Many**: Question → AttemptAnswer

### Constraints
- Unique: `(quiz, order)` - one question per order per quiz

### Indexes
- `(quiz, is_active)`

---

## 4. QuestionChoice Model (quiz.models.QuestionChoice)

**Purpose**: Answer options for MCQ and True/False questions.

### Fields
| Field | Type | Description |
|-------|------|-------------|
| `id` | UUID | Primary key |
| `question` | ForeignKey(Question) | Parent question (CASCADE) |
| `text` | CharField(500) | Choice text/label |
| `is_correct` | Boolean | Marks correct answer (default: False) |
| `order` | PositiveInteger | Display order |
| `created_at` | DateTime | Auto-set on creation |

### Key Methods
- `save()`: For True/False, ensures only one correct choice

### Relationships
- **Many-to-One**: QuestionChoice ← Question
- **One-to-Many**: QuestionChoice → AttemptAnswer

### Constraints
- Unique: `(question, order)` - one choice per order per question
- ForeignKey limited to MCQ/True-False questions only

### Indexes
- `(question, is_correct)`

---

## 5. QuizAttempt Model (attempts.models.QuizAttempt)

**Purpose**: Records student quiz attempts with timing and scoring.

### Fields
| Field | Type | Description |
|-------|------|-------------|
| `id` | UUID | Primary key |
| `quiz` | ForeignKey(Quiz) | Quiz being attempted (PROTECT) |
| `student` | ForeignKey(User) | Student attempting (CASCADE) |
| `started_at` | DateTime | Auto-set on creation |
| `submitted_at` | DateTime | When submitted (null until submitted) |
| `duration_seconds` | Integer | Actual time spent (default: 0) |
| `is_completed` | Boolean | Whether submitted (default: False) |
| `is_passed` | Boolean | Passed quiz (default: False) |
| `score_obtained` | Integer | Points earned (default: 0) |
| `total_points` | Integer | Total possible points (default: 0) |
| `score_percentage` | Integer | Percentage score 0-100 (default: 0) |

### Key Properties
- `is_time_expired`: Check if time limit exceeded
- `time_remaining_seconds`: Seconds left (or None)

### Key Methods
- `calculate_score()`: Compute score based on answers
- `submit()`: Mark as submitted and calculate final score
- `get_progress_percentage()`: % of questions answered

### Relationships
- **Many-to-One**: QuizAttempt ← Quiz
- **Many-to-One**: QuizAttempt ← User (student)
- **One-to-Many**: QuizAttempt → AttemptAnswer

### Constraints
- Unique: `(quiz, student, started_at)` - allows multiple attempts per student

### Indexes
- `(student, quiz)`
- `(is_completed)`
- `(is_passed)`

---

## 6. AttemptAnswer Model (attempts.models.AttemptAnswer)

**Purpose**: Records student's answers to individual questions.

### Fields
| Field | Type | Description |
|-------|------|-------------|
| `id` | UUID | Primary key |
| `attempt` | ForeignKey(QuizAttempt) | Parent attempt (CASCADE) |
| `question` | ForeignKey(Question) | Question being answered (PROTECT) |
| `student_answer` | TextField | Raw response text (blank for choice-based) |
| `chosen_choice` | ForeignKey(QuestionChoice) | Selected choice (SET_NULL) |
| `is_correct` | Boolean | Correct answer flag (default: False) |
| `is_valid` | Boolean | Properly answered (default: True) |
| `answered_at` | DateTime | Auto-updated on change |

### Key Methods
- `_evaluate_answer()`: Auto-evaluate based on question type
  - **MCQ/True-False**: Compare with correct choice
  - **Short Answer**: Mark as invalid if empty, requires manual review
- `get_feedback()`: Get feedback for this answer

### Relationships
- **Many-to-One**: AttemptAnswer ← QuizAttempt
- **Many-to-One**: AttemptAnswer ← Question
- **Many-to-One**: AttemptAnswer ← QuestionChoice

### Constraints
- Unique: `(attempt, question)` - one answer per question per attempt

### Indexes
- `(attempt, is_correct)`
- `(question)`

---

## Data Flow

### Quiz Creation (Admin)
```
Admin → creates → Quiz
     ├─ adds Questions (with order)
     │   ├─ MCQ: adds QuestionChoice options
     │   ├─ True/False: adds 2 QuestionChoice options
     │   └─ Short Answer: no choices needed
     └─ publishes Quiz
```

### Quiz Attempt (Student)
```
Student → starts → QuizAttempt
    └─ answers → AttemptAnswer (per question)
        ├─ MCQ: selects QuestionChoice
        ├─ True/False: selects one choice
        └─ Short Answer: types text response
    └─ submits → calculate score
        └─ mark as_passed if score_percentage ≥ quiz.passing_score
```

### Scoring Logic
```
For each AttemptAnswer in a QuizAttempt:
  if is_correct == True:
    score_obtained += question.points

score_percentage = (score_obtained / quiz.total_points) * 100
is_passed = score_percentage >= quiz.passing_score
```

---

## Validation Rules

### Quiz Model
- `title`: Unique across all quizzes
- `duration_minutes`: ≥ 0 (0 = unlimited)
- `passing_score`: 0-100
- `attempts_allowed`: ≥ 0 (0 = unlimited)

### Question Model
- `order`: Unique per quiz
- `points`: 0-1000
- Ordered by: quiz, order

### QuestionChoice Model
- `order`: Unique per question
- Only for MCQ/True-False questions
- For True-False: only ONE choice can be marked correct

### QuizAttempt Model
- `student.role` must be 'student'
- Time-bound by `quiz.duration_minutes`
- Cannot submit twice: `is_completed` prevents re-submission

### AttemptAnswer Model
- Unique: one answer per question per attempt
- Auto-evaluated for MCQ/True-False
- Short answers: requires manual admin review

---

## Design Patterns Used

1. **UUID Primary Keys**: Scalable to 10k+ users
2. **Role-Based Access**: Student vs Admin via User.role
3. **Soft Delete**: `is_active` flag for historical records
4. **Time Tracking**: `created_at`, `updated_at`, `submitted_at`
5. **Audit Trail**: Who created, when modified
6. **Auto-Evaluation**: Questions self-evaluate based on type
7. **Score Calculation**: Deferred until submission
8. **Time-Bound**: Duration tracking with expiration checks
9. **Extensible**: Question types and choice options easily added
10. **Referential Integrity**: CASCADE/PROTECT constraints

---

## Next Steps

1. ✅ Design Models (COMPLETE)
2. ⏳ Create Serializers (DRF)
3. ⏳ Create ViewSets & APIs
4. ⏳ Add JWT Authentication
5. ⏳ Write Tests
6. ⏳ Frontend Integration Docs
