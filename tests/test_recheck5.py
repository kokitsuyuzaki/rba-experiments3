"""A016: pairwise decomposition of the testis AUROC change, all-positive reference, per-study rate over all layers."""
import os, sys, importlib.util
import numpy as np, pandas as pd, pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = os.path.join(REPO, "results", "tables")
sys.path.insert(0, os.path.join(REPO, "scripts")); sys.path.insert(0, os.path.join(REPO, "scripts", "testis"))
import tx1_pairwise as PW
import tx1_score as S


def _lab(pos, k):
    return pd.DataFrame(dict(key=[f"p{i}" for i in range(len(pos))], pos=pos, n_methods=k))


def test_win_matrix_ties_and_missing_output():
    lab = _lab([True, True, False, False], [2, 1, 1, 1])
    s = pd.Series({"p0": 3.0, "p1": 1.0, "p2": 1.0})          # p3 has no output: one floor below every score
    w = PW.win_matrix(lab, s)
    assert w.tolist() == [[1.0, 1.0], [0.5, 1.0]]
    assert w.sum() / 4 == S.auroc(np.array([1, 1, 0, 0]), np.array([3.0, 1.0, 1.0, 0.0]))


def test_win_matrix_two_missing_are_tied():
    lab = _lab([True, False], [1, 1])
    assert PW.win_matrix(lab, pd.Series({"x": 1.0})).tolist() == [[0.5]]      # neither has output: tie, not a win


def test_group_names():
    assert PW.group_name(2, 1) == "supported: several methods; unsupported: one method"
    assert PW.group_name(1, 4) == "supported: one method; unsupported: several methods"


def test_cells_add_up_to_change_per_list():
    c = pd.read_csv(os.path.join(T, "tx1_pairwise_cells.tsv"), sep="\t")
    g = pd.read_csv(os.path.join(T, "tx1_pairwise_groups.tsv"), sep="\t")
    tot = g[(g.group == "all comparisons") & ~g.resource.str.contains("mean|median")].set_index("resource").contribution_to_auroc_change
    assert len(tot) == 13
    assert (c.groupby("resource").contribution_to_auroc_change.sum() - tot).abs().max() < 1e-12
    assert c.groupby("resource").n_comparisons.sum().eq(6320).all()
    prim = pd.read_csv(os.path.join(T, "tx1_auc_primary.tsv"), sep="\t")
    prim = prim[(prim.eval_set == "fixed159") & (prim.tf_term == "none") & (prim.score_col == "lrscore")].pivot(index="resource", columns="supplement", values="auc")
    assert ((prim.normalized - prim.none) - tot).abs().max() < 1e-12      # the same change as the saved main analysis


def test_mean_of_groups_is_additive_and_median_is_kept_separate():
    g = pd.read_csv(os.path.join(T, "tx1_pairwise_groups.tsv"), sep="\t")
    m = g[g.resource == "arithmetic mean of 13 lists"].set_index("group")
    parts = m.drop(index="all comparisons").contribution_to_auroc_change
    assert len(parts) == 4 and abs(parts.sum() - m.loc["all comparisons", "contribution_to_auroc_change"]) < 1e-12
    assert m.drop(index="all comparisons").n_comparisons.sum() == 6320
    med = g[g.resource.str.startswith("median")]
    assert len(med) == 1 and pd.isna(med.contribution_to_auroc_change.iloc[0])     # a median is not decomposed


def test_same_k_uses_its_own_denominator():
    k = pd.read_csv(os.path.join(T, "tx1_pairwise_same_k.tsv"), sep="\t")
    c = pd.read_csv(os.path.join(T, "tx1_pairwise_cells.tsv"), sep="\t")
    same = c[c.k_supported == c.k_unsupported]
    assert k.n_comparisons.nunique() == 1 and k.n_comparisons.iloc[0] == same[same.resource == "cellchatdb"].n_comparisons.sum()
    r = same.groupby("resource")[["points_before", "points_after"]].sum() / k.n_comparisons.iloc[0]
    kk = k.iloc[1:].set_index("resource")
    assert (r.points_before - kk.auroc_before).abs().max() < 1e-12 and (r.points_after - kk.auroc_after).abs().max() < 1e-12


def test_all_positive_reference():
    spec = importlib.util.spec_from_file_location("apr", os.path.join(REPO, "scripts", "grail2", "all_positive_reference.py"))
    try:
        m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    except ImportError:
        pytest.skip("yaml not available")
    a = m.all_positive(10, 2)
    assert a["accuracy"] == 0.8 and a["recall"] == 1.0 and a["auroc"] == 0.5 and abs(a["f1"] - 2 * 0.8 / 1.8) < 1e-15
    assert m.all_positive(10, 0)["f1"] == 1.0
    d = pd.read_csv(os.path.join(T, "grail2_all_positive_reference.tsv"), sep="\t")
    sp, f = d[d.section == "SP"].iloc[0], d[d.predictor.str.startswith("released")].iloc[0]
    assert sp.n_negative == 6 and sp.accuracy > f.accuracy and sp.f1 > f.f1 and sp.auroc == 0.5 < f.auroc


def test_all_layer_rates_by_record_and_by_study_are_distinct_rows():
    r = pd.read_csv(os.path.join(T, "ablation_rates.tsv"), sep="\t").set_index("subset")
    a = r.loc["claims: all eligible (sensitivity)"]; s = r.loc["claims: all eligible, one record per study (the record in the highest stratum; sensitivity)"]
    m = r.loc["claims: main (eligible, peer-reviewed, full text)"]
    p = pd.read_csv(os.path.join(T, "ledger", "ft_feature_papers_resolved.tsv"), sep="\t", dtype=str)
    e = p[p.stratum.isin(["main", "published_unverified", "preprint_or_other", "abstract_only"])]
    assert a.n_papers == len(e) and s.n_papers == e.study_id.nunique() < a.n_papers
    assert s.K < a.K and s.D1 + s.D2 <= a.D1 + a.D2 and m.K < s.K
    o = e[e.stratum == "preprint_or_other"].layer.value_counts()
    assert o.sum() == r.loc["claims: eligible preprints and other layers (separate)"].n_papers and set(o.index) == {"preprint", "other"}
