"""PII protection: detect and mask personal data before it reaches the AI model."""
import re

# Email: something@domain.zone
EMAIL_PATTERN = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")

# Phone: optional "+", then 7+ digits, spaces / dashes / brackets allowed inside
PHONE_PATTERN = re.compile(r"\+?\d[\d\s\-()]{5,}\d")


def detect_pii(text: str) -> dict:
    """Return found PII grouped by type."""
    return {
        "email": EMAIL_PATTERN.findall(text),
        "phone": PHONE_PATTERN.findall(text),
    }


def mask_pii(text: str) -> tuple[str, list[str]]:
    """Mask emails and phones. Returns (masked_text, list_of_detected_types)."""
    detected = []
    if EMAIL_PATTERN.search(text):
        detected.append("email")
        text = EMAIL_PATTERN.sub("[EMAIL]", text)
    if PHONE_PATTERN.search(text):
        detected.append("phone")
        text = PHONE_PATTERN.sub("[PHONE]", text)
    return text, detected
