"""Evaluation metrics for ranked job recommendations.

These need LABELS: for each test resume, which jobs are truly relevant. Similarity scores are not labels, and
a score is not an accuracy percentage. Build the labeled set first (see docs), then report these numbers.

ranked   : list of job ids in the order the system recommended them (best first)
relevant : set of job ids a person marked as relevant for that resume
"""
from typing import Dict, Hashable, Iterable, List, Sequence, Set

from sklearn.metrics import confusion_matrix


def precision_at_k(ranked: Sequence[Hashable], relevant: Set[Hashable], k: int) -> float:
    """Of the first k recommendations, the share that are relevant."""
    if k <= 0:
        raise ValueError("k must be positive")
    top = list(ranked)[:k]
    return sum(1 for j in top if j in relevant) / k


def recall_at_k(ranked: Sequence[Hashable], relevant: Set[Hashable], k: int) -> float:
    """Of all relevant jobs, the share found in the first k recommendations. 0 when nothing is relevant."""
    if not relevant:
        return 0.0
    return sum(1 for j in list(ranked)[:k] if j in relevant) / len(relevant)


def f1_at_k(ranked: Sequence[Hashable], relevant: Set[Hashable], k: int) -> float:
    p, r = precision_at_k(ranked, relevant, k), recall_at_k(ranked, relevant, k)
    return 0.0 if p + r == 0 else 2 * p * r / (p + r)


def evaluate_rankings(rankings: Dict[Hashable, Sequence[Hashable]], labels: Dict[Hashable, Set[Hashable]], k: int = 5) -> Dict[str, float]:
    """Average Precision@k, Recall@k and F1@k over all resumes that have at least one relevant job."""
    queries = [q for q in rankings if labels.get(q)]
    if not queries:
        raise ValueError("No resume has any relevant job in the labels.")
    n = len(queries)
    return {
        "resumes": n, "k": k,
        "precision_at_k": sum(precision_at_k(rankings[q], labels[q], k) for q in queries) / n,
        "recall_at_k": sum(recall_at_k(rankings[q], labels[q], k) for q in queries) / n,
        "f1_at_k": sum(f1_at_k(rankings[q], labels[q], k) for q in queries) / n,
    }


def pair_confusion(y_true: Iterable[int], scores: Iterable[float], threshold: float) -> List[List[int]]:
    """Confusion matrix [[TN, FP], [FN, TP]] when every (resume, job) pair with score >= threshold is called relevant."""
    y_pred = [1 if s >= threshold else 0 for s in scores]
    return confusion_matrix(list(y_true), y_pred, labels=[0, 1]).tolist()
