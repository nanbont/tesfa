"""The agreement numbers in the evaluation must be computed correctly."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "evaluation"))
from summarise import compare, weighted_kappa  # noqa: E402


def test_kappa_is_one_for_perfect_agreement():
    assert weighted_kappa([1, 2, 3, 4, 5], [1, 2, 3, 4, 5]) == 1.0


def test_kappa_punishes_big_disagreements_more_than_small_ones():
    small = weighted_kappa([1, 2, 3, 4, 5], [2, 3, 4, 5, 5])
    big = weighted_kappa([1, 2, 3, 4, 5], [5, 4, 3, 2, 1])
    assert 0 < small < 1 and big < 0


def test_compare_counts_exact_and_within_one():
    a = {("A01", "x"): 5, ("A02", "x"): 3, ("A03", "x"): 1, ("A04", "x"): 2}
    b = {("A01", "x"): 5, ("A02", "x"): 4, ("A03", "x"): 3, ("A05", "x"): 2}  # A04/A05 are not shared
    n, exact, within, _ = compare(a, b)
    assert (n, exact, within) == (3, "33%", "67%")


def test_judge_v2_adds_the_strict_anchors_and_v1_stays_as_evaluated():
    from tesfa.judge import build_prompt
    from tesfa.scenarios import load_interviews, with_context
    s = with_context(load_interviews()["classic_questions"], "cv", "ad")
    t = [{"speaker": "partner", "text": "Why us?"}, {"speaker": "user", "text": "Thank you."}]
    v1 = build_prompt(s, t, version="1")[0]["content"]
    v2 = build_prompt(s, t, version="2")[0]["content"]
    assert "How to use the scale" not in v1 and "How to use the scale" in v2
    assert "3 is the normal score" in v2
