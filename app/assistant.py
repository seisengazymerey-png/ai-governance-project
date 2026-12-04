"""AI customer support assistant with governance controls."""
import os

from app.audit_logger import (
    AI_RESPONSE_GENERATED, GOVERNANCE_CONTROL_TRIGGERED, HUMAN_REVIEW_REQUESTED,
    PII_MASKED, REQUEST_RECEIVED, AuditLogger,
)
from app.human_review import HUMAN_REVIEW_MESSAGE, requires_human_review, submit_for_review
from app.privacy import mask_pii

AI_DISCLAIMER = "[AI-generated response] "


def call_ai_model(prompt: str) -> str:
    """Real model if OPENAI_API_KEY is set, otherwise a simple mock (for tests/CI)."""
    if os.getenv("OPENAI_API_KEY"):
        from openai import OpenAI
        client = OpenAI()
        result = client.chat.completions.create(
            model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            messages=[
                {"role": "system", "content": "You are a polite customer support assistant."},
                {"role": "user", "content": prompt},
            ],
        )
        return result.choices[0].message.content
    return f"Thank you for your message. Our support team received: '{prompt}'"


def handle_request(user_input: str, logger: AuditLogger | None = None) -> dict:
    logger = logger or AuditLogger()
    logger.log(REQUEST_RECEIVED, {"length": len(user_input)})

    # 1. Privacy control
    masked, pii_types = mask_pii(user_input)
    if pii_types:
        logger.log(PII_MASKED, {"pii_types": pii_types})
        logger.log(GOVERNANCE_CONTROL_TRIGGERED, {"control": "pii_masking"})

    # 2. Human oversight control
    needs_review, category = requires_human_review(masked)
    if needs_review:
        ticket = submit_for_review(masked, category)
        logger.log(HUMAN_REVIEW_REQUESTED, {"ticket_id": ticket["id"], "category": category})
        logger.log(GOVERNANCE_CONTROL_TRIGGERED, {"control": "human_review"})
        return {"status": ticket["status"], "response": HUMAN_REVIEW_MESSAGE,
                "ticket_id": ticket["id"], "masked_input": masked}

    # 3. AI response (model only sees the masked text)
    answer = AI_DISCLAIMER + call_ai_model(masked)
    logger.log(AI_RESPONSE_GENERATED, {"response_length": len(answer)})
    return {"status": "ANSWERED", "response": answer, "masked_input": masked}


if __name__ == "__main__":
    print("Support assistant. Type 'exit' to quit.")
    while True:
        text = input("You: ")
        if text.strip().lower() == "exit":
            break
        result = handle_request(text)
        print(f"Bot ({result['status']}): {result['response']}")
