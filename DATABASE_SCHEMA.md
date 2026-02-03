# Database Schema Summary

## Tables Created

### 1. accounts_user (Extended User Table)
```sql
ALTER TABLE accounts_user ADD COLUMN id UUID PRIMARY KEY DEFAULT gen_random_uuid();
ALTER TABLE accounts_user ADD COLUMN role VARCHAR(10) DEFAULT 'student';
ALTER TABLE accounts_user ADD COLUMN is_active BOOLEAN DEFAULT TRUE;
ALTER TABLE accounts_user ADD COLUMN created_at TIMESTAMP AUTO_SET;
ALTER TABLE accounts_user ADD COLUMN updated_at TIMESTAMP AUTO_UPDATE;
```

### 2. quiz_quiz
```sql
CREATE TABLE quiz_quiz (
    id UUID PRIMARY KEY,
    title VARCHAR(255) UNIQUE NOT NULL,
    description TEXT,
    created_by_id UUID NOT NULL REFERENCES accounts_user(id) ON DELETE PROTECT,
    status VARCHAR(20) DEFAULT 'draft',
    duration_minutes INTEGER DEFAULT 0,
    passing_score INTEGER DEFAULT 50 CHECK (passing_score BETWEEN 0 AND 100),
    show_results_immediately BOOLEAN DEFAULT TRUE,
    show_correct_answers BOOLEAN DEFAULT TRUE,
    attempts_allowed INTEGER DEFAULT 0,
    shuffle_questions BOOLEAN DEFAULT FALSE,
    shuffle_choices BOOLEAN DEFAULT FALSE,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP AUTO_SET,
    updated_at TIMESTAMP AUTO_UPDATE,
    published_at TIMESTAMP NULL
);

CREATE INDEX idx_quiz_created_by_status ON quiz_quiz(created_by_id, status);
CREATE INDEX idx_quiz_status ON quiz_quiz(status);
CREATE INDEX idx_quiz_is_active ON quiz_quiz(is_active);
```

### 3. quiz_question
```sql
CREATE TABLE quiz_question (
    id UUID PRIMARY KEY,
    quiz_id UUID NOT NULL REFERENCES quiz_quiz(id) ON DELETE CASCADE,
    type VARCHAR(20) DEFAULT 'mcq',
    text TEXT NOT NULL,
    explanation TEXT,
    order INTEGER NOT NULL,
    points INTEGER DEFAULT 1 CHECK (points BETWEEN 0 AND 1000),
    is_required BOOLEAN DEFAULT TRUE,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP AUTO_SET,
    updated_at TIMESTAMP AUTO_UPDATE,
    UNIQUE(quiz_id, order)
);

CREATE INDEX idx_question_quiz_active ON quiz_question(quiz_id, is_active);
```

### 4. quiz_questionchoice
```sql
CREATE TABLE quiz_questionchoice (
    id UUID PRIMARY KEY,
    question_id UUID NOT NULL REFERENCES quiz_question(id) ON DELETE CASCADE,
    text VARCHAR(500) NOT NULL,
    is_correct BOOLEAN DEFAULT FALSE,
    order INTEGER NOT NULL,
    created_at TIMESTAMP AUTO_SET,
    UNIQUE(question_id, order)
);

CREATE INDEX idx_questionchoice_is_correct ON quiz_questionchoice(question_id, is_correct);
```

### 5. attempts_quizattempt
```sql
CREATE TABLE attempts_quizattempt (
    id UUID PRIMARY KEY,
    quiz_id UUID NOT NULL REFERENCES quiz_quiz(id) ON DELETE PROTECT,
    student_id UUID NOT NULL REFERENCES accounts_user(id) ON DELETE CASCADE,
    started_at TIMESTAMP AUTO_SET,
    submitted_at TIMESTAMP NULL,
    duration_seconds INTEGER DEFAULT 0,
    is_completed BOOLEAN DEFAULT FALSE,
    is_passed BOOLEAN DEFAULT FALSE,
    score_obtained INTEGER DEFAULT 0,
    total_points INTEGER DEFAULT 0,
    score_percentage INTEGER DEFAULT 0 CHECK (score_percentage BETWEEN 0 AND 100),
    UNIQUE(quiz_id, student_id, started_at)
);

CREATE INDEX idx_attempt_student_quiz ON attempts_quizattempt(student_id, quiz_id);
CREATE INDEX idx_attempt_is_completed ON attempts_quizattempt(is_completed);
CREATE INDEX idx_attempt_is_passed ON attempts_quizattempt(is_passed);
```

### 6. attempts_attemptanswer
```sql
CREATE TABLE attempts_attemptanswer (
    id UUID PRIMARY KEY,
    attempt_id UUID NOT NULL REFERENCES attempts_quizattempt(id) ON DELETE CASCADE,
    question_id UUID NOT NULL REFERENCES quiz_question(id) ON DELETE PROTECT,
    chosen_choice_id UUID NULL REFERENCES quiz_questionchoice(id) ON DELETE SET NULL,
    student_answer TEXT,
    is_correct BOOLEAN DEFAULT FALSE,
    is_valid BOOLEAN DEFAULT TRUE,
    answered_at TIMESTAMP AUTO_UPDATE,
    UNIQUE(attempt_id, question_id)
);

CREATE INDEX idx_answer_attempt_correct ON attempts_attemptanswer(attempt_id, is_correct);
CREATE INDEX idx_answer_question ON attempts_attemptanswer(question_id);
```

## Relationships Diagram

```
┌─────────────────┐
│ accounts_user   │
│ (id, username)  │
└────────┬────────┘
         │
         ├─────────────────────────┐
         │ (1-to-Many)             │
         │ creates                 │ studies
         ↓                         ↓
    ┌────────────┐         ┌──────────────────┐
    │ quiz_quiz  │         │ quiz_attempt     │
    │ (id, title)│         │ (id, score...)   │
    └─────┬──────┘         └────────┬─────────┘
          │                         │
          │ (1-to-Many)     (1-to-Many)
          ↓                         │
    ┌─────────────┐                │
    │ quiz_        │                │
    │ question    │────────────────→│
    │ (id, text)  │                │
    └──────┬──────┘                │
           │                       │
           │ (1-to-Many)   (1-to-Many)
           ↓                       ↓
    ┌──────────────┐      ┌──────────────────┐
    │ quiz_        │      │ attempts_        │
    │ questionchoice│     │ attemptanswer    │
    │ (id, text)   │      │ (student answer) │
    └──────────────┘      └──────────────────┘
```

## Key Constraints

1. **Referential Integrity**
   - Quiz → User (created_by): PROTECT (can't delete user with quizzes)
   - Question → Quiz: CASCADE (delete quiz = delete questions)
   - QuestionChoice → Question: CASCADE (delete question = delete choices)
   - QuizAttempt → Quiz: PROTECT (preserve attempt history)
   - QuizAttempt → User: CASCADE (delete student = delete attempts)
   - AttemptAnswer → QuizAttempt: CASCADE
   - AttemptAnswer → Question: PROTECT (preserve answer history)
   - AttemptAnswer → QuestionChoice: SET_NULL (choice can be deleted)

2. **Unique Constraints**
   - Quiz.title (globally unique)
   - Question (quiz_id, order) - one question per order
   - QuestionChoice (question_id, order) - one choice per order
   - QuizAttempt (quiz_id, student_id, started_at) - allows multiple attempts

3. **Check Constraints**
   - Quiz.passing_score: 0-100
   - Question.points: 0-1000
   - QuizAttempt.score_percentage: 0-100
   - Question.duration_minutes: ≥ 0

4. **Indexes**
   - Query optimization for common filters:
     - Quiz: (created_by, status), (status), (is_active)
     - Question: (quiz_id, is_active)
     - QuestionChoice: (question_id, is_correct)
     - QuizAttempt: (student_id, quiz_id), (is_completed), (is_passed)
     - AttemptAnswer: (attempt_id, is_correct), (question_id)

## Migration Steps

```bash
# Create initial migrations
python manage.py makemigrations accounts
python manage.py makemigrations quiz
python manage.py makemigrations attempts

# Apply migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Access admin
# http://localhost:8000/admin
```

## Performance Notes

1. **Scalable to 10k+ users**
   - UUID primary keys avoid collision risks
   - Proper indexing on foreign keys and filters
   - Soft deletes (is_active) instead of hard deletes

2. **Query Optimization**
   - Select_related for foreign keys
   - Prefetch_related for reverse relations
   - Aggregate queries for counts and sums

3. **Database Ready for PostgreSQL**
   - All constraints are PostgreSQL-compatible
   - UUID type natively supported
   - Time zone aware timestamps (USE_TZ = True)

## Admin Interface Features

- Custom admin panels for all models
- Inline editing of related objects
- Color-coded status badges
- Search and filter capabilities
- Read-only audit fields
- Rich field displays (truncated text, score formatting)
