import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def clean_text(text):
    text = text.lower()
    text = re.sub(r"<.*?>", " ", text)
    text = re.sub(r"http\S+", " ", text)
    text = re.sub(r"[^a-z\s]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text


class Retriever:
    def __init__(self, corpus):
        self.corpus = corpus

        self.cleaned_texts = [clean_text(doc["text"]) for doc in corpus]

        self.vectorizer = TfidfVectorizer(stop_words="english")
        self.doc_vectors = self.vectorizer.fit_transform(self.cleaned_texts)

    # 🔥 THIS MUST BE INSIDE THE CLASS
    def search(self, query, company=None, top_k=3):
        query = clean_text(query)

        if company:
            indices = [
                i for i, doc in enumerate(self.corpus)
                if doc.get("domain", "").lower() == company.lower()
            ]
        else:
            indices = list(range(len(self.corpus)))

        if not indices:
            return []

        filtered_vectors = self.doc_vectors[indices]

        query_vector = self.vectorizer.transform([query])

        similarities = cosine_similarity(query_vector, filtered_vectors)[0]

        ranked = similarities.argsort()[::-1][:top_k]

        results = []

        for rank in ranked:
            real_idx = indices[rank]

            doc = self.corpus[real_idx]

            if not isinstance(doc, dict):
                continue

            results.append({
                "doc": doc,
                "score": float(similarities[rank])
            })

        return results