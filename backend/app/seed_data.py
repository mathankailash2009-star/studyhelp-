import json
from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Session

from app.models import Draft, Email


def build_demo_emails(user_email: str) -> list[dict]:
    now = datetime.now(timezone.utc)
    return [
        {
            "external_id": "demo-101",
            "source": "demo",
            "folder": "inbox",
            "sender_name": "Elena Rostova (VP Engineering)",
            "sender_email": "elena.rostova@acme-cloud.io",
            "recipient_email": user_email,
            "subject": "URGENT: Q4 Production Architecture Sign-off Needed Today by 5:00 PM",
            "snippet": "Hi team, security compliance needs our final sign-off on the multi-region PostgreSQL failover plan before 5:00 PM EST today...",
            "body": (
                "Hi,\n\n"
                "We have a hard deadline from the Enterprise Security & Compliance board today at 5:00 PM EST. "
                "Before we can promote the v3.2 release to production on Friday, November 28, I need your written approval on two items:\n\n"
                "1. Confirm the PostgreSQL read-replica failover SLA (< 45 seconds) meets our enterprise tier commitment.\n"
                "2. Verify that OAuth 2.0 refresh tokens are encrypted at rest with rotation enabled.\n\n"
                "Please reply directly to this thread with your confirmation or any blockers by 4:30 PM EST so I can submit the packet on time. "
                "Also, join the 3:00 PM War Room sync if anything needs live discussion.\n\n"
                "Best,\nElena Rostova\nVP of Engineering, Acme Cloud"
            ),
            "category": "Important",
            "priority": "High",
            "is_urgent": True,
            "needs_reply": True,
            "is_important": True,
            "is_read": False,
            "is_starred": True,
            "ai_summary": "Elena requires written sign-off on PostgreSQL failover SLA and OAuth token encryption before 5:00 PM EST today to unblock Friday's v3.2 release.",
            "ai_key_points_json": json.dumps([
                "Enterprise Security & Compliance review closes today at 5:00 PM EST.",
                "Production v3.2 release is scheduled for Friday, November 28.",
                "Requires confirmation on <45s failover SLA and encrypted OAuth refresh tokens.",
            ]),
            "ai_deadlines_json": json.dumps([
                "Today 4:30 PM EST — Reply with written sign-off or blockers",
                "Today 3:00 PM EST — Optional War Room sync",
                "Friday, Nov 28 — Production v3.2 release target",
            ]),
            "ai_action_items_json": json.dumps([
                "Verify PostgreSQL failover SLA (<45s) and OAuth token encryption",
                "Send written approval to Elena before 4:30 PM EST",
            ]),
            "ai_reasoning": "Marked Urgent & High Priority due to explicit hard deadline today (5:00 PM EST) and executive sender blocking a production release.",
            "received_at": now - timedelta(minutes=38),
        },
        {
            "external_id": "demo-102",
            "source": "demo",
            "folder": "inbox",
            "sender_name": "Marcus Vance (Northstar Ventures)",
            "sender_email": "marcus@northstarvc.com",
            "recipient_email": user_email,
            "subject": "Follow-up: Series A Deck & Updated ARR Metrics for Monday's Partner Call",
            "snippet": "Great speaking yesterday! Could you send over the updated cohort retention chart and Q4 ARR projection before Monday 10 AM?",
            "body": (
                "Hi there,\n\n"
                "Thanks again for walking us through the MailMind AI roadmap yesterday. The partners were impressed with the live inbox triage demo.\n\n"
                "Ahead of our Monday Partner Investment Committee on November 30 at 10:00 AM PST, could you share:\n"
                "- Updated net dollar retention (NDR) cohort slide\n"
                "- Q4 ARR run-rate forecast and customer pipeline breakdown\n"
                "- Customer reference contacts (2 design partners)\n\n"
                "Sending these over by Friday evening would give everyone plenty of time to review over the weekend.\n\n"
                "Looking forward to it,\nMarcus Vance\nPartner, Northstar Ventures"
            ),
            "category": "Important",
            "priority": "High",
            "is_urgent": True,
            "needs_reply": True,
            "is_important": True,
            "is_read": False,
            "is_starred": True,
            "ai_summary": "Investor Marcus Vance requests updated NDR cohort slide, Q4 ARR forecast, and 2 customer references by Friday evening ahead of Monday's 10:00 AM PST Partner Call.",
            "ai_key_points_json": json.dumps([
                "Partners reacted positively to the MailMind AI triage demo.",
                "Investment Committee meets Monday, Nov 30 at 10:00 AM PST.",
                "Requested 3 deliverables: NDR slide, Q4 ARR forecast, 2 reference contacts.",
            ]),
            "ai_deadlines_json": json.dumps([
                "Friday evening — Send updated deck & metrics",
                "Monday, Nov 30 at 10:00 AM PST — Partner Investment Committee",
            ]),
            "ai_action_items_json": json.dumps([
                "Export updated NDR cohort retention chart",
                "Confirm 2 design partner references and reply to Marcus",
            ]),
            "ai_reasoning": "High priority investor follow-up with time-sensitive deliverables due before Monday's committee meeting.",
            "received_at": now - timedelta(hours=2, minutes=15),
        },
        {
            "external_id": "demo-103",
            "source": "demo",
            "folder": "inbox",
            "sender_name": "Priya Nair (Product Design)",
            "sender_email": "priya.nair@acme-cloud.io",
            "recipient_email": user_email,
            "subject": "Design Review: MailMind AI Dark Mode Contrast & Mobile Drawer Specs",
            "snippet": "Hey! I've uploaded the finalized Figma tokens for the Deep Navy dark mode and responsive mobile sidebar...",
            "body": (
                "Hey,\n\n"
                "I just pushed the updated Figma specs for the MailMind AI SaaS dashboard:\n"
                "- Refined Deep Navy (#0F172A) dark surfaces for WCAG AA contrast\n"
                "- Purple (#7C3AED) and Soft Blue (#38BDF8) focus rings for keyboard navigation\n"
                "- Collapsible mobile navigation drawer with swipe-friendly touch targets\n\n"
                "Whenever you have a chance before Wednesday, let me know if the engineering handoff notes look clear or if any tokens need adjustment.\n\n"
                "Thanks!\nPriya"
            ),
            "category": "Work",
            "priority": "Medium",
            "is_urgent": False,
            "needs_reply": True,
            "is_important": False,
            "is_read": False,
            "is_starred": False,
            "ai_summary": "Priya shared finalized Figma design tokens for Deep Navy dark mode, accessible focus states, and mobile drawer layout; asks for feedback before Wednesday.",
            "ai_key_points_json": json.dumps([
                "Updated dark mode tokens (#0F172A) for WCAG AA compliance.",
                "Added keyboard focus rings and mobile drawer specifications.",
            ]),
            "ai_deadlines_json": json.dumps(["Before Wednesday — Review engineering handoff notes"]),
            "ai_action_items_json": json.dumps([
                "Review Figma design tokens and confirm handoff clarity with Priya",
            ]),
            "ai_reasoning": "Standard cross-functional work collaboration with a multi-day review window.",
            "received_at": now - timedelta(hours=5),
        },
        {
            "external_id": "demo-104",
            "source": "demo",
            "folder": "inbox",
            "sender_name": "Stripe Billing",
            "sender_email": "billing@stripe.com",
            "recipient_email": user_email,
            "subject": "Action Required: Payment Method Expiring Soon for Cloud Infrastructure",
            "snippet": "Your Visa ending in 4242 expires next month. Update your payment details before December 5 to avoid service interruption...",
            "body": (
                "Hello,\n\n"
                "This is an automated reminder that the corporate card ending in 4242 on your workspace billing account is scheduled to expire next month.\n\n"
                "Please update your billing method before December 5, 2026 to ensure uninterrupted API and database hosting.\n\n"
                "Invoice ID: INV-2026-8841\n"
                "Amount due on renewal: $249.00/mo\n\n"
                "Thank you,\nStripe Billing Team"
            ),
            "category": "Important",
            "priority": "High",
            "is_urgent": False,
            "needs_reply": False,
            "is_important": True,
            "is_read": True,
            "is_starred": False,
            "ai_summary": "Corporate card ending in 4242 is expiring; update billing details before Dec 5, 2026 to prevent $249/mo hosting interruption.",
            "ai_key_points_json": json.dumps([
                "Visa ending in 4242 expires next month.",
                "Monthly infrastructure renewal is $249.00 (INV-2026-8841).",
            ]),
            "ai_deadlines_json": json.dumps(["December 5, 2026 — Update payment method"]),
            "ai_action_items_json": json.dumps(["Update corporate card on Stripe billing portal"]),
            "ai_reasoning": "Important operational/billing notice affecting infrastructure continuity.",
            "received_at": now - timedelta(hours=9),
        },
        {
            "external_id": "demo-105",
            "source": "demo",
            "folder": "inbox",
            "sender_name": "Maya Lin",
            "sender_email": "maya.lin@gmail.com",
            "recipient_email": user_email,
            "subject": "Saturday Hike & Dinner Plans?",
            "snippet": "Hey! Are we still on for the morning trail at Marin Headlands this Saturday? Let me know if 8:30 AM works...",
            "body": (
                "Hey!\n\n"
                "Are we still on for the morning hike at Marin Headlands this Saturday? "
                "Let me know if meeting at the trailhead at 8:30 AM works for you. "
                "Sam and Jordan are thinking of grabbing ramen afterward around 12:30 PM if you want to join!\n\n"
                "Talk soon,\nMaya"
            ),
            "category": "Personal",
            "priority": "Medium",
            "is_urgent": False,
            "needs_reply": True,
            "is_important": False,
            "is_read": False,
            "is_starred": False,
            "ai_summary": "Maya is confirming Saturday's Marin Headlands hike at 8:30 AM and inviting you to ramen afterward at 12:30 PM.",
            "ai_key_points_json": json.dumps([
                "Hike planned for Saturday at 8:30 AM (Marin Headlands).",
                "Post-hike ramen with Sam and Jordan at 12:30 PM.",
            ]),
            "ai_deadlines_json": json.dumps(["Saturday 8:30 AM — Trailhead meetup"]),
            "ai_action_items_json": json.dumps(["Reply to Maya confirming Saturday hike and lunch"]),
            "ai_reasoning": "Personal social planning email awaiting confirmation.",
            "received_at": now - timedelta(hours=14),
        },
        {
            "external_id": "demo-106",
            "source": "demo",
            "folder": "inbox",
            "sender_name": "GitHub",
            "sender_email": "notifications@github.com",
            "recipient_email": user_email,
            "subject": "[mailmind-ai/core] PR #142: Add OAuth token refresh & pytest coverage",
            "snippet": "dev-alex requested your review on pull request #142: Implemented encrypted token rotation and added 18 unit tests...",
            "body": (
                "dev-alex requested your review on mailmind-ai/core#142.\n\n"
                "Summary of changes:\n"
                "- Encrypted OAuth2 refresh tokens via Fernet symmetric encryption\n"
                "- Added retry backoff on Gmail API rate limit (429)\n"
                "- Added 18 pytest integration tests\n\n"
                "CI checks: 18/18 passed."
            ),
            "category": "Work",
            "priority": "Medium",
            "is_urgent": False,
            "needs_reply": False,
            "is_important": False,
            "is_read": True,
            "is_starred": False,
            "ai_summary": "Alex requested a code review on PR #142 covering OAuth token encryption, Gmail 429 retry logic, and 18 passing tests.",
            "ai_key_points_json": json.dumps([
                "PR #142 adds Fernet token encryption and Gmail API retry backoff.",
                "All 18 CI pytest checks passed.",
            ]),
            "ai_deadlines_json": json.dumps([]),
            "ai_action_items_json": json.dumps(["Review and approve PR #142 on GitHub"]),
            "ai_reasoning": "Engineering pull request notification requiring routine code review.",
            "received_at": now - timedelta(days=1, hours=2),
        },
        {
            "external_id": "demo-107",
            "source": "demo",
            "folder": "inbox",
            "sender_name": "LinkedIn",
            "sender_email": "messages-noreply@linkedin.com",
            "recipient_email": user_email,
            "subject": "You appeared in 24 searches this week + 3 new connection requests",
            "snippet": "See who viewed your profile and connect with founders and AI engineers in your network...",
            "body": (
                "Weekly Network Digest:\n"
                "- 24 search appearances this week (+18% vs last week)\n"
                "- 3 pending connection invitations from AI product leaders\n"
                "- Trending discussion: Designing human-in-the-loop AI agents"
            ),
            "category": "Social",
            "priority": "Low",
            "is_urgent": False,
            "needs_reply": False,
            "is_important": False,
            "is_read": True,
            "is_starred": False,
            "ai_summary": "Weekly LinkedIn digest noting 24 profile searches and 3 pending connection invitations.",
            "ai_key_points_json": json.dumps([
                "24 search appearances (+18%).",
                "3 new connection requests waiting.",
            ]),
            "ai_deadlines_json": json.dumps([]),
            "ai_action_items_json": json.dumps([]),
            "ai_reasoning": "Low-priority automated social network digest.",
            "received_at": now - timedelta(days=1, hours=8),
        },
        {
            "external_id": "demo-108",
            "source": "demo",
            "folder": "inbox",
            "sender_name": "Figma Cloud Deals",
            "sender_email": "offers@mail.designgear.co",
            "recipient_email": user_email,
            "subject": "Black Friday Week: 40% Off Ergonomic Studio Desks & Monitors",
            "snippet": "Upgrade your home office setup with exclusive Cyber Week bundles ending Sunday night...",
            "body": (
                "Cyber Week Early Access!\n\n"
                "Take 40% off standing desks, monitor arms, and mechanical keyboards through Sunday midnight. "
                "Use code STUDIO40 at checkout."
            ),
            "category": "Promotions",
            "priority": "Low",
            "is_urgent": False,
            "needs_reply": False,
            "is_important": False,
            "is_read": True,
            "is_starred": False,
            "ai_summary": "Promotional offer for 40% off office furniture using code STUDIO40 through Sunday.",
            "ai_key_points_json": json.dumps(["40% off office equipment through Sunday with code STUDIO40."]),
            "ai_deadlines_json": json.dumps([]),
            "ai_action_items_json": json.dumps([]),
            "ai_reasoning": "Marketing newsletter classified under Promotions with Low priority.",
            "received_at": now - timedelta(days=2),
        },
        {
            "external_id": "demo-109",
            "source": "demo",
            "folder": "inbox",
            "sender_name": "Prize Notification Center",
            "sender_email": "winner-claim@x99-rewards-fast.biz",
            "recipient_email": user_email,
            "subject": "CONGRATULATIONS!! Claim Your $2,500 Gift Card Immediately!!!",
            "snippet": "Click here now to verify your bank routing details within 15 minutes to unlock your guaranteed reward...",
            "body": (
                "FINAL NOTICE: You have been randomly selected to receive a $2,500 reward! "
                "Click this urgent verification link and submit your banking details within 15 minutes before your claim expires."
            ),
            "category": "Spam",
            "priority": "Low",
            "is_urgent": False,
            "needs_reply": False,
            "is_important": False,
            "is_read": False,
            "is_starred": False,
            "ai_summary": "Suspicious phishing/spam email requesting banking details to claim a fake $2,500 prize.",
            "ai_key_points_json": json.dumps(["High phishing indicators: urgent prize claim and bank detail request."]),
            "ai_deadlines_json": json.dumps([]),
            "ai_action_items_json": json.dumps(["Do not click links; delete or ignore safely."]),
            "ai_reasoning": "Flagged as Spam due to phishing patterns (guaranteed prize + request for bank details).",
            "received_at": now - timedelta(days=2, hours=5),
        },
        {
            "external_id": "demo-110",
            "source": "demo",
            "folder": "sent",
            "sender_name": "You (Demo User)",
            "sender_email": user_email,
            "recipient_email": "onboarding@acme-cloud.io",
            "subject": "Re: Team Workspace Onboarding Schedule",
            "snippet": "Thanks! Confirmed for Thursday at 11:00 AM PST with the product and security leads.",
            "body": (
                "Hi team,\n\n"
                "Confirmed for Thursday at 11:00 AM PST. I've shared the agenda with both product and security leads.\n\n"
                "Best,\nAlex Morgan"
            ),
            "category": "Work",
            "priority": "Low",
            "is_urgent": False,
            "needs_reply": False,
            "is_important": False,
            "is_read": True,
            "is_starred": False,
            "ai_summary": "Sent confirmation for Thursday's 11:00 AM PST onboarding session.",
            "ai_key_points_json": json.dumps(["Confirmed Thursday 11:00 AM PST onboarding meeting."]),
            "ai_deadlines_json": json.dumps([]),
            "ai_action_items_json": json.dumps([]),
            "ai_reasoning": "Outgoing sent confirmation message.",
            "received_at": now - timedelta(days=1, hours=12),
        },
        {
            "external_id": "demo-111",
            "source": "demo",
            "folder": "archived",
            "sender_name": "AWS Events",
            "sender_email": "events@aws.amazon.com",
            "recipient_email": user_email,
            "subject": "Your Registration Confirmation: Serverless AI Summit",
            "snippet": "Thank you for registering. Your digital pass and calendar invite are attached.",
            "body": (
                "Hello,\n\n"
                "Your registration for the Serverless AI Summit is confirmed. Sessions will be available on-demand for 30 days after the event."
            ),
            "category": "Work",
            "priority": "Low",
            "is_urgent": False,
            "needs_reply": False,
            "is_important": False,
            "is_read": True,
            "is_starred": False,
            "ai_summary": "Archived confirmation for the Serverless AI Summit digital pass.",
            "ai_key_points_json": json.dumps(["Event registration confirmed with 30-day on-demand access."]),
            "ai_deadlines_json": json.dumps([]),
            "ai_action_items_json": json.dumps([]),
            "ai_reasoning": "Archived informational event confirmation.",
            "received_at": now - timedelta(days=4),
        },
    ]


def seed_demo_data_for_user(db: Session, user_id: int, user_email: str) -> None:
    existing_count = db.query(Email).filter(Email.user_id == user_id).count()
    if existing_count > 0:
        return

    for item in build_demo_emails(user_email):
        db.add(Email(user_id=user_id, **item))

    # Add a starter draft so Drafts view is immediately useful
    db.add(
        Draft(
            user_id=user_id,
            recipient_email="elena.rostova@acme-cloud.io",
            subject="Re: Q4 Production Architecture Sign-off",
            body=(
                "Hi Elena,\n\n"
                "I've reviewed the PostgreSQL failover SLA benchmarks and verified our OAuth token encryption settings. "
                "Both items meet compliance requirements—consider this my sign-off for Friday's v3.2 release.\n\n"
                "Best regards,\nAlex"
            ),
            tone="Professional",
        )
    )
    db.commit()
