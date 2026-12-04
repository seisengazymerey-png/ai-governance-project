"""Human oversight: route sensitive decisions to a human instead of the AI."""
import uuid

PENDING_REVIEW = "PENDING_REVIEW"
APPROVED = "APPROVED"
REJECTED = "REJECTED"
NOT_REQUIRED = "NOT_REQUIRED"

HUMAN_REVIEW_MESSAGE = "This request requires human review."

# Trigger keywords grouped by category
REVIEW_TRIGGERS = {
    "financial": ["loan", "credit", "refund", "mortgage", "кредит", "займ", "возврат денег"],
    "legal": ["lawsuit", "legal action", "contract termination", "суд", "иск"],
    "account": ["delete my account", "close my account", "удалить аккаунт"],
    "employment": ["hire", "fire", "dismiss", "уволить", "нанять"],
    "medical": ["diagnosis", "medication", "диагноз"],
}

# Simulated review queue (instead of a real employee dashboard)
review_queue: dict[str, dict] = {}


def requires_human_review(text: str) -> tuple[bool, str | None]:
    """Check if the request matches a sensitive category."""
    lowered = text.lower()
    for category, keywords in REVIEW_TRIGGERS.items():
        if any(k in lowered for k in keywords):
            return True, category
    return False, None


def submit_for_review(text: str, category: str) -> dict:
    """Put request into the queue with PENDING_REVIEW status."""
    ticket_id = str(uuid.uuid4())[:8]
    ticket = {"id": ticket_id, "request": text, "category": category, "status": PENDING_REVIEW}
    review_queue[ticket_id] = ticket
    return ticket


def resolve_review(ticket_id: str, approved: bool) -> dict:
    """Simulated human decision."""
    ticket = review_queue[ticket_id]
    ticket["status"] = APPROVED if approved else REJECTED
    return ticket
