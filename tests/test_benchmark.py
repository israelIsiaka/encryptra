"""The labelled notes stay valid, and finding personal details does not get worse than when last measured."""
from tests.benchmark.score import load, metrics, score


def test_every_label_is_in_its_note():
    assert len(load()) >= 50  # gold_spans, called by score(), raises on a label missing from its note


def test_scores_do_not_drop():
    res = score()
    auto_p, auto_r, _, _ = metrics(*res["auto"]["ALL"])
    review_p, review_r, _, _ = metrics(*res["review"]["ALL"])
    # Measured on 2026-12-08: auto 100% / 51%, review 94% / 78%. Raise these when the detector improves.
    assert auto_p >= 0.98 and auto_r >= 0.51
    assert review_p >= 0.93 and review_r >= 0.78
