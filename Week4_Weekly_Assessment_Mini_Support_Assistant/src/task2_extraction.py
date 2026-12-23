from pydantic import BaseModel, Field, ValidationError
from .llm import chat_json

class TicketInfo(BaseModel):
    customer_name: str
    product: str
    issue_type: str
    urgency: int = Field(ge=1, le=5)
    summary: str

def _offline_extract(text: str) -> dict:
    low = text.lower()
    urgency = 5 if any(x in low for x in ["outage", "cannot access", "locked out", "production down"]) else 3
    issue = "billing" if any(x in low for x in ["invoice", "charged", "payment", "refund"]) else ("account" if any(x in low for x in ["password", "login", "account"]) else "technical")
    # Conservative field extraction: identify a leading name when text uses 'Name says' or 'Name reports'.
    import re
    m = re.search(r"([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)\s+(?:says|reports|cannot|asks)", text)
    name = m.group(1) if m else "Unknown"
    return {"customer_name": name, "product": "SupportDesk Pro", "issue_type": issue, "urgency": urgency, "summary": text[:180]}

def extract_ticket(text: str, max_attempts: int = 3) -> dict:
    errors = []
    last_payload = None
    for attempt in range(1, max_attempts + 1):
        payload = chat_json(
            "Extract support ticket details. Return JSON with customer_name, product, issue_type, urgency (integer 1-5), summary. "
            "Correct any validation errors supplied by the user.",
            text if not errors else text + "\nPrevious validation error: " + errors[-1],
        )
        if payload is None:
            payload = _offline_extract(text)
        last_payload = payload
        try:
            item = TicketInfo.model_validate(payload)
            return {"success": True, "attempts": attempt, "data": item.model_dump(), "mode": "openai" if len(errors) or payload != _offline_extract(text) else "offline"}
        except ValidationError as exc:
            errors.append(str(exc))
    return {"success": False, "attempts": max_attempts, "errors": errors, "last_payload": last_payload}
