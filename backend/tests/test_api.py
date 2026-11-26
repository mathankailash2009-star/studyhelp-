import os
import sys
from pathlib import Path

os.environ["DATABASE_URL"] = "sqlite:///./test_mailmind.db"
os.environ["LLM_PROVIDER"] = "demo"

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from fastapi.testclient import TestClient  # noqa: E402
from app.database import Base, engine  # noqa: E402
from app.main import app  # noqa: E402


def setup_module():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


def teardown_module():
    Base.metadata.drop_all(bind=engine)
    db_file = Path("test_mailmind.db")
    if db_file.exists():
        db_file.unlink()


def test_health_and_unauthenticated_guard():
    with TestClient(app) as client:
        res = client.get("/api/health")
        assert res.status_code == 200
        assert res.json()["status"] == "ok"

        unauth = client.get("/api/emails")
        assert unauth.status_code == 401


def test_demo_login_and_inbox_flow():
    with TestClient(app) as client:
        login = client.post("/api/auth/demo-login")
        assert login.status_code == 200
        user_data = login.json()
        assert user_data["is_demo_user"] is True
        assert user_data["gmail_connected"] is False

        inbox = client.get("/api/emails?folder=inbox")
        assert inbox.status_code == 200
        emails = inbox.json()
        assert len(emails) >= 8
        assert emails[0]["is_urgent"] is True

        # Search filter
        search = client.get("/api/emails?folder=inbox&search=Elena")
        assert search.status_code == 200
        assert any("Elena" in e["sender_name"] for e in search.json())


def test_ai_summarize_categorize_smart_reply_and_assistant():
    with TestClient(app) as client:
        client.post("/api/auth/demo-login")
        emails = client.get("/api/emails?folder=inbox").json()
        target_id = emails[0]["id"]

        summary = client.post(f"/api/ai/summarize/{target_id}")
        assert summary.status_code == 200
        assert summary.json()["summary"]
        assert isinstance(summary.json()["deadlines"], list)

        categorized = client.post(f"/api/ai/categorize/{target_id}")
        assert categorized.status_code == 200
        assert categorized.json()["category"] in ("Important", "Work", "Personal", "Promotions", "Social", "Spam")

        reply = client.post(f"/api/ai/smart-reply/{target_id}", json={"style": "Friendly"})
        assert reply.status_code == 200
        reply_data = reply.json()
        assert set(reply_data["all_styles"].keys()) == {"Professional", "Friendly", "Short"}

        insights = client.get("/api/ai/insights")
        assert insights.status_code == 200
        assert insights.json()["is_demo_data"] is True
        assert insights.json()["stats"]["total_received"] >= 8

        assistant = client.post(
            "/api/ai/assistant",
            json={"question": "What deadlines do I have?", "selected_email_id": target_id},
        )
        assert assistant.status_code == 200
        assert assistant.json()["answer"]


def test_send_and_delete_require_confirmation():
    with TestClient(app) as client:
        client.post("/api/auth/demo-login")
        emails = client.get("/api/emails?folder=inbox").json()
        target_id = emails[-1]["id"]

        # Must block sending without confirm_send=True
        blocked_send = client.post(
            "/api/emails/send",
            json={
                "recipient_email": "teammate@example.com",
                "subject": "Test",
                "body": "Hello",
                "confirm_send": False,
            },
        )
        assert blocked_send.status_code == 400

        # Allowed when confirmed
        ok_send = client.post(
            "/api/emails/send",
            json={
                "recipient_email": "teammate@example.com",
                "subject": "Confirmed Test",
                "body": "Confirmed body",
                "confirm_send": True,
            },
        )
        assert ok_send.status_code == 201
        assert ok_send.json()["folder"] == "sent"

        # Must block deleting without confirm_delete=True
        blocked_del = client.request("DELETE", f"/api/emails/{target_id}", json={"confirm_delete": False})
        assert blocked_del.status_code == 400

        ok_del = client.request("DELETE", f"/api/emails/{target_id}", json={"confirm_delete": True})
        assert ok_del.status_code == 200
        assert ok_del.json()["deleted"] is True


def test_register_login_and_gmail_authorization_guard():
    with TestClient(app) as client:
        reg = client.post(
            "/api/auth/register",
            json={
                "email": "security.test@example.com",
                "full_name": "Security Tester",
                "password": "StrongPassword123!",
            },
        )
        assert reg.status_code == 201

        # Cannot sync Gmail without OAuth authorization
        sync_res = client.post("/api/emails/sync")
        assert sync_res.status_code == 403

        logout = client.post("/api/auth/logout")
        assert logout.status_code == 200
        assert client.get("/api/auth/me").status_code == 401
