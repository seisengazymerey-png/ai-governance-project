# AI Governance Project — Laboratory Work 7

AI customer support assistant with governance controls:

- **PII protection** — `app/privacy.py`
- **Human oversight** — `app/human_review.py`
- **Audit logging** — `app/audit_logger.py`
- **Risk register and policy** — `governance/`
- **CI checks** — `.github/workflows/governance-checks.yml`

## Run

```bash
pip install -r requirements.txt
python -m app.assistant      # interactive chat (mock AI without OPENAI_API_KEY)
pytest -v                    # all tests
```

Set `OPENAI_API_KEY` to use a real model. Without it, a mock answer is returned.

## Demo requests

| Input | Result |
|---|---|
| `Contact me at john@example.com or +123456789` | model sees `[EMAIL]` and `[PHONE]` |
| `Should this customer receive a loan?` | `PENDING_REVIEW`, "This request requires human review." |
| `What are your working hours?` | normal AI answer |

Audit log: `logs/audit.log`.
