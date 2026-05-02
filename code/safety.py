def should_escalate(text, score, risk_flag=False, request_type=None):
    text = text.lower()

    risk_keywords = [
        "fraud", "hack", "unauthorized", "stolen",
        "legal", "lawsuit", "breach", "identity",
        "chargeback", "compromised"
    ]

    if any(k in text for k in risk_keywords):
        return True

    if request_type == "invalid" and score < 0.2:
        return False

    if score < 0.08:
        return True

    return False