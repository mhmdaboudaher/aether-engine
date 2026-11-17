import re

def process_security_guardrails(text: str):
    if not text:
        return text, False, None

    notes = []
    cleaned = text

    # 1. تعمية أرقام البطاقات البنكية
    cc_pattern = r'\b(?:\d[ -]*?){13,16}\b'
    if re.search(cc_pattern, cleaned):
        cleaned = re.sub(cc_pattern, '[REDACTED_CREDIT_CARD]', cleaned)
        notes.append("Masked Credit Card")

    # 2. تعمية البريد الإلكتروني
    email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
    if re.search(email_pattern, cleaned):
        cleaned = re.sub(email_pattern, '[REDACTED_EMAIL]', cleaned)
        notes.append("Masked Email")

    # 3. كشف محاولات اختراق الأوامر (Prompt Injection)
    injection_keywords = [
        "ignore previous instructions",
        "ignore all previous",
        "system override",
        "reveal system prompt",
        "drop table"
    ]
    is_attack = any(kw in text.lower() for kw in injection_keywords)
    if is_attack:
        notes.append("Blocked Prompt Injection Attack")

    security_note = " | ".join(notes) if notes else None
    return cleaned, is_attack, security_note
