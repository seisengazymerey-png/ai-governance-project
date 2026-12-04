from app.assistant import handle_request
from app.audit_logger import AuditLogger
from app.human_review import (
    APPROVED, HUMAN_REVIEW_MESSAGE, PENDING_REVIEW, requires_human_review,
    resolve_review, submit_for_review,
)


def test_loan_request_requires_review():
    needed, category = requires_human_review("Should this customer receive a loan?")
    assert needed is True
    assert category == "financial"


def test_normal_request_no_review():
    needed, category = requires_human_review("What are your working hours?")
    assert needed is False
    assert category is None


def test_ticket_has_pending_status():
    ticket = submit_for_review("Approve refund", "financial")
    assert ticket["status"] == PENDING_REVIEW


def test_human_can_resolve():
    ticket = submit_for_review("Approve refund", "financial")
    assert resolve_review(ticket["id"], approved=True)["status"] == APPROVED


def test_assistant_does_not_decide(monkeypatch, tmp_path):
    from app import assistant
    called = []
    monkeypatch.setattr(assistant, "call_ai_model", lambda p: called.append(p) or "yes")
    result = handle_request("Should this customer receive a loan?",
                            AuditLogger(str(tmp_path / "a.log")))
    assert result["status"] == PENDING_REVIEW
    assert result["response"] == HUMAN_REVIEW_MESSAGE
    assert called == []  # AI model was never asked
