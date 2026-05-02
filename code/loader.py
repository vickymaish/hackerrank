import os
import pandas as pd
import re





def load_tickets(ticket_path):
    return pd.read_csv(ticket_path)


# -----------------------------
# CLEAN SUPPORT DOCS FOR RAG
# -----------------------------
def clean_markdown(text):
    lines = text.splitlines()

    cleaned = []

    skip_prefixes = (
        "title:",
        "title_slug:",
        "source_url:",
        "final_url:",
        "last_updated",
        "last_modified",
        "article_",
        "description:",
        "breadcrumbs:",
        "---",
        "```",
        "<!--",
    )

    for line in lines:
        stripped = line.strip()

        if not stripped:
            continue

        if stripped.startswith(skip_prefixes):
            continue

        if stripped.startswith(("![", "<img", "<script")):
            continue

        # remove markdown headings symbols but keep text
        stripped = stripped.lstrip("#").strip()

        # skip junk-short lines
        if len(stripped) < 25:
            continue

        cleaned.append(stripped)

    # Join larger content pool
    full_text = " ".join(cleaned)

    # Return first 1200 chars for meaningful support answer
    return full_text[:1200]

def load_corpus(base_path="../data"):
    corpus = []

    for domain in ["hackerrank", "claude", "visa"]:
        domain_path = os.path.join(base_path, domain)

        for root, _, files in os.walk(domain_path):
            for file in files:
                if file.endswith(".md"):
                    file_path = os.path.join(root, file)

                    try:
                        with open(file_path, "r", encoding="utf-8") as f:

                            raw_text = f.read()

                            source_url_match = re.search(r'source_url:\s*"([^"]+)"', raw_text)
                            source_url = source_url_match.group(1) if source_url_match else ""

                            cleaned_text = clean_markdown(raw_text)

                            corpus.append({
                                "domain": domain,
                                "source": file_path,
                                "source_url": source_url,
                                "category": os.path.relpath(root, domain_path),
                                "text": cleaned_text
                            })

                    except Exception:
                        continue

    return corpus