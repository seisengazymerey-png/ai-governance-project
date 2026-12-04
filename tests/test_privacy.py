from app.privacy import detect_pii, mask_pii


def test_example_from_assignment():
    text = "My name is John. Contact me at john@example.com or +123456789."
    masked, types = mask_pii(text)
    assert masked == "My name is John. Contact me at [EMAIL] or [PHONE]."
    assert set(types) == {"email", "phone"}


def test_email_masked():
    masked, types = mask_pii("Write to anna.smith@mail.kz please")
    assert "anna.smith@mail.kz" not in masked
    assert "[EMAIL]" in masked
    assert types == ["email"]


def test_phone_formats_masked():
    for phone in ["+7 701 123 45 67", "8-701-123-45-67", "+1 (555) 123-4567"]:
        masked, types = mask_pii(f"Call me: {phone}")
        assert "[PHONE]" in masked
        assert "phone" in types


def test_no_pii_unchanged():
    text = "How do I reset my router?"
    masked, types = mask_pii(text)
    assert masked == text
    assert types == []


def test_detect_pii():
    found = detect_pii("a@b.com and +77011234567")
    assert found["email"] == ["a@b.com"]
    assert len(found["phone"]) == 1


def test_model_receives_masked_text(monkeypatch, tmp_path):
    from app import assistant
    from app.audit_logger import AuditLogger
    sent = {}
    monkeypatch.setattr(assistant, "call_ai_model", lambda p: sent.setdefault("prompt", p))
    assistant.handle_request("My email is x@y.com", AuditLogger(str(tmp_path / "a.log")))
    assert "x@y.com" not in sent["prompt"]
    assert "[EMAIL]" in sent["prompt"]
