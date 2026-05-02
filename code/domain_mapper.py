from collections import Counter
import re


def safe_str(x):
    if x is None:
        return ""
    return str(x).lower()


def tokenize(text):
    return re.findall(r"\b[a-z]{3,}\b", safe_str(text))


def build_domain_keywords(corpus, top_n=50):
    domains = {}

    for doc in corpus:
        domain = doc.get("domain", "").lower()
        text = doc.get("text", "")

        if domain not in domains:
            domains[domain] = []

        domains[domain].extend(tokenize(text))

    domain_keywords = {}

    for domain, words in domains.items():
        common = Counter(words).most_common(top_n)

        # remove junk/common HTML-ish terms
        blacklist = {
            "your", "with", "this", "that", "from",
            "have", "will", "what", "when", "data",
            "style", "image", "span", "div", "http",
            "https", "www", "com", "updated", "last"
        }

        domain_keywords[domain] = {
            word for word, _ in common
            if word not in blacklist
        }

    return domain_keywords


def detect_domain(text, domain_keywords):
    words = set(tokenize(text))

    best_domain = None
    best_score = 0

    for domain, keywords in domain_keywords.items():
        score = len(words.intersection(keywords))

        if score > best_score:
            best_score = score
            best_domain = domain

    return best_domain