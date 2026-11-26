import hashlib
import secrets
from typing import Optional, Tuple
from app.extensions import token_serializer

# Unambiguous alphabet: excludes 0, O, 1, I to avoid visual confusion
ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
HEX_ALPHABET = "0123456789ABCDEF"


def generate_room_code(length: int = 8) -> str:
    """Generate an unguessable, human-readable private room code."""
    return "".join(secrets.choice(ALPHABET) for _ in range(length))


def generate_room_id() -> str:
    """Generate a high-entropy internal room ID."""
    return secrets.token_urlsafe(16)


def generate_guest_alias() -> str:
    """Generate an anonymous guest alias, e.g. Guest-4F2A."""
    suffix = "".join(secrets.choice(HEX_ALPHABET) for _ in range(4))
    return f"Guest-{suffix}"


def generate_session_token(session_id: str, alias: str) -> str:
    """Create a signed anonymous session token."""
    if not token_serializer:
        return f"{session_id}.{alias}"
    return token_serializer.dumps({"sid": session_id, "alias": alias})


def verify_session_token(token: str, max_age: int = 3600) -> Optional[Tuple[str, str]]:
    """Verify signed session token and return (session_id, alias) or None."""
    if not token or not token_serializer:
        return None
    try:
        data = token_serializer.loads(token, max_age=max_age)
        return data.get("sid"), data.get("alias")
    except Exception:
        return None


def hash_ip(ip: str, salt: Optional[str] = None) -> str:
    """Create a truncated privacy-safe salted hash of an IP address."""
    if not ip:
        return "anonymous"
    if salt is None:
        try:
            from flask import current_app
            salt = current_app.config.get("SECRET_KEY", "veilo_privacy_salt")
        except Exception:
            salt = "veilo_privacy_salt"
    return hashlib.sha256((salt + ip).encode("utf-8")).hexdigest()[:12]


def get_client_ip_hash() -> str:
    """Get anonymized hashed IP of current request."""
    try:
        from flask import current_app, request
        ip = request.headers.get("X-Forwarded-For", request.remote_addr or "")
        if current_app and current_app.config.get("TESTING") and not ip:
            ip = f"test_{getattr(request, 'sid', 'mock')}"
        if "," in ip:
            ip = ip.split(",")[0].strip()
        return hash_ip(ip)
    except Exception:
        return "anonymous"
