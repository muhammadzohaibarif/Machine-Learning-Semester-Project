"""Baseline text matcher: TF-IDF vectors of job descriptions, cosine similarity to the resume."""
from typing import Iterable

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import linear_kernel


class TfidfMatcher:
    def __init__(self, ngram_range=(1, 2), max_features=30000):
        self.vectorizer = TfidfVectorizer(
            stop_words="english", ngram_range=ngram_range, max_features=max_features,
            sublinear_tf=True, token_pattern=r"(?u)\b[\w+#]{2,}\b",
        )
        self.job_matrix = None

    def fit(self, job_texts: Iterable[str]) -> "TfidfMatcher":
        self.job_matrix = self.vectorizer.fit_transform(list(job_texts))
        return self

    def similarity(self, resume_text: str) -> np.ndarray:
        """Cosine similarity (0 to 1) between the resume and every job. TF-IDF rows are length-normalized,
        so the dot product is the cosine."""
        if self.job_matrix is None:
            raise RuntimeError("Call fit() before similarity().")
        return linear_kernel(self.vectorizer.transform([resume_text]), self.job_matrix).ravel()
