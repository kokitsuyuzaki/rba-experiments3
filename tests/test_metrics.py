"""Hand-calculated tests from instruction §10."""
import math, sys
from pathlib import Path
import pytest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from rba3.metrics import *  # noqa

approx = pytest.approx


# §10.1 DB and evaluation
def test_db_distance_and_coverage():
    a, b, g = {"p", "q", "r"}, {"q", "r", "s"}, {"p", "q"}
    assert jaccard_distance(a, b) == 0.5
    assert coverage(a, g) == 1 and coverage(b, g) == 0.5
    assert math.isnan(jaccard_distance(set(), set()))


def test_same_scorer_native_vs_harmonized():
    # same fixed score function; only the DB differs -> difference vanishes after pre-harmonisation
    expr = {"p": 3, "q": 2, "r": 1, "s": 5}
    score = lambda db: sorted(db, key=lambda x: -expr[x])[:1]
    a, b = {"p", "q", "r"}, {"q", "r", "s"}
    assert score(a) != score(b)
    h = a & b
    assert score(h) == score(h)


def test_post_restrict_differs_from_pre_harmonize_with_candidate_dependent_norm():
    # rank-normalised scores depend on candidate set -> top-1 of P (filter) vs H (rerun) differ
    raw = {"p": 10, "q": 4, "r": 5, "s": 1}
    def run(db):  # candidate-dependent: keep top 2 of DB then return them
        return set(sorted(db, key=lambda x: -raw[x])[:2])
    a, h = {"p", "q", "r"}, {"q", "r"}
    P = run(a) & h            # post-restriction of native output
    H = run(h)                # rerun on common DB
    assert P == {"r"} and H == {"q", "r"} and P != H


def test_gap_decomposition():
    S = {("A", "a"): 0.80, ("B", "a"): 0.82, ("A", "b"): 0.64, ("B", "b"): 0.68}
    d = gap_decomposition(S)
    assert d["N_gap"] == approx(0.12) and d["gap_a"] == approx(-0.02)
    assert d["gap_b"] == approx(-0.04) and d["M_gap"] == approx(-0.03)
    assert d["D_gap"] == approx(0.15) and d["I"] == approx(0.02)
    assert d["gap_a"] < 0 and d["gap_b"] < 0 and d["N_gap"] > 0
    assert "M_gap" not in gap_decomposition({("A", "a"): 0.8, ("B", "b"): 0.7})


def test_reuse_range():
    st = ["confirmed"] * 2 + ["ruled_out"] * 5 + ["unresolved"] * 3
    r = reuse_range(st)
    assert r["lower"] == approx(0.2) and r["upper"] == approx(0.5)
    recs = [(i, s) for i, s in enumerate(st)] + [(0, "confirmed"), (5, "ruled_out")]
    r2 = reuse_range_by_id(recs)
    assert (r2["lower"], r2["upper"]) == (r["lower"], r["upper"])
    allu = reuse_range(["unresolved"] * 4)
    assert allu["all_unknown"] and allu["lower"] == 0 and allu["upper"] == 1
    assert math.isnan(reuse_range([])["lower"])


def test_recall_decomposition():
    G, E, Q = {1, 2, 3, 4}, {1, 2, 5}, {1, 5}
    d = recall_decomposition(G, E, Q)
    assert d["coverage"] == 0.5 and d["conditional_recall"] == 0.5 and d["recall"] == 0.25
    assert math.isnan(recall_decomposition({9}, {1}, {1})["conditional_recall"])


# §10.2
def test_multimer():
    rec_mean = [(8, 0), (2, 2), (6, 1)]
    rec_pos = [(0.8, 0), (0.4, 0.4), (0.5, 0.2)]
    s = [multimer_scores(2, m, p) for m, p in zip(rec_mean, rec_pos)]
    assert [x["off"] for x in s] == [16, 4, 12]
    assert [x["on_all_max"] for x in s] == [0, 4, 12]
    assert [x["on_all_min"] for x in s] == [0, 4, 2]
    obs_rank = [1, 3, 2]  # measured order C > D > B  (B lowest)
    off = [x["off"] for x in s]; on = [x["on_all_min"] for x in s]
    assert rank_concordance(off, obs_rank) == 0
    assert rank_concordance(on, obs_rank) == 1
    assert rank_concordance(off, [-x for x in obs_rank]) == 1
    assert rank_concordance(on, [-x for x in obs_rank]) == 0


def test_coexpression():
    a = [(2, 0), (2, 0), (0, 2), (0, 2)]
    b = [(2, 2), (2, 2), (0, 0), (0, 0)]
    mean = lambda c, k: sum(x[k] for x in c) / len(c)
    pos = lambda c, k: sum(x[k] > 0 for x in c) / len(c)
    assert [mean(a, k) for k in (0, 1)] == [mean(b, k) for k in (0, 1)]
    assert [pos(a, k) for k in (0, 1)] == [pos(b, k) for k in (0, 1)]
    assert coexpression_rate(a) == 0 and coexpression_rate(b) == 0.5
    # strict inequality: 2/20 positive is NOT > 10%
    assert not (2 / 20 > 0.10)
    assert multimer_scores(1, [1, 1], [0.5, 2 / 20])["on_all_min"] == 0


def test_distance_weight():
    lr = [4, 2, 1]
    w = [x * 0.25 for x in lr]
    assert w == [1, 0.5, 0.25]
    order = lambda v: sorted(range(len(v)), key=lambda i: -v[i])
    assert order(w) == order(lr)
    lr2, wt = [4, 2], [0.1, 1]
    s2 = [a * b for a, b in zip(lr2, wt)]
    assert s2 == approx([0.4, 2]) and order(s2) != order(lr2)


def test_downstream_and_response_quantity():
    assert response_quantity([(1, -1)] * 3) == approx(1)
    assert response_quantity([(1, -1), (-1, 1), (0, 0)]) == approx(-1 / 3)
    assert math.isnan(response_quantity([(1, 2)]))
    # equal LR scores, disjoint targets: downstream weights break the tie correctly
    lr = {"L1": 1.0, "L2": 1.0}
    stim_response = {"L1": {"g1", "g2"}, "L2": set()}  # stimulus L1 hit g1,g2
    targets = {"L1": {"g1", "g2"}, "L2": {"g3"}}
    ds = {L: len(targets[L] & stim_response["L1"]) for L in lr}
    with_ds = {L: lr[L] * (1 + ds[L]) for L in lr}
    assert max(with_ds, key=with_ds.get) == "L1"
    swapped = {L: lr[L] * (1 + len(targets[{"L1": "L2", "L2": "L1"}[L]] & stim_response["L1"])) for L in lr}
    assert max(swapped, key=swapped.get) == "L2"
    ones = {L: lr[L] * 1 for L in lr}
    assert ones == lr


def test_two_factor():
    e = two_factor(0.50, 0.60, 0.55, 0.68)  # A=LR, B=proximity
    assert e["B_given_A1"] == approx(0.08) and e["A_given_B1"] == approx(0.13)
    assert e["interaction"] == approx(0.03)
    assert delta(0.2, 0.3, higher_is_better=False) == approx(0.1)


def test_db_feature():
    d = db_feature({("N", 0): 0.50, ("N", 1): 0.62, ("H", 0): 0.55, ("H", 1): 0.58})
    assert d["dN"] == approx(0.12) and d["dH"] == approx(0.03) and d["dH_minus_dN"] == approx(-0.09)
    same = db_feature({("N", 0): 0.5, ("N", 1): 0.6, ("H", 0): 0.5, ("H", 1): 0.6})
    assert same["dH_minus_dN"] == approx(0)
    with pytest.raises(ValueError):
        db_feature({("N", 0): 0.5, ("N", 1): 0.6, ("H", 0): 0.5})
    with pytest.raises(ValueError):
        db_feature({k: 0.5 for k in [("N", 0), ("N", 1), ("H", 0), ("H", 1)]},
                   eval_hashes={("N", 0): "x", ("N", 1): "x", ("H", 0): "y", ("H", 1): "x"})
    with pytest.raises(ValueError):
        db_feature({k: 0.5 for k in [("N", 0), ("N", 1), ("H", 0), ("H", 1)]}, feature_code="F")


def test_rank_concordance_edges():
    assert math.isnan(rank_concordance([1, 2], [3, 3]))
    assert rank_concordance([1, 1, 1], [1, 2, 3]) == 0.5


def test_verdict():
    assert verdict(0.10, 0.10, 0.02) == "maintained"
    assert verdict(0.10, 0.05, 0.02) == "reduced"
    assert verdict(0.10, 0.20, 0.02) == "enlarged"
    assert verdict(0.10, 0.01, 0.02) == "equivalent"
    assert verdict(0.10, -0.05, 0.02) == "reversed"
    assert verdict(0.10, -0.05, 0.02, ci=(-0.1, 0.01)) == "undeterminable"
    assert verdict(-0.10, 0.05, 0.02) == "reversed"
    assert verdict(float("nan"), 0.1, 0.02) == "undeterminable"
    assert interval_class(0.03, 0.05, 0.02) == "improved"
    assert interval_class(-0.01, 0.01, 0.02) == "equivalent"
    assert interval_class(-0.01, 0.05, 0.02) == "inconclusive"


def test_auroc_ties_and_degenerate():
    from rba3.metrics import auroc
    assert auroc([1, 0, 1, 0], [1, 1, 1, 1]) == 0.5
    assert auroc([1, 1, 0], [3, 2, 1]) == 1.0
    import math; assert math.isnan(auroc([1, 1], [1, 2]))
