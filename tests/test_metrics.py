import pytest

from src.evaluation.metrics import evaluate_rankings, f1_at_k, pair_confusion, precision_at_k, recall_at_k


def test_precision_and_recall_at_k():
    ranked, relevant = [1, 2, 3, 4, 5], {2, 5, 9}
    assert precision_at_k(ranked, relevant, 5) == pytest.approx(2 / 5)
    assert precision_at_k(ranked, relevant, 2) == pytest.approx(1 / 2)
    assert recall_at_k(ranked, relevant, 5) == pytest.approx(2 / 3)
    assert recall_at_k(ranked, set(), 5) == 0.0


def test_f1_is_zero_when_nothing_is_found():
    assert f1_at_k([1, 2], {9}, 2) == 0.0
    assert f1_at_k([1, 2], {1, 2}, 2) == pytest.approx(1.0)


def test_k_must_be_positive():
    with pytest.raises(ValueError):
        precision_at_k([1], {1}, 0)


def test_evaluate_rankings_averages_over_resumes():
    rankings = {"a": [1, 2, 3], "b": [4, 5, 6], "c": [7, 8, 9]}
    labels = {"a": {1}, "b": {6}, "c": set()}      # resume c has no labels and is skipped
    out = evaluate_rankings(rankings, labels, k=1)
    assert out["resumes"] == 2
    assert out["precision_at_k"] == pytest.approx(0.5)   # a hits at rank 1, b does not


def test_evaluate_rankings_needs_labels():
    with pytest.raises(ValueError):
        evaluate_rankings({"a": [1]}, {"a": set()})


def test_pair_confusion_matrix():
    # truth: 1 1 0 0 ; scores call the first and third relevant
    assert pair_confusion([1, 1, 0, 0], [0.9, 0.2, 0.8, 0.1], threshold=0.5) == [[1, 1], [1, 1]]
