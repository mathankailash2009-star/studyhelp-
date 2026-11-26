from typing import Optional
from fastapi import APIRouter, Cookie, Depends, HTTPException, Query, Response, status
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from app.config import get_settings
from app.database import get_db
from app.models import Email, OAuthToken, User
from app.schemas import LoginRequest, RegisterRequest, UserOut
from app.security import (
    create_oauth_state,
    create_session_token,
    hash_password,
    verify_oauth_state,
    verify_password,
    verify_session_token,
)
from app.seed_data import seed_demo_data_for_user
from app.services.gmail_service import (
    GMAIL_SCOPES,
    build_google_auth_url,
    exchange_code_for_tokens,
    fetch_google_userinfo,
    store_google_tokens,
    sync_gmail_messages,
)

router = APIRouter(prefix="/api/auth", tags=["auth"])
SESSION_COOKIE_NAME = "mailmind_session"


def _make_initials(name: str) -> str:
    parts = [p[0].upper() for p in name.strip().split() if p]
    return "".join(parts[:2]) or "MM"


def _serialize_user(user: User) -> UserOut:
    settings = get_settings()
    return UserOut(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        avatar_initials=user.avatar_initials,
        is_demo_user=user.is_demo_user,
        gmail_connected=user.gmail_connected,
        gmail_email=user.gmail_email,
        ai_mode=settings.active_llm_mode,
        oauth_configured=settings.has_google_oauth,
    )


def _set_session_cookie(response: Response, user_id: int) -> None:
    token = create_session_token(user_id)
    response.set_cookie(
        key=SESSION_COOKIE_NAME,
        value=token,
        httponly=True,
        samesite="lax",
        secure=False,  # Set True behind HTTPS in production
        max_age=60 * 60 * 24 * 7,
        path="/",
    )


def get_current_user(
    db: Session = Depends(get_db),
    session_cookie: Optional[str] = Cookie(default=None, alias=SESSION_COOKIE_NAME),
) -> User:
    user_id = verify_session_token(session_cookie or "")
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required. Please sign in or enter Demo Mode.",
        )
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Session user not found.")
    return user


@router.get("/me", response_model=UserOut)
def get_me(user: User = Depends(get_current_user)):
    return _serialize_user(user)


@router.post("/demo-login", response_model=UserOut)
def demo_login(response: Response, db: Session = Depends(get_db)):
    demo_email = "alex.morgan@demo.mailmind.ai"
    user = db.query(User).filter(User.email == demo_email).first()
    if not user:
        user = User(
            email=demo_email,
            full_name="Alex Morgan",
            password_hash=hash_password("DemoUser-NotUsedForRealAuth!"),
            avatar_initials="AM",
            is_demo_user=True,
            gmail_connected=False,
        )
        db.add(user)
        db.commit()
        db.refresh(user)

    seed_demo_data_for_user(db, user.id, user.email)
    _set_session_cookie(response, user.id)
    return _serialize_user(user)


@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, response: Response, db: Session = Depends(get_db)):
    normalized_email = payload.email.lower().strip()
    existing = db.query(User).filter(User.email == normalized_email).first()
    if existing:
        raise HTTPException(status_code=409, detail="An account with this email already exists.")

    user = User(
        email=normalized_email,
        full_name=payload.full_name.strip(),
        password_hash=hash_password(payload.password),
        avatar_initials=_make_initials(payload.full_name),
        is_demo_user=False,
        gmail_connected=False,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    _set_session_cookie(response, user.id)
    return _serialize_user(user)


@router.post("/login", response_model=UserOut)
def login(payload: LoginRequest, response: Response, db: Session = Depends(get_db)):
    normalized_email = payload.email.lower().strip()
    user = db.query(User).filter(User.email == normalized_email).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password.")

    _set_session_cookie(response, user.id)
    return _serialize_user(user)


@router.post("/logout")
def logout(response: Response):
    response.delete_cookie(key=SESSION_COOKIE_NAME, path="/")
    return {"message": "Logged out successfully."}


@router.get("/google/url")
def get_google_oauth_url(user: User = Depends(get_current_user)):
    settings = get_settings()
    if not settings.has_google_oauth:
        return {
            "configured": False,
            "auth_url": None,
            "scopes": GMAIL_SCOPES,
            "message": (
                "Google OAuth credentials (GOOGLE_CLIENT_ID / GOOGLE_CLIENT_SECRET) are not configured on the server. "
                "Add them to backend/.env to connect a real Gmail account. MailMind AI never accesses Gmail without OAuth authorization."
            ),
        }
    state = create_oauth_state(user.id)
    return {
        "configured": True,
        "auth_url": build_google_auth_url(state),
        "scopes": GMAIL_SCOPES,
    }


@router.get("/google/callback")
async def google_oauth_callback(
    code: Optional[str] = Query(default=None),
    state: Optional[str] = Query(default=None),
    error: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
):
    settings = get_settings()
    if error:
        return RedirectResponse(url=f"{settings.frontend_url}?gmail_error={error}")
    if not code or not state:
        return RedirectResponse(url=f"{settings.frontend_url}?gmail_error=missing_code_or_state")

    user_id = verify_oauth_state(state)
    if not user_id:
        return RedirectResponse(url=f"{settings.frontend_url}?gmail_error=invalid_oauth_state")

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return RedirectResponse(url=f"{settings.frontend_url}?gmail_error=user_not_found")

    try:
        tokens = await exchange_code_for_tokens(code)
        userinfo = await fetch_google_userinfo(tokens["access_token"])
        gmail_email = userinfo.get("email", user.email)
        store_google_tokens(db, user, tokens, gmail_email)
        await sync_gmail_messages(db, user, max_results=15)
    except Exception:
        return RedirectResponse(url=f"{settings.frontend_url}?gmail_error=oauth_exchange_failed")

    return RedirectResponse(url=f"{settings.frontend_url}?gmail_connected=1")


@router.post("/google/disconnect", response_model=UserOut)
def disconnect_gmail(
    purge_synced: bool = Query(default=False),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    db.query(OAuthToken).filter(OAuthToken.user_id == user.id, OAuthToken.provider == "google").delete()
    if purge_synced:
        db.query(Email).filter(Email.user_id == user.id, Email.source == "gmail").delete()
    user.gmail_connected = False
    user.gmail_email = None
    db.commit()
    db.refresh(user)
    return _serialize_user(user)
