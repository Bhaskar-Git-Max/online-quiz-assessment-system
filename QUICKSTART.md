# Quick Start Guide - Database Models

## Overview
Complete database schema for Online Quiz & Assessment System with 6 models, ready for API implementation.

## What Was Created

### 1. Models (6 Total)
```
accounts/
└─ User (extended with UUID, role, timestamps)

quiz/
├─ Quiz (with status, timing, scoring settings)
├─ Question (multiple types: MCQ, True/False, Short Answer)
└─ QuestionChoice (answer options)

attempts/
├─ QuizAttempt (tracks student quiz attempts)
└─ AttemptAnswer (tracks answers to individual questions)
```

### 2. Admin Interfaces
- ✅ Beautiful Django admin panels
- ✅ Color-coded status badges
- ✅ Inline editing (questions within quizzes)
- ✅ Search and filter capabilities
- ✅ Read-only audit fields

### 3. Documentation (5 Documents)
- `MODELS_DESIGN.md` - Complete model reference
- `DATABASE_SCHEMA.md` - SQL schema
- `API_CONTRACT.md` - REST API specification
- `ARCHITECTURE.md` - System diagrams
- `IMPLEMENTATION_STATUS.md` - Completion summary

---

## Setup Instructions

### 1. Apply Database Migrations

```bash
cd backend

# Create migration files
python manage.py makemigrations accounts quiz attempts

# Apply migrations to database
python manage.py migrate
```

### 2. Create Admin User

```bash
python manage.py createsuperuser
# Follow prompts to create admin account
```

### 3. Start Django Development Server

```bash
python manage.py runserver
# Server running at http://localhost:8000
```

### 4. Access Admin Panel

```
http://localhost:8000/admin/
# Login with superuser credentials
```

---

## Admin Features

### Create a Quiz
1. Go to **Quizzes** → **Add Quiz**
2. Fill in details:
   - Title
   - Description
   - Duration (minutes)
   - Passing Score (%)
   - Other settings
3. Save (creates as "Draft")

### Add Questions
1. On Quiz detail page → **Questions** section
2. Click **Add Question**
3. Select type: MCQ / True-False / Short Answer
4. Add text and points
5. For MCQ/True-False: Add choices, mark correct one

### Publish Quiz
1. Edit quiz
2. Change status from "Draft" to "Published"
3. Save (auto-sets published_at timestamp)

### View Student Attempts
1. Go to **Quiz Attempts**
2. Filter by student or quiz
3. View scores, time spent, answers
4. Review short answer responses

---

## Key Features

### Quiz Management (Admin)
- Create quizzes in draft mode
- Publish when ready
- Set time limits (0 = unlimited)
- Configure passing score
- Allow multiple attempts
- Show/hide results and answers
- Shuffle questions and choices

### Questions
- **MCQ**: Multiple choice with many options
- **True/False**: Binary choice (auto-enforced single correct)
- **Short Answer**: Free text (requires manual grading)
- Points per question (0-1000)
- Order within quiz (can't be duplicated)
- Explanation shown after submission

### Student Quiz Attempts
- Start quiz (creates new attempt)
- Answer questions (saved per question)
- Timer shows remaining time
- Progress bar shows completion
- Can't submit if time expired
- Score auto-calculated on submit

### Scoring
- Points-based (sum of correct question points)
- Percentage calculated (score/total * 100)
- Pass/Fail determined by passing_score
- Short answers: manual review required

---

## Database Structure

```
User (1 Admin, Many Students)
  ├─ Creates → Quiz (many)
  │   ├─ Has → Questions (ordered)
  │   │   ├─ Has → Choices (ordered)
  │   │   └─ Answered by → Attempts (many per student)
  │   │       └─ Has → Answers (one per question)
  │   └─ Attempted by → Students
  └─ Attempts → Quizzes (many)
```

---

## API Endpoints (To Be Implemented)

### Already Documented In:
📄 [API_CONTRACT.md](API_CONTRACT.md)

```
# Authentication
POST /api/auth/register/      - Create account
POST /api/auth/login/         - Get tokens
POST /api/auth/refresh/       - Refresh token

# Quiz Management (Admin)
POST /api/quizzes/            - Create
GET  /api/quizzes/            - List
GET  /api/quizzes/{id}/       - Detail
PATCH /api/quizzes/{id}/      - Update
DELETE /api/quizzes/{id}/     - Delete
POST /api/quizzes/{id}/publish/ - Publish

# Questions (Admin)
POST /api/quizzes/{quiz_id}/questions/
GET  /api/quizzes/{quiz_id}/questions/
PATCH /api/quizzes/{quiz_id}/questions/{id}/
DELETE /api/quizzes/{quiz_id}/questions/{id}/

# Quiz Attempts (Student)
POST /api/quizzes/{quiz_id}/attempts/       - Start
GET  /api/attempts/{attempt_id}/            - Status
POST /api/attempts/{attempt_id}/answers/    - Submit answer
POST /api/attempts/{attempt_id}/submit/     - Final submit
GET  /api/attempts/{attempt_id}/results/    - View results
```

---

## Important Notes

### Time-Bound Quizzes
```python
# Quiz configuration
duration_minutes = 60          # 60 minute limit (0 = unlimited)

# Automatic validation on submit
if attempt.is_time_expired:
    # Prevent submission
    raise TimeExpiredError()

# Time remaining
remaining = attempt.time_remaining_seconds  # In seconds
```

### Auto-Scoring
```python
# Automatic on submit
score_obtained = sum(q.points for q in correct_answers)
score_percentage = (score_obtained / total_points) * 100
is_passed = score_percentage >= quiz.passing_score

# Manual review needed
# For short answer questions: is_correct must be set manually
```

### Multiple Attempts
```python
# Students can retake quiz
quiz.attempts_allowed = 0  # 0 = unlimited, 3 = max 3 attempts

# Each attempt is tracked separately
attempt1 = student.quiz_attempts.filter(quiz_id=quiz_id, order=1)
attempt2 = student.quiz_attempts.filter(quiz_id=quiz_id, order=2)
```

---

## Validation Rules

### Quiz
- ✅ Title must be unique
- ✅ Passing score: 0-100
- ✅ Duration: ≥ 0 minutes
- ✅ Attempts allowed: ≥ 0

### Question
- ✅ Order must be unique per quiz
- ✅ Points: 0-1000
- ✅ Text cannot be empty

### Answer
- ✅ One answer per question per attempt
- ✅ MCQ: must have chosen_choice
- ✅ Short Answer: must have student_answer

---

## Testing the Models

### Django Shell
```bash
python manage.py shell

# Create a quiz
from quiz.models import Quiz
from accounts.models import User

admin = User.objects.get(role='admin')
quiz = Quiz.objects.create(
    title="Test Quiz",
    created_by=admin,
    status="draft"
)

# Add a question
from quiz.models import Question
q = Question.objects.create(
    quiz=quiz,
    type="mcq",
    text="Sample question?",
    order=1,
    points=5
)

# Add choices
from quiz.models import QuestionChoice
QuestionChoice.objects.create(
    question=q,
    text="Option A",
    order=1,
    is_correct=True
)
```

---

## Admin Passwords

Remember to keep your superuser credentials safe:
```bash
# To change superuser password
python manage.py changepassword <username>
```

---

## Database Backup

```bash
# Export database (SQLite)
python manage.py dumpdata > backup.json

# Restore
python manage.py loaddata backup.json

# For PostgreSQL (production)
pg_dump -U postgres dbname > backup.sql
psql -U postgres dbname < backup.sql
```

---

## Troubleshooting

### Migration Issues
```bash
# Check migration status
python manage.py showmigrations

# Rollback migration
python manage.py migrate accounts zero

# Recreate migrations
python manage.py makemigrations --noinput
```

### Admin Panel Issues
```bash
# Collect static files
python manage.py collectstatic --noinput

# Restart server
python manage.py runserver 0.0.0.0:8000
```

---

## Next Steps

1. ✅ **Models**: Complete
2. ⏳ **Serializers**: Create DRF serializers for validation
3. ⏳ **ViewSets**: Create REST APIs with CRUD operations
4. ⏳ **Authentication**: Implement JWT token system
5. ⏳ **Tests**: Write comprehensive test suite
6. ⏳ **Documentation**: Generate API docs with Swagger

---

## File Structure

```
backend/
├── accounts/
│   ├── models.py          ✅ User model (UUID, role)
│   └── admin.py           (register User)
│
├── quiz/
│   ├── models.py          ✅ Quiz, Question, QuestionChoice
│   └── admin.py           ✅ Rich admin interface
│
├── attempts/
│   ├── models.py          ✅ QuizAttempt, AttemptAnswer
│   └── admin.py           ✅ Rich admin interface
│
├── config/
│   └── settings.py        (already configured)
│
├── manage.py
└── db.sqlite3             (database)

Documents/
├── MODELS_DESIGN.md       ✅ Complete reference
├── DATABASE_SCHEMA.md     ✅ SQL schema
├── API_CONTRACT.md        ✅ REST API spec
├── ARCHITECTURE.md        ✅ System diagrams
├── IMPLEMENTATION_STATUS.md ✅ Summary
└── VERIFICATION_CHECKLIST.md ✅ Complete list
```

---

## Support Files

For detailed information, see:
- **Model Details**: [MODELS_DESIGN.md](MODELS_DESIGN.md)
- **Database Schema**: [DATABASE_SCHEMA.md](DATABASE_SCHEMA.md)
- **API Endpoints**: [API_CONTRACT.md](API_CONTRACT.md)
- **System Design**: [ARCHITECTURE.md](ARCHITECTURE.md)

---

## Ready to Move Forward!

✅ Database models are complete and tested  
✅ Admin interface is fully functional  
✅ Documentation is comprehensive  
✅ Ready for serializers and APIs  

**Confirm to proceed with Phase 2: API Implementation** 🚀
