import json
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Email, User
from app.routers.auth import get_current_user
from app.schemas import (
    AssistantQueryOut,
    AssistantQueryRequest,
    DailyInsightsOut,
    EmailOut,
    EmailSummaryOut,
    SmartReplyOut,
    SmartReplyRequest,
)
from app.services.ai_service import (
    assistant_chat_ai,
    classify_email_ai,
    generate_daily_insights_ai,
    generate_smart_reply_ai,
    summarize_email_ai,
)
from app.services.email_service import compute_stats, serialize_email

router = APIRouter(prefix="/api/ai", tags=["ai"])


@router.post("/summarize/{email_id}", response_model=EmailSummaryOut)
async def summarize_email(
    email_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    email_obj = db.query(Email).filter(Email.id == email_id, Email.user_id == user.id).first()
    if not email_obj:
        raise HTTPException(status_code=404, detail="Email not found.")

    result = await summarize_email_ai(email_obj.sender_name, email_obj.subject, email_obj.body)
    email_obj.ai_summary = result["summary"]
    email_obj.ai_key_points_json = json.dumps(result["key_points"])
    email_obj.ai_deadlines_json = json.dumps(result["deadlines"])
    email_obj.ai_action_items_json = json.dumps(result["action_items"])
    db.commit()

    return EmailSummaryOut(**result)


@router.post("/categorize/{email_id}", response_model=EmailOut)
async def categorize_email(
    email_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    email_obj = db.query(Email).filter(Email.id == email_id, Email.user_id == user.id).first()
    if not email_obj:
        raise HTTPException(status_code=404, detail="Email not found.")

    result = await classify_email_ai(email_obj.sender_email, email_obj.subject, email_obj.body)
    email_obj.category = result["category"]
    email_obj.priority = result["priority"]
    email_obj.is_urgent = result["is_urgent"]
    email_obj.is_important = result["is_important"]
    email_obj.needs_reply = result["needs_reply"]
    email_obj.ai_reasoning = result["reasoning"]
    db.commit()
    db.refresh(email_obj)
    return serialize_email(email_obj)


@router.post("/smart-reply/{email_id}", response_model=SmartReplyOut)
async def generate_smart_reply(
    email_id: int,
    payload: SmartReplyRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    email_obj = db.query(Email).filter(Email.id == email_id, Email.user_id == user.id).first()
    if not email_obj:
        raise HTTPException(status_code=404, detail="Email not found.")

    result = await generate_smart_reply_ai(
        sender_name=email_obj.sender_name,
        subject=email_obj.subject,
        body=email_obj.body,
        style=payload.style,
        custom_instruction=payload.custom_instruction,
    )
    reply_subject = email_obj.subject if email_obj.subject.lower().startswith("re:") else f"Re: {email_obj.subject}"
    return SmartReplyOut(
        email_id=email_obj.id,
        style=payload.style,
        subject=reply_subject,
        reply_text=result["reply_text"],
        all_styles=result["all_styles"],
        mode=result["mode"],
    )


@router.get("/insights", response_model=DailyInsightsOut)
async def get_daily_insights(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    stats = compute_stats(db, user.id)
    emails = (
        db.query(Email)
        .filter(Email.user_id == user.id, Email.folder == "inbox")
        .order_by(Email.is_urgent.desc(), Email.received_at.desc())
        .all()
    )
    serialized = [serialize_email(e).model_dump() for e in emails]
    insights = await generate_daily_insights_ai(serialized)
    is_demo_data = any(e.source == "demo" for e in emails) and not user.gmail_connected

    return DailyInsightsOut(
        stats=stats,
        daily_summary=insights["daily_summary"],
        top_priorities=insights["top_priorities"],
        upcoming_deadlines=insights["upcoming_deadlines"],
        mode=insights["mode"],
        is_demo_data=is_demo_data,
    )


@router.post("/assistant", response_model=AssistantQueryOut)
async def query_ai_assistant(
    payload: AssistantQueryRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    emails = (
        db.query(Email)
        .filter(Email.user_id == user.id, Email.folder != "trash")
        .order_by(Email.is_urgent.desc(), Email.received_at.desc())
        .all()
    )
    context_list = [serialize_email(e).model_dump(mode="json") for e in emails]
    selected_dict = None
    if payload.selected_email_id:
        selected = next((e for e in context_list if e["id"] == payload.selected_email_id), None)
        selected_dict = selected

    result = await assistant_chat_ai(
        question=payload.question,
        emails_context=context_list,
        selected_email=selected_dict,
    )
    return AssistantQueryOut(**result)
