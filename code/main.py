import pandas as pd

from loader import load_tickets, load_corpus
from classifier import classify
from retriever import Retriever
from safety import should_escalate
from risk_mapper import check_risk

PAYMENT_KEYWORDS = ["payment", "refund", "charge", "billing", "invoice", "money", "order id"]
LOGIN_KEYWORDS = ["login", "password", "sign in", "credentials"]
ACCESS_KEYWORDS = ["access", "workspace", "seat", "admin"]


def generate_response(issue, request_type, escalated, retrieved_doc=None):
    """
    Builds a cleaner, human-centered, corpus-grounded response.
    Instead of dumping raw markdown, it extracts actionable bullet points.
    """

    # -----------------------------
    # ESCALATION
    # -----------------------------
    if escalated:
        return (
            "We’re sorry to hear about this.\n\n"
            "Your request has been escalated to our support team for further investigation. "
            "A specialist will review your case and respond shortly."
        )

    # -----------------------------
    # INVALID / UNCLEAR
    # -----------------------------
    if request_type == "invalid":
        return (
            "We’re sorry, but we couldn’t clearly understand your request.\n\n"
            "Could you please rephrase it or share a few more details so we can assist you better?"
        )

    # -----------------------------
    # HUMAN + SMART RAG RESPONSE
    # -----------------------------
    if retrieved_doc:

        # Handle both old and new retriever structures
        if "doc" in retrieved_doc:
            doc = retrieved_doc["doc"]
        else:
            doc = retrieved_doc

        # Pull best available text
        doc_text = (
            doc.get("content")
            or doc.get("text")
            or doc.get("body")
            or ""
        )

        # Metadata
        doc_source = (
            doc.get("category")
            or doc.get("path")
            or retrieved_doc.get("category")
            or "general"
        )

        doc_url = (
            doc.get("source_url")
            or doc.get("url")
            or doc.get("source")
            or ""
        )

        # -----------------------------
        # SMART CONTENT EXTRACTION
        # -----------------------------
        lines = doc_text.splitlines()

        actionable_steps = []

        for line in lines:
            clean = line.strip()

            # Keep numbered steps
            if clean[:2].isdigit() or clean.startswith(("1.", "2.", "3.", "4.", "5.")):
                actionable_steps.append(clean)

            # Keep bullets
            elif clean.startswith(("-", "*", "•")):
                actionable_steps.append(clean)

            # Keep useful NOTE lines
            elif "Note:" in clean and len(clean) < 180:
                actionable_steps.append(clean)

            # Stop after enough useful info
            if len(actionable_steps) >= 4:
                break

        # Fallback if no bullets found
        if not actionable_steps:
            summary = " ".join(doc_text.split()[:60])
            actionable_text = summary
        else:
            actionable_text = "\n".join([f"• {step.lstrip('-*• ')}" for step in actionable_steps])

        # -----------------------------
        # PERSONALIZED OPENING
        # -----------------------------
        empathy_intro = "We understand this can be frustrating — thanks for reaching out."

        if "refund" in issue.lower():
            empathy_intro = "We’re sorry you’re dealing with this refund issue — we know that can be frustrating."
        elif "access" in issue.lower():
            empathy_intro = "We understand losing access can be disruptive."
        elif "payment" in issue.lower():
            empathy_intro = "We understand payment issues can be stressful."
        elif "not working" in issue.lower():
            empathy_intro = "We’re sorry this feature isn’t working as expected."

        # -----------------------------
        # FINAL RESPONSE
        # -----------------------------
        return (
            f"{empathy_intro}\n\n"
            "Here are the most relevant next steps:\n\n"
            f"{actionable_text}\n\n"
            f"📌 Category: {doc_source}\n"
            f"📎 Source: {doc_url if doc_url else 'Internal knowledge base'}\n\n"
            "If this doesn’t resolve the issue, please let us know and we’ll help further."
        )

    # -----------------------------
    # FALLBACK
    # -----------------------------
    return (
        "Thanks for reaching out.\n\n"
        "We reviewed our support resources, but we need a bit more detail to guide you accurately. "
        "Please share more specifics about the issue, error, or request."
    )

def enrich_query(issue, subject, company, domain):
    text = f"{issue} {subject}".lower()

    if any(word in text for word in PAYMENT_KEYWORDS):
        return f"{company} payment billing refund order support {subject} {issue}"

    if any(word in text for word in LOGIN_KEYWORDS):
        return f"{company} login password authentication account access {subject} {issue}"

    if any(word in text for word in ACCESS_KEYWORDS):
        return f"{company} workspace admin member access permissions {subject} {issue}"

    return f"{company} {subject} {issue}"

def main():
    tickets = load_tickets("../support_tickets/support_tickets.csv")
    corpus = load_corpus()

    retriever = Retriever(corpus)

    results = []

    for _, row in tickets.iterrows():
        issue = row.get("Issue", "")
        subject = row.get("Subject", "")
        company = str(row.get("Company", "") or "")

        # classify
        request_type, domain = classify(issue, subject)

        # retrieve
        query = enrich_query(issue, subject, company, domain)
        retrieved = retriever.search(query, company)
        # default values
        score = 0
        product_area = "general"
        top_doc = None

        if retrieved:
            top_doc = retrieved[0]

            score = top_doc.get("score", 0)

            doc = top_doc.get("doc") if isinstance(top_doc, dict) else None
            if not isinstance(doc, dict):
                doc = {}

            product_area = doc.get("path", "general")
        # -----------------------
        # RETRY LAYER
        # -----------------------
        if score < 0.15:
            retry_query = f"{company} {domain} support {subject} {issue}"
            retry_results = retriever.search(retry_query, domain)

            if retry_results:
                retry_top = retry_results[0]

                if retry_top["score"] > score:
                    top_doc = retry_top
                    score = retry_top["score"]
                    product_area = retry_top["doc"].get("path", "general")

        # risk
        risk_flag, trigger = check_risk(query, domain)

        # safety
        low_confidence = score < 0.15
        escalated = should_escalate(
            text=issue,
            score=score,
            risk_flag=risk_flag,
            request_type=request_type
        )
        status = "escalated" if escalated else "replied"

        response = generate_response(
        issue,
        request_type,
        escalated,
        top_doc["doc"] if top_doc else None
        )
        justification = (
            f"Risk trigger: {trigger}" if risk_flag
            else f"Retrieved score={round(score,3)}"
        )

        results.append({
            "Issue": issue,
            "Subject": subject,
            "Company": company,
            "Response": response,
            "Product Area": product_area,
            "Status": status,
            "Request Type": request_type,
            "Justification": justification
        })

    output_df = pd.DataFrame(results)

    output_df.to_csv("../support_tickets/output.csv", index=False)

    print("Done. Output written to ../support_tickets/output.csv")

if __name__ == "__main__":
    main()