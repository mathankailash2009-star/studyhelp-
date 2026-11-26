import base64
import hashlib
import hmac
import secrets
from typing import Optional

from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer

from app.config import get_settings


def hash_password(password: str) -> str:
    """Hash a password using PBKDF2-HMAC-SHA256 with a random 16-byte salt."""
    salt = secrets.token_bytes(16)
    derived = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 210_000)
    return f"pbkdf2_sha256${base64.b64encode(salt).decode()}${base64.b64encode(derived).decode()}"


def verify_password(password: str, stored_hash: str) -> bool:
    """Constant-time verification of PBKDF2-HMAC-SHA256 password hash."""
    try:
        algorithm, salt_b64, hash_b64 = stored_hash.split("$", 2)
        if algorithm != "pbkdf2_sha256":
            return False
        salt = base64.b64decode(salt_b64.encode())
        expected = base64.b64decode(hash_b64.encode())
        actual = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 210_000)
        return hmac.compare_digest(actual, expected)
    except Exception:
        return False


def create_session_token(user_id: int) -> str:
    settings = get_settings()
    serializer = URLSafeTimedSerializer(settings.secret_key, salt="studyhelp-session")
    return serializer.dumps({"uid": user_id})


def verify_session_token(token: str, max_age_seconds: int = 60 * 60 * 24 * 14) -> Optional[int]:
    if not token:
        return None
    settings = get_settings()
    serializer = URLSafeTimedSerializer(settings.secret_key, salt="studyhelp-session")
    try:
        data = serializer.loads(token, max_age=max_age_seconds)
        uid = data.get("uid")
        return int(uid) if uid is not None else None
    except (BadSignature, SignatureExpired, ValueError, TypeError):
        return None


def create_companion_pairing_token(user_id: int) -> str:
    """Short-lived signed token so the native Android Focus Companion can authenticate."""
    settings = get_settings()
    serializer = URLSafeTimedSerializer(settings.secret_key, salt="studyhelp-android-companion")
    return serializer.dumps({"uid": user_id, "nonce": secrets.token_urlsafe(8)})


def verify_companion_pairing_token(token: str, max_age_seconds: int = 60 * 60 * 24 * 30) -> Optional[int]:
    if not token:
        return None
    settings = get_settings()
    serializer = URLSafeTimedSerializer(settings.secret_key, salt="studyhelp-android-companion")
    try:
        data = serializer.loads(token, max_age=max_age_seconds)
        uid = data.get("uid")
        return int(uid) if uid is not None else None
    except (BadSignature, SignatureExpired, ValueError, TypeError):
        return None
