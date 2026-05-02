#from safety import should_escalate
#from risk_mapper import check_risk

def safe_str(x):
    if x is None:
        return ""
    return str(x).lower()


RISK_KEYWORDS = {
    "visa": [
        # corpus-informed
        "fraud",
        "security",
        "stolen",
        "lost card",
        "unauthorized",
        "chargeback",
        "dispute",
        "identity theft",
        "suspicious transaction",
        "merchant dispute",
        "travelers cheques stolen"
    ],

    "hackerrank": [
        "hacked",
        "unauthorized",
        "security",
        "breach",
        "candidate impersonation",
        "cheating",
        "account compromised",
        "data breach"
    ],

    "claude": [
        "privacy",
        "security",
        "unauthorized billing",
        "api key leaked",
        "data breach",
        "account compromised",
        "enterprise breach",
        "unauthorized access"
    ]
}


UNIVERSAL_RISK = [
    "lawsuit",
    "legal",
    "regulatory complaint",
    "ssn",
    "social security",
    "password leaked",
    "data breach",
    "identity theft"
]


def check_risk(text, domain=None):
    text = safe_str(text)

    # universal
    for keyword in UNIVERSAL_RISK:
        if keyword in text:
            return True, keyword

    # domain
    if domain in RISK_KEYWORDS:
        for keyword in RISK_KEYWORDS[domain]:
            if keyword in text:
                return True, keyword

    return False, None