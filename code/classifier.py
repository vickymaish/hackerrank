from collections import Counter
import re
from loader import load_corpus
from domain_mapper import build_domain_keywords, detect_domain


def safe_str(x):
    if x is None:
        return ""
    if isinstance(x, float):
        return ""
    return str(x)


def clean_text(text):
    text = text.lower()
    text = re.sub(r"\s+", " ", text)
    return text


# build domain intelligence ONCE
corpus = load_corpus()
DOMAIN_KEYWORDS = build_domain_keywords(corpus)


def classify(issue, subject):
    text = clean_text(safe_str(issue) + " " + safe_str(subject))

    # -----------------------
    # STRICT INVALID CHECK FIRST
    # -----------------------
    if len(text.strip()) < 5:
        return "invalid", "general"

    if any(w in text for w in ["asdf", "random", "test", "???"]):
        return "invalid", "general"

    # -----------------------
    # BUGS
    # -----------------------
    if any(w in text for w in ["error", "bug", "not working", "crash", "broken"]):
        return "bug", detect_domain(text, DOMAIN_KEYWORDS)

    # -----------------------
    # PAYMENT / ACCOUNT ISSUES
    # -----------------------
    if any(w in text for w in ["refund", "charged", "payment", "billing", "invoice", "visa", "order"]):
        return "product_issue", detect_domain(text, DOMAIN_KEYWORDS)

    # -----------------------
    # FEATURE REQUESTS
    # -----------------------
    if any(w in text for w in ["add", "feature", "request", "would like", "can you", "please support"]):
        return "feature_request", detect_domain(text, DOMAIN_KEYWORDS)

    # -----------------------
    # DEFAULT SAFE FALLBACK
    # -----------------------
    return "product_issue", detect_domain(text, DOMAIN_KEYWORDS)