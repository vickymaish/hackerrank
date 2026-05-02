from collections import Counter
import re
from loader import load_corpus

def clean_text(text):
    text = text.lower()

    # remove html tags
    text = re.sub(r"<.*?>", " ", text)

    # remove urls
    text = re.sub(r"http\S+", " ", text)

    # remove non-letters
    text = re.sub(r"[^a-z\s]", " ", text)

    # remove extra spaces
    text = re.sub(r"\s+", " ", text)

    return text

def get_keywords(corpus):
    words = []

    for doc in corpus:
        text = clean_text(doc["text"])
        words += re.findall(r"\b[a-z]{4,}\b", text)

    return Counter(words).most_common(50)


if __name__ == "__main__":
    corpus = load_corpus()
    keywords = get_keywords(corpus)

    for word, count in keywords:
        print(word, count)