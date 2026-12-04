"""Audit logging: write AI-related events as JSON lines with timestamps."""
import json
import os
import re
from datetime import datetime, timezone

REQUEST_RECEIVED = "REQUEST_RECEIVED"
PII_MASKED = "PII_MASKED"
HUMAN_REVIEW_REQUESTED = "HUMAN_REVIEW_REQUESTED"
AI_RESPONSE_GENERATED = "AI_RESPONSE_GENERATED"
GOVERNANCE_CONTROL_TRIGGERED = "GOVERNANCE_CONTROL_TRIGGERED"

DEFAULT_LOG = os.getenv("AUDIT_LOG_FILE", "logs/audit.log")

# Keys and values that must never be stored
SENSITIVE_KEYS = {"password", "api_key", "token", "secret", "authorization"}
SECRET_VALUE = re.compile(r"(sk-[A-Za-z0-9]{10,}|ghp_[A-Za-z0-9]{10,}|Bearer\s+\S+)")


def _clean(details: dict) -> dict:
    clean = {}
    for key, value in details.items():
        if key.lower() in SENSITIVE_KEYS:
            clean[key] = "[REDACTED]"
        elif isinstance(value, str):
            clean[key] = SECRET_VALUE.sub("[REDACTED]", value)
        else:
            clean[key] = value
    return clean


class AuditLogger:
    def __init__(self, log_file: str = DEFAULT_LOG):
        self.log_file = log_file
        folder = os.path.dirname(log_file)
        if folder:
            os.makedirs(folder, exist_ok=True)

    def log(self, event_type: str, details: dict | None = None) -> dict:
        event = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "event_type": event_type,
            "details": _clean(details or {}),
        }
        with open(self.log_file, "a", encoding="utf-8") as f:
            f.write(json.dumps(event, ensure_ascii=False) + "\n")
        return event

    def read_events(self) -> list[dict]:
        if not os.path.exists(self.log_file):
            return []
        with open(self.log_file, encoding="utf-8") as f:
            return [json.loads(line) for line in f if line.strip()]
