import json
import re
from typing import Any, Optional
import httpx

from app.config import get_settings

VALID_CATEGORIES = ("Important", "Work", "Personal", "Promotions", "Social", "Spam")
VALID_PRIORITIES = ("High", "Medium", "Low")


async def _call_llm_json(system_prompt: str, user_prompt: str) -> Optional[dict[str, Any]]:
    """Call OpenAI or Gemini API and parse JSON response. Returns None on fallback to Demo Mode."""
    settings = get_settings()
    mode = settings.active_llm_mode
    if mode == "demo":
        return None

    try:
        async with httpx.AsyncClient(timeout=25.0) as client:
            if mode == "openai":
                resp = await client.post(
                    "https://api.openai.com/v1/chat/completions",
                    headers={
                        "Authorization": f"Bearer {settings.openai_api_key}",
                        "Content-Type": "application/json",
                    },
                    json={
                        "model": settings.openai_model,
                        "response_format": {"type": "json_object"},
                        "temperature": 0.2,
                        "messages": [
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": user_prompt},
                        ],
                    },
                )
                resp.raise_for_status()
                content = resp.json()["choices"][0]["message"]["content"]
                return json.loads(content)

            if mode == "gemini":
                url = (
                    f"https://generativelanguage.googleapis.com/v1beta/models/"
                    f"{settings.gemini_model}:generateContent"
                )
                resp = await client.post(
                    url,
                    headers={"x-goog-api-key": settings.gemini_api_key},
                    json={
                        "systemInstruction": {"parts": [{"text": system_prompt}]},
                        "contents": [{"parts": [{"text": user_prompt}]}],
                        "generationConfig": {
                            "temperature": 0.2,
                            "responseMimeType": "application/json",
                        },
                    },
                )
                resp.raise_for_status()
                data = resp.json()
                text = data["candidates"][0]["content"]["parts"][0]["text"]
                return json.loads(text)
    except Exception:
        return None

    return None


def _heuristic_classify(sender_email: str, subject: str, body: str) -> dict[str, Any]:
    text = f"{sender_email} {subject} {body}".lower()

    spam_signals = ["congratulations!!", "gift card", "bank routing", "winner-claim", "final notice", "lottery", "crypto giveaway"]
    promo_signals = ["black friday", "cyber week", "% off", "discount", "promo code", "unsubscribe", "limited offer", "deal"]
    social_signals = ["linkedin", "facebook", "twitter", "instagram", "connection request", "appeared in", "followed you"]
    urgent_signals = ["urgent", "asap", "immediately", "today by", "hard deadline", "action required", "eod", "sign-off", "expiring soon", "blocker"]
    work_signals = ["pr #", "github", "sprint", "architecture", "figma", "deployment", "postgres", "oauth", "meeting", "onboarding", "investor", "arr", "deck"]
    personal_signals = ["hike", "dinner", "weekend", "lunch", "birthday", "family", "ramen", "coffee"]

    if any(s in text for s in spam_signals):
        return {
            "category": "Spam",
            "priority": "Low",
            "is_urgent": False,
            "is_important": False,
            "needs_reply": False,
            "reasoning": "Detected suspicious phishing or unsolicited prize indicators.",
        }

    is_urgent = any(s in text for s in urgent_signals)
    if any(s in text for s in promo_signals):
        category = "Promotions"
    elif any(s in text for s in social_signals):
        category = "Social"
    elif is_urgent or any(k in text for k in ["vp ", "partner", "billing", "compliance", "security", "invoice", "series a"]):
        category = "Important"
    elif any(s in text for s in personal_signals):
        category = "Personal"
    elif any(s in text for s in work_signals):
        category = "Work"
    else:
        category = "Work"

    if category == "Important" or is_urgent:
        priority = "High"
        is_important = True
    elif category in ("Work", "Personal"):
        priority = "Medium"
        is_important = False
    else:
        priority = "Low"
        is_important = False

    needs_reply = any(q in text for q in ["?", "please reply", "let me know", "could you", "confirm", "sign-off"]) and category not in ("Spam", "Promotions", "Social")

    reason_parts = [f"Categorized as {category}"]
    if is_urgent:
        reason_parts.append("with urgent time-sensitive signals")
    if needs_reply:
        reason_parts.append("and awaiting a response")
    return {
        "category": category,
        "priority": priority,
        "is_urgent": is_urgent,
        "is_important": is_important,
        "needs_reply": needs_reply,
        "reasoning": " ".join(reason_parts) + ".",
    }


def _heuristic_summarize(subject: str, sender_name: str, body: str) -> dict[str, Any]:
    lines = [line.strip(" -*\t") for line in body.splitlines() if line.strip()]
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", body.replace("\n", " ")) if len(s.strip()) > 15]

    summary = " ".join(sentences[:2]) if sentences else f"Email from {sender_name} regarding {subject}."
    if len(summary) > 260:
        summary = summary[:257].rstrip() + "..."

    deadlines = []
    date_pattern = re.compile(
        r"\b(?:today|tomorrow|monday|tuesday|wednesday|thursday|friday|saturday|sunday|"
        r"jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|jun(?:e)?|jul(?:y)?|"
        r"aug(?:ust)?|sep(?:tember)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?|"
        r"\d{1,2}:\d{2}\s?(?:am|pm)|by\s+\w+|before\s+\w+)\b",
        re.IGNORECASE,
    )
    for line in lines:
        if date_pattern.search(line) and len(line) < 160:
            deadlines.append(line)
    deadlines = list(dict.fromkeys(deadlines))[:4]

    action_verbs = ("please", "confirm", "verify", "send", "review", "update", "reply", "share", "join", "approve")
    action_items = [
        line for line in lines
        if any(v in line.lower() for v in action_verbs) and len(line) < 160
    ][:4]
    if not action_items and "?" in body:
        action_items = [f"Respond to {sender_name}'s inquiry regarding \"{subject}\"."]

    key_points = [l for l in lines if 20 <= len(l) <= 160 and not l.lower().startswith(("hi", "hello", "hey", "best", "thanks", "regards"))][:3]
    if not key_points:
        key_points = [summary]

    return {
        "summary": summary,
        "key_points": key_points,
        "deadlines": deadlines,
        "action_items": action_items,
    }


def _heuristic_smart_replies(sender_name: str, subject: str, body: str, custom_instruction: Optional[str]) -> dict[str, str]:
    first_name = sender_name.split()[0].strip(",()") or "there"
    clean_subject = subject.replace("URGENT:", "").strip()
    extra = f" {custom_instruction.strip()}" if custom_instruction and custom_instruction.strip() else ""
    lower_body = body.lower()

    if "sign-off" in lower_body or "approval" in lower_body or "sla" in lower_body:
        prof = (
            f"Hi {first_name},\n\n"
            f"Thank you for flagging this. I have reviewed the requirements for \"{clean_subject}\" and confirm my approval so we remain on schedule.{extra}\n\n"
            f"Please let me know if you need any additional verification.\n\n"
            f"Best regards,\nAlex"
        )
        friendly = (
            f"Hey {first_name}!\n\n"
            f"Thanks for the heads-up! Everything looks solid on my end for \"{clean_subject}\"—you have my full sign-off.{extra} Happy to hop on a quick call if anything else pops up!\n\n"
            f"Cheers,\nAlex"
        )
        short = f"Hi {first_name}, confirmed and approved for \"{clean_subject}\".{extra} Best, Alex"
    elif "hike" in lower_body or "dinner" in lower_body or "ramen" in lower_body:
        prof = (
            f"Hi {first_name},\n\n"
            f"Thank you for reaching out regarding \"{clean_subject}\". That schedule works well for me, and I look forward to joining.{extra}\n\n"
            f"Best,\nAlex"
        )
        friendly = (
            f"Hey {first_name}!\n\n"
            f"Count me in! 8:30 AM works great, and ramen afterward sounds awesome.{extra} See you Saturday!\n\n"
            f"Best,\nAlex"
        )
        short = f"Hey {first_name}, sounds great—8:30 AM works for me, and I'm in for lunch too!{extra}"
    else:
        prof = (
            f"Hi {first_name},\n\n"
            f"Thank you for your email regarding \"{clean_subject}\". I have noted the key details and will follow up with the requested next steps shortly.{extra}\n\n"
            f"Best regards,\nAlex"
        )
        friendly = (
            f"Hi {first_name}!\n\n"
            f"Thanks so much for sending this over! I'm reviewing the details for \"{clean_subject}\" and will get back to you right away.{extra}\n\n"
            f"Best,\nAlex"
        )
        short = f"Hi {first_name}, got it—reviewing \"{clean_subject}\" now and will follow up shortly.{extra}"

    return {
        "Professional": prof,
        "Friendly": friendly,
        "Short": short,
    }


async def classify_email_ai(sender_email: str, subject: str, body: str) -> dict[str, Any]:
    settings = get_settings()
    llm_result = await _call_llm_json(
        system_prompt=(
            "You are MailMind AI email classifier. Classify the email into JSON with keys: "
            "category (Important|Work|Personal|Promotions|Social|Spam), priority (High|Medium|Low), "
            "is_urgent (bool), is_important (bool), needs_reply (bool), reasoning (1 concise sentence)."
        ),
        user_prompt=f"From: {sender_email}\nSubject: {subject}\nBody:\n{body[:3000]}",
    )
    if llm_result and llm_result.get("category") in VALID_CATEGORIES:
        priority = llm_result.get("priority", "Medium")
        if priority not in VALID_PRIORITIES:
            priority = "Medium"
        return {
            "category": llm_result["category"],
            "priority": priority,
            "is_urgent": bool(llm_result.get("is_urgent", False)),
            "is_important": bool(llm_result.get("is_important", llm_result["category"] == "Important")),
            "needs_reply": bool(llm_result.get("needs_reply", False)),
            "reasoning": str(llm_result.get("reasoning", "Classified by AI.")),
            "mode": settings.active_llm_mode,
        }

    fallback = _heuristic_classify(sender_email, subject, body)
    fallback["mode"] = "demo"
    return fallback


async def summarize_email_ai(sender_name: str, subject: str, body: str) -> dict[str, Any]:
    settings = get_settings()
    llm_result = await _call_llm_json(
        system_prompt=(
            "You are MailMind AI summarizer. Return JSON with keys: "
            "summary (2 concise sentences), key_points (list of short strings), "
            "deadlines (list of extracted dates/deadlines), action_items (list of concrete tasks)."
        ),
        user_prompt=f"Sender: {sender_name}\nSubject: {subject}\nBody:\n{body[:5000]}",
    )
    if llm_result and isinstance(llm_result.get("summary"), str):
        return {
            "summary": llm_result["summary"],
            "key_points": [str(x) for x in llm_result.get("key_points", [])][:5],
            "deadlines": [str(x) for x in llm_result.get("deadlines", [])][:5],
            "action_items": [str(x) for x in llm_result.get("action_items", [])][:5],
            "mode": settings.active_llm_mode,
        }

    fallback = _heuristic_summarize(subject, sender_name, body)
    fallback["mode"] = "demo"
    return fallback


async def generate_smart_reply_ai(
    sender_name: str,
    subject: str,
    body: str,
    style: str = "Professional",
    custom_instruction: Optional[str] = None,
) -> dict[str, Any]:
    settings = get_settings()
    llm_result = await _call_llm_json(
        system_prompt=(
            "You are MailMind AI reply assistant. Generate 3 editable email reply drafts in JSON with keys: "
            "Professional, Friendly, Short. Keep them natural, accurate, and concise."
        ),
        user_prompt=(
            f"Original Sender: {sender_name}\nSubject: {subject}\n"
            f"Custom Instruction: {custom_instruction or 'None'}\nEmail Body:\n{body[:4000]}"
        ),
    )
    if llm_result and all(k in llm_result for k in ("Professional", "Friendly", "Short")):
        all_styles = {
            "Professional": str(llm_result["Professional"]),
            "Friendly": str(llm_result["Friendly"]),
            "Short": str(llm_result["Short"]),
        }
        return {
            "reply_text": all_styles.get(style, all_styles["Professional"]),
            "all_styles": all_styles,
            "mode": settings.active_llm_mode,
        }

    all_styles = _heuristic_smart_replies(sender_name, subject, body, custom_instruction)
    return {
        "reply_text": all_styles.get(style, all_styles["Professional"]),
        "all_styles": all_styles,
        "mode": "demo",
    }


async def generate_daily_insights_ai(emails_context: list[dict[str, Any]]) -> dict[str, Any]:
    settings = get_settings()
    if settings.active_llm_mode != "demo" and emails_context:
        compact = [
            {
                "sender": e["sender_name"],
                "subject": e["subject"],
                "category": e["category"],
                "priority": e["priority"],
                "is_urgent": e["is_urgent"],
                "deadlines": e["deadlines"],
            }
            for e in emails_context[:15]
        ]
        llm_result = await _call_llm_json(
            system_prompt=(
                "You are MailMind AI daily briefing generator. Return JSON with keys: "
                "daily_summary (2-3 sentence executive briefing), top_priorities (list of up to 3 strings), "
                "upcoming_deadlines (list of up to 4 deadline strings)."
            ),
            user_prompt=json.dumps(compact),
        )
        if llm_result and isinstance(llm_result.get("daily_summary"), str):
            return {
                "daily_summary": llm_result["daily_summary"],
                "top_priorities": [str(x) for x in llm_result.get("top_priorities", [])][:4],
                "upcoming_deadlines": [str(x) for x in llm_result.get("upcoming_deadlines", [])][:5],
                "mode": settings.active_llm_mode,
            }

    urgent = [e for e in emails_context if e.get("is_urgent") and e.get("folder") == "inbox"]
    unread = [e for e in emails_context if not e.get("is_read") and e.get("folder") == "inbox"]
    needs_reply = [e for e in emails_context if e.get("needs_reply") and e.get("folder") == "inbox"]
    all_deadlines: list[str] = []
    for e in emails_context:
        if e.get("folder") == "inbox":
            all_deadlines.extend(e.get("deadlines", []))

    summary = (
        f"You have {len(unread)} unread messages in your inbox, including {len(urgent)} urgent high-priority "
        f"threads and {len(needs_reply)} emails awaiting your reply. "
    )
    if urgent:
        summary += f"Immediate focus: \"{urgent[0]['subject']}\" from {urgent[0]['sender_name']}."
    else:
        summary += "No critical blockers detected right now."

    top_priorities = [
        f"[{e['priority']}] {e['sender_name']}: {e['subject']}"
        for e in sorted(emails_context, key=lambda x: (not x.get("is_urgent"), x.get("priority") != "High"))
        if e.get("folder") == "inbox" and e.get("category") not in ("Spam", "Promotions")
    ][:3]

    return {
        "daily_summary": summary,
        "top_priorities": top_priorities,
        "upcoming_deadlines": list(dict.fromkeys(all_deadlines))[:5],
        "mode": "demo",
    }


async def assistant_chat_ai(
    question: str,
    emails_context: list[dict[str, Any]],
    selected_email: Optional[dict[str, Any]] = None,
) -> dict[str, Any]:
    settings = get_settings()
    if settings.active_llm_mode != "demo":
        llm_result = await _call_llm_json(
            system_prompt=(
                "You are MailMind AI Assistant. Answer the user's question accurately using ONLY the provided email context. "
                "Return JSON with keys: answer (clear markdown string), referenced_email_ids (list of int ids), "
                "extracted_tasks (list of action strings), suggested_actions (list of short UI action labels)."
            ),
            user_prompt=json.dumps(
                {
                    "question": question,
                    "selected_email": selected_email,
                    "inbox_emails": emails_context[:15],
                }
            ),
        )
        if llm_result and isinstance(llm_result.get("answer"), str):
            return {
                "answer": llm_result["answer"],
                "referenced_email_ids": [int(i) for i in llm_result.get("referenced_email_ids", []) if str(i).isdigit()],
                "extracted_tasks": [str(x) for x in llm_result.get("extracted_tasks", [])][:6],
                "suggested_actions": [str(x) for x in llm_result.get("suggested_actions", [])][:4],
                "mode": settings.active_llm_mode,
            }

    q = question.lower()
    active_emails = [e for e in emails_context if e.get("folder") == "inbox"]
    matched = []
    for e in active_emails:
        haystack = f"{e['sender_name']} {e['sender_email']} {e['subject']} {e['body']} {e['category']}".lower()
        tokens = [t for t in re.findall(r"[a-z0-9]+", q) if len(t) > 3]
        score = sum(1 for t in tokens if t in haystack)
        if score > 0:
            matched.append((score, e))
    matched.sort(key=lambda x: x[0], reverse=True)

    if selected_email and any(w in q for w in ("this email", "selected", "summarize", "summary", "reply", "deadline")):
        target = selected_email
        deadlines_text = "\n".join(f"- {d}" for d in target.get("deadlines", [])) or "- No explicit deadlines found."
        tasks_text = "\n".join(f"- {a}" for a in target.get("action_items", [])) or "- Review message details."
        answer = (
            f"**Summary of \"{target['subject']}\"** (from {target['sender_name']}):\n\n"
            f"{target.get('ai_summary') or target.get('snippet')}\n\n"
            f"**Deadlines & Dates:**\n{deadlines_text}\n\n"
            f"**Action Items:**\n{tasks_text}"
        )
        return {
            "answer": answer,
            "referenced_email_ids": [target["id"]],
            "extracted_tasks": target.get("action_items", []),
            "suggested_actions": ["Generate Smart Reply", "Mark as Important"],
            "mode": "demo",
        }

    if any(w in q for w in ("deadline", "task", "todo", "to-do", "due", "action")):
        tasks = []
        deadlines = []
        ref_ids = []
        for e in active_emails:
            if e.get("deadlines") or e.get("action_items"):
                ref_ids.append(e["id"])
                for d in e.get("deadlines", []):
                    deadlines.append(f"**{e['sender_name']}**: {d}")
                for a in e.get("action_items", []):
                    tasks.append(f"{a} ({e['sender_name']})")
        answer = (
            "Here are the upcoming deadlines and tasks detected across your inbox:\n\n"
            + ("\n".join(f"- {d}" for d in deadlines[:6]) if deadlines else "- No urgent deadlines detected.")
        )
        return {
            "answer": answer,
            "referenced_email_ids": ref_ids[:5],
            "extracted_tasks": tasks[:6],
            "suggested_actions": ["Filter Urgent Emails", "Open Top Priority Email"],
            "mode": "demo",
        }

    if any(w in q for w in ("urgent", "important", "priority", "immediate")):
        urgent_list = [e for e in active_emails if e.get("is_urgent") or e.get("priority") == "High"]
        lines = [f"- **{e['subject']}** — *{e['sender_name']}* ({e['priority']} priority)" for e in urgent_list]
        answer = (
            f"You have **{len(urgent_list)} high-priority/urgent emails** requiring attention:\n\n"
            + ("\n".join(lines) if lines else "Everything looks calm—no urgent messages right now.")
        )
        return {
            "answer": answer,
            "referenced_email_ids": [e["id"] for e in urgent_list],
            "extracted_tasks": [a for e in urgent_list for a in e.get("action_items", [])][:5],
            "suggested_actions": ["View Important Emails", "Draft Reply to Top Urgent"],
            "mode": "demo",
        }

    if matched:
        top = [e for _, e in matched[:3]]
        bullets = "\n".join(f"- **{e['subject']}** (*{e['sender_name']}*): {e.get('ai_summary') or e['snippet']}" for e in top)
        tasks = [a for e in top for a in e.get("action_items", [])][:4]
        return {
            "answer": f"Here is what I found in your emails:\n\n{bullets}",
            "referenced_email_ids": [e["id"] for e in top],
            "extracted_tasks": tasks,
            "suggested_actions": ["Summarize Top Match", "Draft Reply"],
            "mode": "demo",
        }

    return {
        "answer": (
            f"I scanned {len(active_emails)} inbox emails. You currently have "
            f"{sum(1 for e in active_emails if not e.get('is_read'))} unread emails and "
            f"{sum(1 for e in active_emails if e.get('is_urgent'))} urgent messages. "
            "Try asking about *deadlines*, *urgent emails*, *Elena*, *Marcus*, or select an email and ask me to summarize or draft a reply."
        ),
        "referenced_email_ids": [e["id"] for e in active_emails[:2]],
        "extracted_tasks": [],
        "suggested_actions": ["Show Deadlines", "Show Urgent Emails"],
        "mode": "demo",
    }
