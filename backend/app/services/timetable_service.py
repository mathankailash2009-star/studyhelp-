from datetime import date, timedelta
from typing import Any

DIFFICULTY_WEIGHT = {"Hard": 1.5, "Medium": 1.2, "Easy": 1.0}


def _fmt_time(total_minutes: int) -> str:
    h = (total_minutes // 60) % 24
    m = total_minutes % 60
    return f"{h:02d}:{m:02d}"


def generate_smart_schedule(
    start_date: date,
    exam_date: date,
    subjects: list[str],
    topics: list[dict[str, Any]],
    daily_hours: float,
    start_hour: int = 17,
    days_to_plan: int = 7,
) -> list[dict[str, Any]]:
    """
    Deterministic weighted study + break + revision timetable generator.
    Prioritizes uncompleted and harder topics, inserts breaks every ~50 mins,
    and schedules revision blocks closer to exam_date.
    """
    pending_topics = [t for t in topics if not t.get("completed")]
    completed_topics = [t for t in topics if t.get("completed")]

    if not pending_topics:
        pending_topics = [{"title": f"{s} Core Concepts & Practice", "subject": s, "difficulty": "Medium", "completed": False} for s in subjects]

    # Sort harder topics earlier so students tackle them first
    pending_topics.sort(key=lambda t: DIFFICULTY_WEIGHT.get(t.get("difficulty", "Medium"), 1.2), reverse=True)

    total_days = max(1, min(days_to_plan, max(1, (exam_date - start_date).days + 1)))
    daily_minutes_budget = max(30, int(round(daily_hours * 60)))

    slots: list[dict[str, Any]] = []
    topic_idx = 0
    rev_idx = 0

    for day_offset in range(total_days):
        current_day = start_date + timedelta(days=day_offset)
        cursor_min = start_hour * 60
        remaining_budget = daily_minutes_budget
        study_blocks_today = 0

        # Reserve last block on every 2nd day or day before exam for revision if completed topics exist
        is_revision_day = (day_offset % 2 == 1 or current_day >= exam_date - timedelta(days=1))

        while remaining_budget >= 25:
            if is_revision_day and study_blocks_today >= 1 and (completed_topics or pending_topics):
                rev_source = completed_topics[rev_idx % len(completed_topics)] if completed_topics else pending_topics[rev_idx % len(pending_topics)]
                rev_idx += 1
                block_min = min(35, remaining_budget)
                slots.append(
                    {
                        "scheduled_date": current_day,
                        "start_time": _fmt_time(cursor_min),
                        "end_time": _fmt_time(cursor_min + block_min),
                        "duration_minutes": block_min,
                        "slot_type": "revision",
                        "subject_name": rev_source.get("subject", subjects[0]),
                        "topic_title": f"Quick Revision: {rev_source.get('title', 'Key Notes')}",
                        "topic_id": rev_source.get("id"),
                        "notes": "Spaced recall + key definitions review",
                    }
                )
                cursor_min += block_min
                remaining_budget -= block_min
                is_revision_day = False
                continue

            topic = pending_topics[topic_idx % len(pending_topics)]
            topic_idx += 1
            diff = topic.get("difficulty", "Medium")
            target_block = 55 if diff == "Hard" else (45 if diff == "Medium" else 35)
            block_min = min(target_block, remaining_budget)

            slots.append(
                {
                    "scheduled_date": current_day,
                    "start_time": _fmt_time(cursor_min),
                    "end_time": _fmt_time(cursor_min + block_min),
                    "duration_minutes": block_min,
                    "slot_type": "study",
                    "subject_name": topic.get("subject", subjects[0]),
                    "topic_title": topic.get("title", "Study Session"),
                    "topic_id": topic.get("id"),
                    "notes": f"Difficulty: {diff}",
                }
            )
            cursor_min += block_min
            remaining_budget -= block_min
            study_blocks_today += 1

            if remaining_budget >= 20:
                break_min = 10
                slots.append(
                    {
                        "scheduled_date": current_day,
                        "start_time": _fmt_time(cursor_min),
                        "end_time": _fmt_time(cursor_min + break_min),
                        "duration_minutes": break_min,
                        "slot_type": "break",
                        "subject_name": "Break",
                        "topic_title": "Hydration & Eye Rest Break",
                        "topic_id": None,
                        "notes": "Step away from screens for 10 mins",
                    }
                )
                cursor_min += break_min
                remaining_budget -= break_min

    return slots
