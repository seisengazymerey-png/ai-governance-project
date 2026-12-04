from app.assistant import handle_request
from app.audit_logger import (
    AI_RESPONSE_GENERATED, GOVERNANCE_CONTROL_TRIGGERED, HUMAN_REVIEW_REQUESTED,
    PII_MASKED, REQUEST_RECEIVED, AuditLogger,
)


def types_of(logger):
    return [e["event_type"] for e in logger.read_events()]


def test_event_has_timestamp_and_type(tmp_path):
    logger = AuditLogger(str(tmp_path / "a.log"))
    event = logger.log(REQUEST_RECEIVED)
    assert "timestamp" in event and event["event_type"] == REQUEST_RECEIVED


def test_normal_flow_events(tmp_path):
    logger = AuditLogger(str(tmp_path / "a.log"))
    handle_request("What are your working hours?", logger)
    assert types_of(logger) == [REQUEST_RECEIVED, AI_RESPONSE_GENERATED]


def test_pii_flow_events(tmp_path):
    logger = AuditLogger(str(tmp_path / "a.log"))
    handle_request("My email is a@b.com", logger)
    t = types_of(logger)
    assert PII_MASKED in t and GOVERNANCE_CONTROL_TRIGGERED in t


def test_review_flow_events(tmp_path):
    logger = AuditLogger(str(tmp_path / "a.log"))
    handle_request("Should this customer receive a loan?", logger)
    t = types_of(logger)
    assert HUMAN_REVIEW_REQUESTED in t
    assert AI_RESPONSE_GENERATED not in t


def test_no_secrets_or_pii_in_log(tmp_path):
    path = tmp_path / "a.log"
    logger = AuditLogger(str(path))
    logger.log(REQUEST_RECEIVED, {"api_key": "sk-abcdefghijklmnop", "password": "qwerty",
                                  "note": "token Bearer abc.def"})
    handle_request("Contact me at john@example.com", logger)
    content = path.read_text()
    for secret in ["sk-abcdefghijklmnop", "qwerty", "abc.def", "john@example.com"]:
        assert secret not in content
