import re

from sklearn.feature_extraction.text import TfidfVectorizer


def summarize(text, max_sentences=2):
    sentences = [s.strip() for s in re.split(r"(?<=[.!?।])\s+", text.strip()) if s.strip()]
    if len(sentences) <= max_sentences:
        return text.strip()
    matrix = TfidfVectorizer(token_pattern=r"(?u)\S{2,}").fit_transform(sentences)
    scores = matrix.sum(axis=1).A1
    best = sorted(scores.argsort()[::-1][:max_sentences])
    return " ".join(sentences[i] for i in best)