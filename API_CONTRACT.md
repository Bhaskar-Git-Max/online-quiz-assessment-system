# API & Frontend Contract Overview

## Base URL
```
http://localhost:8000/api/
```

## Authentication
- **Type**: JWT Token-based
- **Header**: `Authorization: Bearer <access_token>`
- **Endpoints**:
  - `POST /auth/register/` - Create account
  - `POST /auth/login/` - Get tokens
  - `POST /auth/refresh/` - Refresh token
  - `POST /auth/logout/` - Logout

## Core API Endpoints (To Be Created)

### 1. Quiz Management (Admin Only)

#### Create Quiz
```
POST /quizzes/
{
  "title": "Python Basics",
  "description": "Learn Python fundamentals",
  "duration_minutes": 60,
  "passing_score": 50,
  "show_results_immediately": true,
  "show_correct_answers": true,
  "attempts_allowed": 3,
  "shuffle_questions": false,
  "shuffle_choices": true,
  "status": "draft"
}
```

#### List Quizzes (Admin: All, Student: Published only)
```
GET /quizzes/?status=published&page=1&page_size=10
```

#### Get Quiz Details
```
GET /quizzes/{quiz_id}/
```

#### Update Quiz (Admin Only)
```
PATCH /quizzes/{quiz_id}/
```

#### Delete Quiz (Admin Only)
```
DELETE /quizzes/{quiz_id}/
```

#### Publish Quiz (Admin Only)
```
POST /quizzes/{quiz_id}/publish/
```

---

### 2. Question Management (Admin Only)

#### Create Question
```
POST /quizzes/{quiz_id}/questions/
{
  "type": "mcq",  # or "true_false", "short_answer"
  "text": "What is Python?",
  "explanation": "Python is a programming language",
  "order": 1,
  "points": 5,
  "is_required": true
}
```

#### List Questions
```
GET /quizzes/{quiz_id}/questions/
```

#### Get Question Details
```
GET /quizzes/{quiz_id}/questions/{question_id}/
```

#### Update Question
```
PATCH /quizzes/{quiz_id}/questions/{question_id}/
```

#### Delete Question
```
DELETE /quizzes/{quiz_id}/questions/{question_id}/
```

---

### 3. Question Choices (Admin Only)

#### Create Choice (for MCQ/True-False)
```
POST /questions/{question_id}/choices/
{
  "text": "A programming language",
  "is_correct": true,
  "order": 1
}
```

#### List Choices
```
GET /questions/{question_id}/choices/
```

#### Update Choice
```
PATCH /questions/{question_id}/choices/{choice_id}/
```

#### Delete Choice
```
DELETE /questions/{question_id}/choices/{choice_id}/
```

---

### 4. Quiz Attempts (Student)

#### Start Quiz Attempt
```
POST /quizzes/{quiz_id}/attempts/
{
  # No body needed, creates new attempt
}

Response:
{
  "id": "uuid",
  "quiz_id": "uuid",
  "started_at": "2024-02-03T10:30:00Z",
  "duration_remaining_seconds": 3600,
  "questions": [
    {
      "id": "uuid",
      "type": "mcq",
      "text": "What is Python?",
      "order": 1,
      "points": 5,
      "choices": [
        {"id": "uuid", "text": "A programming language", "order": 1},
        {"id": "uuid", "text": "A snake", "order": 2}
      ]
    }
  ]
}
```

#### Get Attempt Status (In Progress)
```
GET /attempts/{attempt_id}/
```

#### Submit Answer to Question
```
POST /attempts/{attempt_id}/answers/
{
  "question_id": "uuid",
  "chosen_choice_id": "uuid",  # For MCQ/True-False
  "student_answer": "text"      # For Short Answer
}

Response:
{
  "id": "uuid",
  "question_id": "uuid",
  "answered_at": "2024-02-03T10:35:00Z"
}
```

#### Get Attempt Progress
```
GET /attempts/{attempt_id}/progress/

Response:
{
  "total_questions": 10,
  "answered_questions": 7,
  "progress_percentage": 70,
  "time_remaining_seconds": 1800
}
```

#### Submit Attempt (Final)
```
POST /attempts/{attempt_id}/submit/

Response:
{
  "id": "uuid",
  "quiz_id": "uuid",
  "submitted_at": "2024-02-03T10:55:00Z",
  "score_obtained": 40,
  "total_points": 50,
  "score_percentage": 80,
  "is_passed": true,
  "passed_at": "2024-02-03T10:55:00Z",
  "results": [
    {
      "question_id": "uuid",
      "question_text": "What is Python?",
      "student_answer": "A programming language",
      "is_correct": true,
      "explanation": "...",
      "points_earned": 5
    }
  ]
}
```

#### List Student's Attempts
```
GET /attempts/?quiz_id=uuid&page=1

Response:
{
  "count": 3,
  "results": [
    {
      "id": "uuid",
      "quiz_id": "uuid",
      "quiz_title": "Python Basics",
      "started_at": "2024-02-03T09:00:00Z",
      "submitted_at": "2024-02-03T09:55:00Z",
      "score_percentage": 80,
      "is_passed": true
    }
  ]
}
```

---

### 5. Results & Analytics

#### Get Quiz Results (for specific attempt)
```
GET /attempts/{attempt_id}/results/

Response:
{
  "attempt_id": "uuid",
  "quiz_title": "Python Basics",
  "submitted_at": "2024-02-03T10:55:00Z",
  "score_percentage": 80,
  "is_passed": true,
  "passing_score": 50,
  "answers": [
    {
      "question_id": "uuid",
      "question_text": "...",
      "type": "mcq",
      "student_answer": "...",
      "correct_answer": "...",
      "is_correct": true,
      "explanation": "...",
      "points_earned": 5,
      "total_points": 5
    }
  ],
  "summary": {
    "total_questions": 10,
    "correct_answers": 8,
    "incorrect_answers": 2,
    "score_obtained": 40,
    "total_points": 50,
    "time_spent_seconds": 3300
  }
}
```

#### Get Student Statistics (Admin)
```
GET /stats/students/{student_id}/
```

#### Get Quiz Analytics (Admin)
```
GET /stats/quizzes/{quiz_id}/
```

---

## Error Responses

### 400 Bad Request
```json
{
  "error": "Bad Request",
  "details": {
    "field_name": ["Error message"]
  }
}
```

### 401 Unauthorized
```json
{
  "error": "Authentication failed",
  "message": "Invalid credentials"
}
```

### 403 Forbidden
```json
{
  "error": "Permission denied",
  "message": "Only admins can create quizzes"
}
```

### 404 Not Found
```json
{
  "error": "Not found",
  "message": "Quiz with id 'xxx' not found"
}
```

### 429 Too Many Requests
```json
{
  "error": "Rate limit exceeded",
  "retry_after": 60
}
```

---

## Frontend Implementation Guide

### 1. Quiz List Page (Student)
```
GET /quizzes/?status=published&page=1
→ Display available quizzes
→ Button: "Attempt Quiz" / "Retake Quiz"
```

### 2. Quiz Attempt Page (Student)
```
POST /quizzes/{quiz_id}/attempts/
→ GET /attempts/{attempt_id}/
→ Display questions one-by-one or all at once
→ Timer showing remaining time
→ Progress bar
→ Save answers periodically: POST /attempts/{attempt_id}/answers/
→ Submit button (final): POST /attempts/{attempt_id}/submit/
```

### 3. Results Page (Student)
```
GET /attempts/{attempt_id}/results/
→ Show score, pass/fail status
→ Show detailed answer breakdown
→ Show explanations (if show_correct_answers=true)
→ Option to retake
```

### 4. Quiz Management Page (Admin)
```
GET /quizzes/
→ List all quizzes with status
→ Create new quiz: POST /quizzes/
→ Edit quiz: PATCH /quizzes/{quiz_id}/
→ Manage questions: GET/POST /quizzes/{quiz_id}/questions/
→ Publish quiz: POST /quizzes/{quiz_id}/publish/
```

### 5. Analytics Dashboard (Admin)
```
GET /stats/quizzes/{quiz_id}/
→ Total attempts
→ Pass rate
→ Average score
→ Question-wise performance
```

---

## Status Codes

| Code | Meaning |
|------|---------|
| 200 | OK - Request successful |
| 201 | Created - Resource created |
| 204 | No Content - Successful deletion |
| 400 | Bad Request - Invalid input |
| 401 | Unauthorized - Not authenticated |
| 403 | Forbidden - Not permitted |
| 404 | Not Found - Resource doesn't exist |
| 409 | Conflict - Quiz attempt limit exceeded |
| 429 | Too Many Requests - Rate limit |
| 500 | Server Error |

---

## Pagination

All list endpoints support pagination:
```
GET /endpoint/?page=1&page_size=10

Response:
{
  "count": 100,
  "next": "http://api/endpoint/?page=2",
  "previous": null,
  "results": [...]
}
```

---

## Rate Limiting

- Unauthenticated: 100 requests/hour
- Authenticated: 1000 requests/hour
- Admin: 5000 requests/hour

---

## Next Steps

1. ✅ Database Models Designed
2. ⏳ Create Serializers (DRF) - Next
3. ⏳ Create ViewSets & APIViews
4. ⏳ Implement JWT Authentication
5. ⏳ Add Permission Classes (IsAdmin, IsStudent)
6. ⏳ Write Unit Tests
7. ⏳ API Documentation (Swagger/DRF browsable API)
