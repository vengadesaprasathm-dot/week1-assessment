import hashlib
import hmac


def build_signature(raw_body: bytes, secret: str) -> str:
    """Create a SHA-256 HMAC signature for the exact request bytes."""
    digest = hmac.new(secret.encode("utf-8"), raw_body, hashlib.sha256).hexdigest()
    return f"sha256={digest}"


def verify_signature(raw_body: bytes, signature: str, secret: str) -> bool:
    """Return True only when the supplied signature matches the raw body."""
    if not secret or not signature:
        return False

    expected_signature = build_signature(raw_body, secret)
    return hmac.compare_digest(expected_signature, signature.strip())
