"""Consistency checks on generated result tables (identities and regression values)."""
import numpy as np, pandas as pd, pytest
from scipy.stats import spearmanr
T = "/home/ubuntu/rba-experiments3/results/tables"
F = "/home/ubuntu/rba-experiments3/manuscript/tables/figure_source_data"


def test_pilot_decomposition_identity():
    d = pd.read_csv(f"{T}/pilot_db_cross.tsv", sep="\t")
    s = d[d.strict_2x2]; n = d[~d.strict_2x2]
    assert len(s) == 4 and len(n) == 4 and set(s.list_a) == {"mono"} and set(n.list_a) == {"full"}
    assert np.allclose(s.N_gap, s.M_gap + s.D_gap) and np.allclose(s.M_gap, (s.gap_a + s.gap_b) / 2)
    assert np.allclose(s.I, s.gap_a - s.gap_b) and np.allclose(s.N_gap, s.S_Aa - s.S_Bb) and np.allclose(s.H_gap, s.S_Ah - s.S_Bh)
    assert n[["gap_a", "M_gap", "D_gap", "I"]].isna().all().all()      # not computable without identical input
    assert np.allclose(n.N_gap, n.S_Aa - n.S_Bb)
    u = d[d.panel == "union"].set_index("list_a")
    assert u.loc["full", "H_gap"] == u.loc["mono", "H_gap"]
    assert round(u.loc["full", "S_Aa"] - u.loc["mono", "S_Aa"], 6) == -0.159723


def test_pilot_inputs_identical():
    k = pd.read_csv(f"{T}/pilot_input_keys.tsv", sep="\t")
    assert k.identical.iloc[:3].all() and not k.identical.iloc[3]


def test_sx1_original_code_matches_reimplementation():
    d = pd.read_csv(f"{T}/sx1_sctensor_eval.tsv", sep="\t"); d = d[d.scheme == "a_original"]
    o = pd.read_csv(f"{T}/sx1_origeval_aucpr.tsv", sep="\t")
    o["method"] = o.method.replace({"sctensor": "scTensor"})
    o["sample"] = o.Celltypes.astype(str) + "Celltypes_" + o.CCIPatterns.astype(str) + "CCIPatterns_" + o.CCI_Complexity
    o["pattern"] = o.Replicates.astype(int)
    key = ["sample", "method", "pattern"]
    assert not d.duplicated(key).any() and not o.duplicated(key).any() and len(d) == len(o) == 450
    m = d.merge(o, on=key, how="outer", indicator=True)
    assert (m._merge == "both").all() and m.AUCPR.notna().all()
    assert (np.floor(m.aucpr * 100 + 0.5) / 100 - m.AUCPR).abs().max() < 1e-9


def test_fig7b_spearman_regression():
    d = pd.read_csv(f"{F}/fig7_ab.tsv", sep="\t"); d = d[d.resource != "cellcall"]
    exp = {"orig": 0.622, "fixed159": 0.238, "fixed_path": 0.280}
    for e, g in d.groupby("eval_set"):
        assert len(g) == 12
        assert round(spearmanr(g.jaccard_distance_to_cellcall, g.abs_change_vs_cellcall)[0], 3) == pytest.approx(exp[e], abs=5e-4)
