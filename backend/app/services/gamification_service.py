from datetime import date, timedelta
from sqlalchemy.orm import Session

from app.models import StudyActivityLog, User, UserBadge

BADGE_DEFINITIONS = [
    ("first_step", "First Step", "Completed your first study activity in StudyHelp AI.", lambda u, logs, tests: len(logs) >= 1),
    ("streak_3", "3-Day Momentum", "Maintained a 3-day consecutive study streak.", lambda u, logs, tests: u.streak_days >= 3),
    ("streak_7", "7-Day Scholar", "Maintained a 7-day study streak.", lambda u, logs, tests: u.streak_days >= 7),
    ("points_250", "Focused Achiever", "Earned 250 Study Points across sessions.", lambda u, logs, tests: u.study_points >= 250),
    ("points_1000", "Master Learner", "Earned 1,000 Study Points.", lambda u, logs, tests: u.study_points >= 1000),
    ("focus_champ", "Deep Focus Champion", "Completed 3 or more Focus Mode sessions.", lambda u, logs, tests: sum(1 for l in logs if l.activity_type == "focus") >= 3),
    ("mock_pro", "Exam Ready", "Completed a Mock Test and reviewed feedback.", lambda u, logs, tests: tests >= 1),
]


def record_study_activity(
    db: Session,
    user: User,
    activity_type: str,
    subject_name: str,
    minutes_spent: int,
    points_earned: int,
    description: str,
) -> list[UserBadge]:
    today = date.today()
    if user.last_study_date is None:
        user.streak_days = 1
    elif user.last_study_date == today:
        pass
    elif user.last_study_date == today - timedelta(days=1):
        user.streak_days += 1
    else:
        user.streak_days = 1

    user.last_study_date = today
    user.study_points += max(0, points_earned)

    log = StudyActivityLog(
        user_id=user.id,
        activity_type=activity_type,
        subject_name=subject_name or "General",
        minutes_spent=max(1, minutes_spent),
        points_earned=max(0, points_earned),
        description=description[:250],
    )
    db.add(log)
    db.flush()

    existing_keys = {b.badge_key for b in db.query(UserBadge).filter(UserBadge.user_id == user.id).all()}
    all_logs = db.query(StudyActivityLog).filter(StudyActivityLog.user_id == user.id).all()
    completed_tests = sum(1 for l in all_logs if l.activity_type == "mock_test")

    newly_unlocked: list[UserBadge] = []
    for key, title, desc, predicate in BADGE_DEFINITIONS:
        if key not in existing_keys and predicate(user, all_logs, completed_tests):
            badge = UserBadge(user_id=user.id, badge_key=key, title=title, description=desc)
            db.add(badge)
            newly_unlocked.append(badge)

    db.commit()
    db.refresh(user)
    return newly_unlocked
