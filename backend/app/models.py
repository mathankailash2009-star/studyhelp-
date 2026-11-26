from datetime import date, datetime, timezone
from sqlalchemy import Boolean, Date, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    full_name: Mapped[str] = mapped_column(String(150), nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    avatar_initials: Mapped[str] = mapped_column(String(8), default="SH")
    preferred_language: Mapped[str] = mapped_column(String(40), default="English")
    learning_level: Mapped[str] = mapped_column(String(32), default="Intermediate")
    academic_level: Mapped[str] = mapped_column(String(40), default="College")
    daily_goal_minutes: Mapped[int] = mapped_column(Integer, default=120)
    streak_days: Mapped[int] = mapped_column(Integer, default=0)
    last_study_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    study_points: Mapped[int] = mapped_column(Integer, default=0)
    theme_preference: Mapped[str] = mapped_column(String(16), default="light")
    is_demo_user: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    exams: Mapped[list["Exam"]] = relationship(back_populates="user", cascade="all, delete-orphan")
    topics: Mapped[list["Topic"]] = relationship(back_populates="user", cascade="all, delete-orphan")
    timetable_slots: Mapped[list["TimetableSlot"]] = relationship(back_populates="user", cascade="all, delete-orphan")
    chat_sessions: Mapped[list["ChatSession"]] = relationship(back_populates="user", cascade="all, delete-orphan")
    mock_tests: Mapped[list["MockTest"]] = relationship(back_populates="user", cascade="all, delete-orphan")
    flashcards: Mapped[list["Flashcard"]] = relationship(back_populates="user", cascade="all, delete-orphan")
    documents: Mapped[list["StudyDocument"]] = relationship(back_populates="user", cascade="all, delete-orphan")
    focus_sessions: Mapped[list["FocusSession"]] = relationship(back_populates="user", cascade="all, delete-orphan")
    activity_logs: Mapped[list["StudyActivityLog"]] = relationship(back_populates="user", cascade="all, delete-orphan")
    badges: Mapped[list["UserBadge"]] = relationship(back_populates="user", cascade="all, delete-orphan")


class Exam(Base):
    __tablename__ = "exams"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    exam_name: Mapped[str] = mapped_column(String(200), nullable=False)
    subject_name: Mapped[str] = mapped_column(String(150), nullable=False)
    exam_date: Mapped[date] = mapped_column(Date, nullable=False)
    syllabus_text: Mapped[str] = mapped_column(Text, default="")
    available_hours_per_day: Mapped[float] = mapped_column(Float, default=3.0)
    is_last_minute: Mapped[bool] = mapped_column(Boolean, default=False)
    study_plan_markdown: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    user: Mapped["User"] = relationship(back_populates="exams")
    topics: Mapped[list["Topic"]] = relationship(back_populates="exam", cascade="all, delete-orphan")


class Topic(Base):
    __tablename__ = "topics"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    exam_id: Mapped[int | None] = mapped_column(ForeignKey("exams.id", ondelete="CASCADE"), nullable=True, index=True)
    subject_name: Mapped[str] = mapped_column(String(150), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(250), nullable=False)
    difficulty: Mapped[str] = mapped_column(String(24), default="Medium")  # Easy | Medium | Hard
    status: Mapped[str] = mapped_column(String(24), default="pending", index=True)  # pending | in_progress | completed
    mastery_score: Mapped[float] = mapped_column(Float, default=0.0)
    is_high_yield: Mapped[bool] = mapped_column(Boolean, default=False)

    # AI-generated study packs (cached)
    explanation_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    answers_json: Mapped[str | None] = mapped_column(Text, nullable=True)  # 2, 5, 7, 10, 14 mark answers
    revision_notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Spaced repetition metadata
    last_studied_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    next_revision_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True, index=True)
    repetition_count: Mapped[int] = mapped_column(Integer, default=0)
    ease_factor: Mapped[float] = mapped_column(Float, default=2.5)
    interval_days: Mapped[int] = mapped_column(Integer, default=1)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    user: Mapped["User"] = relationship(back_populates="topics")
    exam: Mapped["Exam | None"] = relationship(back_populates="topics")


class TimetableSlot(Base):
    __tablename__ = "timetable_slots"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    exam_id: Mapped[int | None] = mapped_column(ForeignKey("exams.id", ondelete="SET NULL"), nullable=True)
    topic_id: Mapped[int | None] = mapped_column(ForeignKey("topics.id", ondelete="SET NULL"), nullable=True)
    scheduled_date: Mapped[date] = mapped_column(Date, index=True, nullable=False)
    start_time: Mapped[str] = mapped_column(String(16), nullable=False)  # "09:00"
    end_time: Mapped[str] = mapped_column(String(16), nullable=False)    # "10:00"
    duration_minutes: Mapped[int] = mapped_column(Integer, default=60)
    slot_type: Mapped[str] = mapped_column(String(24), default="study")  # study | revision | break
    subject_name: Mapped[str] = mapped_column(String(150), default="")
    topic_title: Mapped[str] = mapped_column(String(250), nullable=False)
    status: Mapped[str] = mapped_column(String(24), default="scheduled", index=True)  # scheduled | completed | missed | rescheduled
    notes: Mapped[str] = mapped_column(String(300), default="")

    user: Mapped["User"] = relationship(back_populates="timetable_slots")


class ChatSession(Base):
    __tablename__ = "chat_sessions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    title: Mapped[str] = mapped_column(String(200), default="New Study Session")
    subject_name: Mapped[str] = mapped_column(String(150), default="General")
    personality_mode: Mapped[str] = mapped_column(String(24), default="auto")  # auto | teacher | buddy | coach | adaptive
    language: Mapped[str] = mapped_column(String(40), default="English")
    comprehension_level: Mapped[str] = mapped_column(String(24), default="normal")  # needs_simpler | normal | challenge
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    user: Mapped["User"] = relationship(back_populates="chat_sessions")
    messages: Mapped[list["ChatMessage"]] = relationship(
        back_populates="session", cascade="all, delete-orphan", order_by="ChatMessage.created_at"
    )


class ChatMessage(Base):
    __tablename__ = "chat_messages"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    session_id: Mapped[int] = mapped_column(ForeignKey("chat_sessions.id", ondelete="CASCADE"), index=True)
    role: Mapped[str] = mapped_column(String(16), nullable=False)  # user | assistant
    content: Mapped[str] = mapped_column(Text, nullable=False)
    active_personality: Mapped[str] = mapped_column(String(24), default="teacher")
    language: Mapped[str] = mapped_column(String(40), default="English")
    has_image: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    session: Mapped["ChatSession"] = relationship(back_populates="messages")


class MockTest(Base):
    __tablename__ = "mock_tests"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    subject_name: Mapped[str] = mapped_column(String(150), nullable=False, index=True)
    topic_name: Mapped[str] = mapped_column(String(200), default="Mixed Topics")
    language: Mapped[str] = mapped_column(String(40), default="English")
    questions_json: Mapped[str] = mapped_column(Text, nullable=False)
    answers_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    evaluation_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    score_percent: Mapped[float | None] = mapped_column(Float, nullable=True)
    weak_topics_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(24), default="pending")  # pending | completed
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    user: Mapped["User"] = relationship(back_populates="mock_tests")


class Flashcard(Base):
    __tablename__ = "flashcards"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    topic_id: Mapped[int | None] = mapped_column(ForeignKey("topics.id", ondelete="SET NULL"), nullable=True)
    subject_name: Mapped[str] = mapped_column(String(150), default="General", index=True)
    front: Mapped[str] = mapped_column(Text, nullable=False)
    back: Mapped[str] = mapped_column(Text, nullable=False)
    next_review_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True)
    interval_days: Mapped[int] = mapped_column(Integer, default=1)
    ease_factor: Mapped[float] = mapped_column(Float, default=2.5)
    repetitions: Mapped[int] = mapped_column(Integer, default=0)
    last_quality: Mapped[int | None] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    user: Mapped["User"] = relationship(back_populates="flashcards")


class StudyDocument(Base):
    __tablename__ = "study_documents"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    title: Mapped[str] = mapped_column(String(250), nullable=False)
    file_type: Mapped[str] = mapped_column(String(24), default="text")  # pdf | image | text
    subject_name: Mapped[str] = mapped_column(String(150), default="General")
    ocr_method: Mapped[str] = mapped_column(String(48), default="direct")
    extracted_text: Mapped[str] = mapped_column(Text, default="")
    organized_notes: Mapped[str] = mapped_column(Text, default="")
    summary: Mapped[str] = mapped_column(Text, default="")
    revision_notes: Mapped[str] = mapped_column(Text, default="")
    generated_questions_json: Mapped[str] = mapped_column(Text, default="[]")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    user: Mapped["User"] = relationship(back_populates="documents")


class FocusSession(Base):
    __tablename__ = "focus_sessions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    subject_name: Mapped[str] = mapped_column(String(150), default="Deep Study")
    mode: Mapped[str] = mapped_column(String(24), default="pomodoro")  # pomodoro | custom
    planned_minutes: Mapped[int] = mapped_column(Integer, default=25)
    completed_minutes: Mapped[int] = mapped_column(Integer, default=0)
    status: Mapped[str] = mapped_column(String(24), default="active")  # active | completed | cancelled

    # Notification & Call policies
    allow_studyhelp_notifications: Mapped[bool] = mapped_column(Boolean, default=True)
    silence_other_apps: Mapped[bool] = mapped_column(Boolean, default=True)
    call_policy: Mapped[str] = mapped_column(String(32), default="emergency_only")  # allow_all | selected_contacts | emergency_only | silence_all
    allowed_contacts_json: Mapped[str] = mapped_column(Text, default="[]")

    # Honest OS confirmation flag: ONLY true when native OS / Android companion confirms DND state
    platform: Mapped[str] = mapped_column(String(32), default="web")  # web | android_companion
    os_dnd_confirmed: Mapped[bool] = mapped_column(Boolean, default=False)
    os_dnd_status_message: Mapped[str] = mapped_column(String(300), default="Web browser mode: OS-level app/call blocking requires the Android Focus Companion app.")
    previous_settings_restored: Mapped[bool] = mapped_column(Boolean, default=False)

    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    ended_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    user: Mapped["User"] = relationship(back_populates="focus_sessions")


class StudyActivityLog(Base):
    __tablename__ = "study_activity_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    activity_type: Mapped[str] = mapped_column(String(32), nullable=False)  # study | mock_test | focus | revision | coding | doubt
    subject_name: Mapped[str] = mapped_column(String(150), default="General")
    minutes_spent: Mapped[int] = mapped_column(Integer, default=15)
    points_earned: Mapped[int] = mapped_column(Integer, default=10)
    description: Mapped[str] = mapped_column(String(250), default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True)

    user: Mapped["User"] = relationship(back_populates="activity_logs")


class UserBadge(Base):
    __tablename__ = "user_badges"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    badge_key: Mapped[str] = mapped_column(String(64), nullable=False)
    title: Mapped[str] = mapped_column(String(120), nullable=False)
    description: Mapped[str] = mapped_column(String(250), nullable=False)
    unlocked_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    user: Mapped["User"] = relationship(back_populates="badges")
