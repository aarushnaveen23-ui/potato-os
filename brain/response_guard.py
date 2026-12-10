import re

_ACTION_CLAIM=re.compile(r"\b(i have|i've|i just) (opened|changed|deleted|moved|installed|launched)\b",re.I)

def contains_unverified_action_claim(text):
    return bool(_ACTION_CLAIM.search(str(text or "")))

def make_honest(text):
    value=str(text or "").strip()
    if contains_unverified_action_claim(value):
        return "I can help with that, but I have not performed the PC action. Use the PC Controls panel and confirm the action first."
    return value
