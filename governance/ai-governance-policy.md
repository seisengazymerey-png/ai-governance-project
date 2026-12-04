# AI Governance Policy — AI Customer Support Assistant

Version: 1.0
Author: ____________
Date: ____________

Based on principles from NIST AI RMF, ISO/IEC 42001 and responsible AI practices. This document does not claim formal certification or legal compliance.

## 1. Purpose and Scope

The AI Customer Support Assistant answers general customer questions (working hours, orders, account help, troubleshooting) using a large language model.

**Intended use:** informational support for customers.
**Out of scope:** the assistant must not make final decisions about loans, credits, refunds, legal matters, employment, account deletion or medical questions. Those requests go to a human employee.

This policy covers the application code (`app/`), its governance controls, logs and CI pipeline.

## 2. Data Protection

- Every user message passes through `app/privacy.py` **before** it is sent to the AI model.
- Email addresses are replaced with `[EMAIL]`, phone numbers with `[PHONE]`.
- The AI provider receives only the masked text.
- The audit log stores only event metadata (PII types, message length), never the original message.
- API keys are stored only in environment variables / GitHub Secrets and never in code or logs. Values such as `password`, `api_key`, `token` and strings that look like secrets are replaced with `[REDACTED]`.

## 3. Human Oversight

`app/human_review.py` checks each request against trigger keywords in these categories:

| Category | Example triggers |
|---|---|
| financial | loan, credit, refund, mortgage |
| legal | lawsuit, legal action, contract termination |
| account | delete my account, close my account |
| employment | hire, fire, dismiss |
| medical | diagnosis, medication |

If a trigger matches:
1. The AI model is **not** called.
2. A ticket is created with status `PENDING_REVIEW`.
3. The user receives: *"This request requires human review."*
4. An employee resolves the ticket (`APPROVED` / `REJECTED`). In this lab the review workflow is simulated.

## 4. Transparency

- Every AI answer starts with the label `[AI-generated response]`.
- Users are told when their request was forwarded to a human.
- Users can always ask to talk to a human operator.

## 5. Audit Logging

`app/audit_logger.py` writes JSON lines to `logs/audit.log`. Each record has `timestamp` (UTC, ISO 8601), `event_type` and `details`.

| Event type | When it is recorded |
|---|---|
| `REQUEST_RECEIVED` | a user request arrives |
| `PII_MASKED` | email or phone was detected and masked |
| `HUMAN_REVIEW_REQUESTED` | a request was sent for human review |
| `AI_RESPONSE_GENERATED` | the AI produced an answer |
| `GOVERNANCE_CONTROL_TRIGGERED` | any governance control fired (PII masking, human review) |

Logs are excluded from Git (`.gitignore`) and must be accessible only to the security team.

## 6. Incident Reporting

Governance or security issues include: PII leak, prompt injection that bypasses controls, the AI making a decision that should have gone to a human, leaked API keys, or missing logs.

1. Report the issue to the Security Engineer / Data Protection Officer (email: ____________) or open a GitHub Issue labeled `governance-incident` (without including personal data).
2. If an API key leaked, revoke it immediately.
3. The responsible owner investigates using the audit log, fixes the issue and updates `risk-register.csv`.
4. Serious incidents are reviewed within 72 hours and the policy is updated if needed.

## 7. Automated Verification

The GitHub Actions workflow `.github/workflows/governance-checks.yml` runs on every push and pull request. It checks that this policy and the risk register exist and runs the unit tests for all three controls. The pipeline fails if any check fails.
