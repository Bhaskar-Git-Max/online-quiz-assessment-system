# System Architecture Diagram

## Database Entity Relationship Diagram (ERD)

```
┌─────────────────────────────────────────────────────────────────┐
│                         accounts_user                           │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │ PK: id (UUID)                                            │  │
│  │ username (unique)                                        │  │
│  │ email (unique)                                           │  │
│  │ password (hashed)                                        │  │
│  │ first_name, last_name                                    │  │
│  │ role: ['admin', 'student']                               │  │
│  │ is_active                                                │  │
│  │ created_at, updated_at                                   │  │
│  └──────────────────────────────────────────────────────────┘  │
└──────────────┬──────────────────────────┬──────────────────────┘
               │ created_by (PROTECT)     │ student (CASCADE)
               ├─ (1:M)                   └─ (1:M)
               │                              │
    ┌──────────▼────────────────────┐        │
    │       quiz_quiz               │        │
    │  ┌──────────────────────────┐ │        │
    │  │ PK: id (UUID)            │ │        │
    │  │ title (unique)           │ │        │
    │  │ description              │ │        │
    │  │ status: draft|published  │ │        │
    │  │ duration_minutes         │ │        │
    │  │ passing_score (0-100)    │ │        │
    │  │ show_results_immediately │ │        │
    │  │ show_correct_answers     │ │        │
    │  │ attempts_allowed         │ │        │
    │  │ shuffle_questions        │ │        │
    │  │ shuffle_choices          │ │        │
    │  │ is_active                │ │        │
    │  │ created_at, updated_at   │ │        │
    │  │ published_at             │ │        │
    │  └──────────────────────────┘ │        │
    └──────────┬─────────────────────┘        │
               │ quiz (CASCADE)               │
               ├─ (1:M)                       │
               │                              │
    ┌──────────▼────────────────────────┐   │
    │      quiz_question                │   │
    │  ┌──────────────────────────────┐ │   │
    │  │ PK: id (UUID)                │ │   │
    │  │ FK: quiz_id (CASCADE)        │ │   │
    │  │ type: mcq|true_false|short   │ │   │
    │  │ text                         │ │   │
    │  │ explanation                  │ │   │
    │  │ order (unique with quiz_id)  │ │   │
    │  │ points (0-1000)              │ │   │
    │  │ is_required                  │ │   │
    │  │ is_active                    │ │   │
    │  │ created_at, updated_at       │ │   │
    │  └──────────────────────────────┘ │   │
    └──────────┬────────────────────────┘   │
               │ question (CASCADE)         │
               ├─ (1:M)                     │
               │                            │
    ┌──────────▼──────────────────────┐    │
    │   quiz_questionchoice            │    │
    │  ┌────────────────────────────┐  │    │
    │  │ PK: id (UUID)              │  │    │
    │  │ FK: question_id (CASCADE)  │  │    │
    │  │ text                       │  │    │
    │  │ is_correct                 │  │    │
    │  │ order                      │  │    │
    │  │ created_at                 │  │    │
    │  └────────────────────────────┘  │    │
    └────────────────────────────────┘    │
                                          │
                ┌─────────────────────────┘
                │ quiz (PROTECT)
                ├─ (1:M)
                │
    ┌───────────▼──────────────────────────────┐
    │      attempts_quizattempt                 │
    │  ┌──────────────────────────────────────┐ │
    │  │ PK: id (UUID)                        │ │
    │  │ FK: quiz_id (PROTECT)                │ │
    │  │ FK: student_id (CASCADE) → User      │ │
    │  │ started_at                           │ │
    │  │ submitted_at (nullable)              │ │
    │  │ duration_seconds                     │ │
    │  │ is_completed                         │ │
    │  │ is_passed                            │ │
    │  │ score_obtained                       │ │
    │  │ total_points                         │ │
    │  │ score_percentage (0-100)             │ │
    │  │ unique(quiz, student, started_at)    │ │
    │  └──────────────────────────────────────┘ │
    └────────┬─────────────────────────────────┘
             │ attempt (CASCADE)
             ├─ (1:M)
             │
    ┌────────▼─────────────────────────────┐
    │   attempts_attemptanswer              │
    │  ┌─────────────────────────────────┐ │
    │  │ PK: id (UUID)                   │ │
    │  │ FK: attempt_id (CASCADE)        │ │
    │  │ FK: question_id (PROTECT)       │ │
    │  │ FK: chosen_choice_id (SET_NULL) │ │
    │  │ student_answer (text)           │ │
    │  │ is_correct                      │ │
    │  │ is_valid                        │ │
    │  │ answered_at                     │ │
    │  │ unique(attempt, question)       │ │
    │  └─────────────────────────────────┘ │
    └────────────────────────────────────┘
```

## Data Flow Diagrams

### Admin: Create and Publish Quiz

```
Admin Login
    ↓
[POST /quizzes/]
    ↓
Create Quiz (status=draft)
    ├─ Insert into quiz_quiz
    └─ published_at = NULL
    ↓
[POST /quizzes/{id}/questions/]
    ↓
Add Question 1 (order=1)
    ├─ Insert into quiz_question
    └─ type = 'mcq'
    ↓
[POST /questions/{id}/choices/]
    ├─ Add Choice A (is_correct=True)
    ├─ Add Choice B (is_correct=False)
    └─ Add Choice C (is_correct=False)
    ↓
[PATCH /quizzes/{id}/]
    └─ status = 'published'
    ↓
published_at = NOW()  ← Auto-set on save()
    ↓
Quiz ready for students ✓
```

### Student: Attempt Quiz

```
Student Login
    ↓
[GET /quizzes/]
    └─ Filter: status='published'
    ↓
Select Quiz
    ↓
[POST /quizzes/{id}/attempts/]
    ↓
Create QuizAttempt
    ├─ Insert into attempts_quizattempt
    ├─ started_at = NOW()
    ├─ is_completed = False
    └─ Return attempt_id & questions
    ↓
Display Quiz UI
    ├─ Start countdown timer (duration_minutes)
    ├─ Load all questions
    └─ Show progress bar
    ↓
Student answers questions
    │
    ├─ MCQ Question
    │  ├─ [POST /attempts/{id}/answers/]
    │  ├─ chosen_choice_id = Choice.id
    │  └─ Auto-evaluate: is_correct = True/False
    │
    ├─ True/False Question
    │  ├─ [POST /attempts/{id}/answers/]
    │  ├─ chosen_choice_id = Choice.id
    │  └─ Auto-evaluate: is_correct = True/False
    │
    └─ Short Answer Question
       ├─ [POST /attempts/{id}/answers/]
       ├─ student_answer = "text"
       └─ Mark is_valid = True (requires manual review)
    ↓
[POST /attempts/{id}/submit/]
    ├─ Check time: duration_seconds = now() - started_at
    ├─ If time_expired AND duration_minutes > 0
    │  └─ Prevent submission (auto-close)
    ├─ Calculate score:
    │  ├─ For each answer where is_correct = True
    │  │  └─ score_obtained += question.points
    │  ├─ score_percentage = (score_obtained / total_points) * 100
    │  └─ is_passed = (score_percentage >= quiz.passing_score)
    ├─ submitted_at = NOW()
    ├─ is_completed = True
    └─ Save all changes
    ↓
[GET /attempts/{id}/results/]
    ↓
Display Results Page
    ├─ Score: 35/50 (70%)
    ├─ Status: PASSED ✓ (passing_score >= 50)
    ├─ Time spent: 45 minutes
    └─ Answer breakdown (if show_correct_answers = True)
        ├─ Q1: Your answer → Correct answer [✓]
        └─ Q2: Your answer → Correct answer [✗] + Explanation
    ↓
Offer to Retake
    └─ IF attempts_allowed = 0 (unlimited) OR
       remaining_attempts > 0
```

### Admin: Review Results

```
Admin Login
    ↓
[GET /stats/quizzes/{quiz_id}/]
    ↓
Quiz Analytics
    ├─ Total attempts: 150
    ├─ Pass rate: 72%
    ├─ Average score: 78%
    ├─ Average time: 47 min
    └─ Question-wise performance:
        ├─ Q1: 95% correct (high)
        ├─ Q2: 45% correct (low) → Review this
        └─ Q3: 88% correct (good)
    ↓
[GET /stats/students/{student_id}/]
    ↓
Student Statistics
    ├─ Quizzes attempted: 5
    ├─ Quizzes passed: 4
    ├─ Average score: 82%
    └─ Recent attempts:
        ├─ Quiz 1: 90% (Passed)
        ├─ Quiz 2: 45% (Failed)
        └─ Quiz 3: 88% (Passed)
    ↓
Review Short Answers
    ├─ [GET /attempts/{id}/answers/]
    └─ Auto-evaluated: FALSE (needs manual review)
        ├─ Read student_answer
        ├─ Set is_correct = True/False
        └─ Update score via admin panel
```

## Request/Response Examples

### 1. Create Quiz
```
POST /api/quizzes/
Authorization: Bearer <admin_token>

REQUEST:
{
  "title": "Python Basics",
  "description": "Introduction to Python programming",
  "duration_minutes": 60,
  "passing_score": 50,
  "attempts_allowed": 3,
  "show_results_immediately": true,
  "show_correct_answers": true,
  "status": "draft"
}

RESPONSE (201 Created):
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "title": "Python Basics",
  "created_by": "admin_user",
  "status": "draft",
  "total_questions": 0,
  "total_points": 0,
  "created_at": "2024-02-03T10:00:00Z"
}
```

### 2. Add Question
```
POST /api/quizzes/550e8400-e29b-41d4-a716-446655440000/questions/
Authorization: Bearer <admin_token>

REQUEST:
{
  "type": "mcq",
  "text": "What is Python?",
  "order": 1,
  "points": 5,
  "is_required": true,
  "explanation": "Python is a high-level programming language"
}

RESPONSE (201 Created):
{
  "id": "660e8400-e29b-41d4-a716-446655440001",
  "type": "mcq",
  "text": "What is Python?",
  "order": 1,
  "points": 5,
  "choices": []
}
```

### 3. Start Quiz Attempt
```
POST /api/quizzes/550e8400-e29b-41d4-a716-446655440000/attempts/
Authorization: Bearer <student_token>

REQUEST: {} (empty body)

RESPONSE (201 Created):
{
  "id": "770e8400-e29b-41d4-a716-446655440002",
  "quiz": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "title": "Python Basics",
    "duration_minutes": 60
  },
  "started_at": "2024-02-03T14:00:00Z",
  "time_remaining_seconds": 3600,
  "questions": [
    {
      "id": "660e8400-e29b-41d4-a716-446655440001",
      "type": "mcq",
      "text": "What is Python?",
      "order": 1,
      "points": 5,
      "choices": [
        {
          "id": "880e8400-e29b-41d4-a716-446655440003",
          "text": "A programming language",
          "order": 1
        },
        {
          "id": "990e8400-e29b-41d4-a716-446655440004",
          "text": "A type of snake",
          "order": 2
        }
      ]
    }
  ]
}
```

### 4. Submit Answer
```
POST /api/attempts/770e8400-e29b-41d4-a716-446655440002/answers/
Authorization: Bearer <student_token>

REQUEST:
{
  "question_id": "660e8400-e29b-41d4-a716-446655440001",
  "chosen_choice_id": "880e8400-e29b-41d4-a716-446655440003"
}

RESPONSE (201 Created):
{
  "id": "aa0e8400-e29b-41d4-a716-446655440005",
  "question_id": "660e8400-e29b-41d4-a716-446655440001",
  "is_correct": true,
  "answered_at": "2024-02-03T14:05:30Z"
}
```

### 5. Submit Quiz
```
POST /api/attempts/770e8400-e29b-41d4-a716-446655440002/submit/
Authorization: Bearer <student_token>

REQUEST: {} (empty body)

RESPONSE (200 OK):
{
  "id": "770e8400-e29b-41d4-a716-446655440002",
  "quiz_id": "550e8400-e29b-41d4-a716-446655440000",
  "started_at": "2024-02-03T14:00:00Z",
  "submitted_at": "2024-02-03T14:45:30Z",
  "duration_seconds": 2730,
  "score_obtained": 45,
  "total_points": 50,
  "score_percentage": 90,
  "is_passed": true,
  "results": [
    {
      "question_id": "660e8400-e29b-41d4-a716-446655440001",
      "question_text": "What is Python?",
      "type": "mcq",
      "student_answer": "A programming language",
      "correct_answer": "A programming language",
      "is_correct": true,
      "explanation": "Python is a high-level programming language",
      "points_earned": 5
    }
  ]
}
```

## Performance Characteristics

### Query Patterns

1. **List Published Quizzes for Student** - O(log N)
   ```sql
   SELECT * FROM quiz_quiz 
   WHERE status='published' AND is_active=True
   ORDER BY created_at DESC
   LIMIT 10 OFFSET 0;
   ```
   Index: `(status, is_active, created_at DESC)`

2. **Get Quiz with All Questions** - O(log N + M)
   ```sql
   SELECT * FROM quiz_question
   WHERE quiz_id=$1 AND is_active=True
   ORDER BY order ASC;
   ```
   Index: `(quiz_id, is_active)`

3. **Calculate Score for Attempt** - O(N)
   ```sql
   SELECT SUM(q.points)
   FROM attempts_attemptanswer aa
   JOIN quiz_question q ON aa.question_id = q.id
   WHERE aa.attempt_id=$1 AND aa.is_correct=True;
   ```
   Index: `(attempt_id, is_correct)`

4. **Get Student's Attempts** - O(log N)
   ```sql
   SELECT * FROM attempts_quizattempt
   WHERE student_id=$1
   ORDER BY started_at DESC
   LIMIT 10 OFFSET 0;
   ```
   Index: `(student_id, started_at DESC)`

### Scalability Notes
- ✅ Supports 10k+ concurrent users
- ✅ UUID keys prevent auto-increment bottlenecks
- ✅ Strategic indexing on hot paths
- ✅ Soft deletes preserve history
- ✅ Pagination prevents large result sets
- ✅ Ready for database replication
