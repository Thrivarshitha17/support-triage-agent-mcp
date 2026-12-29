"""Core logic for the Customer Support Triage Agent.

Pure Python, no dependencies. Every decision is keyword-based and
traceable, so each result can be explained in an interview.
"""
import re

INTENT_KEYWORDS = {
    "billing": ["refund", "charged", "invoice", "payment", "bill", "price"],
    "technical": ["error", "crash", "bug", "not working", "login", "password"],
    "account": ["account", "profile", "email change", "delete my", "subscription"],
    "delivery": ["delivery", "shipping", "order status", "package", "tracking"],
}

KNOWLEDGE_BASE = {
    "billing": "Refunds are processed to the original payment method within 5-7 business days after approval.",
    "technical": "For login errors, reset the password from the sign-in page and clear the browser cache before retrying.",
    "account": "Account email and profile details can be updated from Settings > Profile after identity verification.",
    "delivery": "Order status and tracking are available from Orders > Track; delivery estimates update after dispatch.",
    "general": "A support specialist will review this request and reply with the next steps.",
}

URGENT_WORDS = ["urgent", "immediately", "fraud", "unauthorized", "legal", "angry", "worst"]


def classify_intent(message: str) -> dict:
    text = message.lower()
    scores = {}
    for intent, words in INTENT_KEYWORDS.items():
        scores[intent] = sum(1 for w in words if re.search(r"\b" + re.escape(w) + r"\b", text))
    best = max(scores, key=scores.get)
    if scores[best] == 0:
        best = "general"
    total = sum(scores.values())
    confidence = round(scores[best] / total, 2) if total else 0.0
    return {"intent": best, "confidence": confidence, "scores": scores}


def search_knowledge_base(intent: str) -> dict:
    return {"intent": intent, "article": KNOWLEDGE_BASE.get(intent, KNOWLEDGE_BASE["general"])}


def draft_reply(message: str, intent: str) -> dict:
    article = KNOWLEDGE_BASE.get(intent, KNOWLEDGE_BASE["general"])
    reply = (
        "Hello, thank you for reaching out. "
        f"Based on your message, this looks like a {intent} request. {article} "
        "Please reply if this does not resolve your issue."
    )
    return {"draft_reply": reply}


def decide_escalation(message: str, confidence: float) -> dict:
    text = message.lower()
    urgent = [w for w in URGENT_WORDS if w in text]
    escalate = bool(urgent) or confidence < 0.5
    reason = (
        f"Urgent/sensitive words found: {', '.join(urgent)}" if urgent
        else "Low classification confidence" if confidence < 0.5
        else "Confident classification, standard handling"
    )
    return {"escalate_to_human": escalate, "reason": reason}


def summarize_ticket(message: str, intent: str, escalate: bool) -> dict:
    first_sentence = re.split(r"[.!?]", message.strip())[0][:120]
    return {
        "summary": first_sentence,
        "intent": intent,
        "priority": "high" if escalate else "normal",
    }
