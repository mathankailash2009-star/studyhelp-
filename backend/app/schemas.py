from datetime import date, datetime
from typing import Any, Literal, Optional
from pydantic import BaseModel, EmailStr, Field


# --- Auth & User ---
class RegisterRequest(BaseModel):
    email: EmailStr
    full_name: str = Field(min_length=2, max_length=150)
    password: str = Field(min_length=6, max_length=128)
    preferred_language: str = "English"
    learning_level: Literal["Beginner", "Intermediate", "Advanced"] = "Intermediate"
    academic_level: Literal["School", "College", "University", "Competitive"] = "College"


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1)


class UserProfileUpdate(BaseModel):
    full_name: Optional[str] = Field(default=None, min_length=2, max_length=150)
    preferred_language: Optional[str] = None
    learning_level: Optional[Literal["Beginner", "Intermediate", "Advanced"]] = None
    academic_level: Optional[Literal["School", "College", "University", "Competitive"]] = None
    daily_goal_minutes: Optional[int] = Field(default=None, ge=15, le=720)
    theme_preference: Optional[Literal["light", "dark"]] = None


class UserOut(BaseModel):
    id: int
    email: str
    full_name: str
    avatar_initials: str
    preferred_language: str
    learning_level: str
    academic_level: str
    daily_goal_minutes: int
    streak_days: int
    study_points: int
    theme_preference: str
    is_demo_user: bool
    ai_mode: str
    youtube_configured: bool


# --- Exams & Topics ---
class ExamCreateRequest(BaseModel):
    exam_name: str = Field(min_length=2, max_length=200)
    subject_name: str = Field(min_length=2, max_length=150)
    exam_date: date
    syllabus_text: str = Field(min_length=3)
    topics_input: list[str] = Field(default_factory=list)
    available_hours_per_day: float = Field(default=3.0, ge=0.5, le=16.0)
    is_last_minute: bool = False


class TopicUpdateRequest(BaseModel):
    status: Optional[Literal["pending", "in_progress", "completed"]] = None
    difficulty: Optional[Literal["Easy", "Medium", "Hard"]] = None
    mastery_score: Optional[float] = Field(default=None, ge=0, le=100)


class TopicStudyRequest(BaseModel):
    language: Optional[str] = None
    include_mark_formats: list[int] = Field(default_factory=lambda: [2, 5, 7, 10, 14])


class TopicOut(BaseModel):
    id: int
    exam_id: Optional[int]
    subject_name: str
    title: str
    difficulty: str
    status: str
    mastery_score: float
    is_high_yield: bool
    explanation: Optional[dict[str, Any]] = None
    answers: Optional[dict[str, str]] = None
    revision_notes: Optional[str] = None
    last_studied_at: Optional[datetime] = None
    next_revision_at: Optional[datetime] = None
    repetition_count: int
    interval_days: int


class ExamOut(BaseModel):
    id: int
    exam_name: str
    subject_name: str
    exam_date: date
    days_remaining: int
    syllabus_text: str
    available_hours_per_day: float
    is_last_minute: bool
    study_plan_markdown: Optional[str] = None
    topics: list[TopicOut] = Field(default_factory=list)


# --- AI Tutor & Doubt Solver ---
class ChatSessionCreateRequest(BaseModel):
    title: str = "Study Session"
    subject_name: str = "General"
    personality_mode: Literal["auto", "teacher", "buddy", "coach", "adaptive"] = "auto"
    language: str = "English"


class ChatMessageSendRequest(BaseModel):
    message: str = Field(min_length=1, max_length=6000)
    personality_mode: Literal["auto", "teacher", "buddy", "coach", "adaptive"] = "auto"
    language: Optional[str] = None
    comprehension_signal: Optional[Literal["needs_simpler", "normal", "challenge"]] = None
    subject_name: Optional[str] = None


class DoubtSolveRequest(BaseModel):
    question_text: Optional[str] = ""
    student_attempt_text: Optional[str] = ""
    subject_hint: Optional[str] = ""
    language: Optional[str] = None


# --- Timetable ---
class TimetableGenerateRequest(BaseModel):
    exam_id: Optional[int] = None
    exam_date: date
    subjects: list[str] = Field(min_length=1)
    topics: list[dict[str, Any]] = Field(default_factory=list)  # [{title, subject, difficulty, completed}]
    daily_hours: float = Field(default=3.0, ge=0.5, le=14.0)
    start_hour: int = Field(default=17, ge=5, le=21)
    days_to_plan: int = Field(default=7, ge=1, le=30)


class TimetableSlotUpdateRequest(BaseModel):
    status: Literal["scheduled", "completed", "missed", "rescheduled"]


# --- Focus Mode ---
class FocusStartRequest(BaseModel):
    subject_name: str = "Deep Study"
    mode: Literal["pomodoro", "custom"] = "pomodoro"
    planned_minutes: int = Field(default=25, ge=1, le=240)
    allow_studyhelp_notifications: bool = True
    silence_other_apps: bool = True
    call_policy: Literal["allow_all", "selected_contacts", "emergency_only", "silence_all"] = "emergency_only"
    allowed_contacts: list[str] = Field(default_factory=list)
    platform: Literal["web", "android_companion"] = "web"


class FocusEndRequest(BaseModel):
    status: Literal["completed", "cancelled"] = "completed"
    completed_minutes: int = Field(default=0, ge=0, le=600)


class FocusOsStatusRequest(BaseModel):
    os_dnd_confirmed: bool
    os_dnd_status_message: str = Field(max_length=300)
    previous_settings_restored: bool = False


# --- Mock Tests ---
class MockTestGenerateRequest(BaseModel):
    subject_name: str = Field(min_length=2, max_length=150)
    topic_name: str = Field(min_length=2, max_length=200)
    question_types: list[Literal["mcq", "fill_blank", "true_false", "short", "long"]] = Field(
        default_factory=lambda: ["mcq", "fill_blank", "true_false", "short"]
    )
    count: int = Field(default=6, ge=3, le=15)
    difficulty: Literal["Beginner", "Intermediate", "Advanced"] = "Intermediate"
    language: Optional[str] = None


class MockTestSubmitRequest(BaseModel):
    answers: dict[str, str]  # question_id -> student answer string


# --- Smart Revision & Flashcards ---
class FlashcardCreateRequest(BaseModel):
    subject_name: str = "General"
    topic_id: Optional[int] = None
    front: str = Field(min_length=2, max_length=1000)
    back: str = Field(min_length=2, max_length=2000)


class FlashcardGenerateRequest(BaseModel):
    subject_name: str
    topic_title: str
    count: int = Field(default=5, ge=2, le=12)
    language: Optional[str] = None


class FlashcardReviewRequest(BaseModel):
    quality: int = Field(ge=0, le=5)  # SM-2 quality 0-5


# --- Coding Lab ---
class CodingLabRequest(BaseModel):
    language_name: Literal["C", "C++", "Python", "Java", "HTML", "CSS", "JavaScript"]
    action: Literal["explain_concept", "sample_program", "line_by_line", "debug", "exercise", "quiz"]
    prompt: str = Field(min_length=2, max_length=6000)
    code: str = ""
    response_language: Optional[str] = None


# --- Voice Tutor ---
class VoiceTurnRequest(BaseModel):
    transcript: str = Field(min_length=1, max_length=4000)
    language: Optional[str] = None
    personality_mode: Literal["auto", "teacher", "buddy", "coach", "adaptive"] = "auto"
    session_id: Optional[int] = None
    interrupted_previous: bool = False
