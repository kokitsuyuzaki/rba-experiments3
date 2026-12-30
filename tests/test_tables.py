"""Consistency checks on generated result tables (identities and regression values)."""
import os as _os; _REPO = _os.environ.get("RBA3_REPO", "/home/ubuntu/rba-experiments3"); _DATA = _os.environ.get("RBA3_DATA_ROOT", "/data/rba3")  # configurable roots
import numpy as np, pandas as pd, pytest
from scipy.stats import spearmanr
T = f"{_REPO}/results/tables"
F = f"{_REPO}/manuscript/tables/figure_source_data"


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
    exp = {"orig": 0.636, "fixed159": 0.531, "fixed_path": 0.280}  # corrected conditions (key matching, tied floor); first run: 0.622, 0.238, 0.280
    for e, g in d.groupby("eval_set"):
        assert len(g) == 12
        assert round(spearmanr(g.jaccard_distance_to_cellcall, g.abs_change_vs_cellcall)[0], 3) == pytest.approx(exp[e], abs=5e-4)


def test_evalset_sensitivity_regression():
    """Liu A3, predictions fixed and evaluation set varied (A013). Values are regression anchors of the released panel."""
    import pandas as pd, numpy as np
    from pathlib import Path
    T = Path(__file__).resolve().parents[1] / "results/tables"
    g = pd.read_csv(T / "pilot_evalset_gaps.tsv", sep="\t"); g = g[g.matching == "name"].set_index(["panel", "eval_set"])
    exp = {"all pairs": (99, -0.071244, -0.351963, 0.280719), "outputable pairs, tail 10%": (80, -0.175069, -0.418349, 0.243280),
           "outputable pairs, tail size fixed": (99, -0.124971, -0.267519, 0.142548)}
    for k, (n, a, b, d) in exp.items():
        r = g.loc[("original_999", k)]
        assert r.tail_k == n and abs(r.released_cellchat - a) < 5e-7 and abs(r.released_scsr - b) < 5e-7 and abs(r.released_gap - d) < 5e-7
    # identities: strict native gap = method part + list part; the unreduced sets reproduce the stored 2x2 table
    assert np.allclose(g.strict_native_gap, g.strict_method_part + g.strict_list_part)
    c = pd.read_csv(T / "pilot_db_cross.tsv", sep="\t").set_index(["panel", "list_a"])
    for pn, old in [("original_999", "liu999"), ("recomputed_2099", "union")]:
        r = g.loc[(pn, "all pairs")]
        assert abs(r.native_gap_full - c.loc[(old, "full"), "N_gap"]) < 1e-9 and abs(r.shared_gap - c.loc[(old, "full"), "H_gap"]) < 1e-9
        assert abs(r.strict_method_part - c.loc[(old, "mono"), "M_gap"]) < 1e-9 and abs(r.strict_list_part - c.loc[(old, "mono"), "D_gap"]) < 1e-9
    s = pd.read_csv(T / "pilot_evalset_summary.tsv", sep="\t").set_index("quantity").n
    assert s["original panel: names in neither list (excluded)"] == 196 and s["original panel: excluded names with several parent complexes"] == 39
    assert s["released CellChat predictions (cell-type pair x name)"] == 2784 and s["released SingleCellSignalR predictions (cell-type pair x name)"] == 9445
    assert s["released CellChat predictions with an excluded name"] == 0 and s["released SingleCellSignalR predictions with an excluded name"] == 0
    assert s["near cell-type pairs"] == 12 and s["far cell-type pairs"] == 3
    st = pd.read_csv(T / "pilot_evalset_sets.tsv", sep="\t").set_index(["panel", "eval_set"])
    r = st.loc[("original_999", "outputable pairs, tail 10%")]; assert (r.n_pairs, r.excluded_in_short_tail, r.excluded_in_long_tail) == (803, 11, 16)
    # injected keys are read line by line and agree with the input-key table
    runs = pd.read_csv(T / "pilot_runs.tsv", sep="\t").set_index("run_id").n_injected
    assert runs["pilotA3_cc_native_triMean"] == 1938
    m = pd.read_csv(T / "pilot_evalset_matching.tsv", sep="\t").drop_duplicates("run").set_index("run").n_injected_keys
    assert m["cc_full"] == 1938 and m["cc_mono"] == m["scsr_mono"] == 1010 and m["cc_b"] == m["scsr_b"] == 3239 and m["cc_h"] == m["scsr_h"] == 569


def test_shared_list_reaudit_consistency():
    """A013: every panel coded as shared / partial / mixed / side by side was re-read; strict codes follow the recorded items."""
    import pandas as pd
    from pathlib import Path
    T = Path(__file__).resolve().parents[1] / "results/tables"
    q = pd.read_csv(T / "ledger/ft_between_panels_resolved.tsv", sep="\t", dtype=str)
    assert not q.duplicated(["pmid", "panel_id"]).any()
    old = q.db_setting_before_reaudit
    assert (q.reaudited == "True").equals(~old.isin(["N_native", "unknown"]))
    r = q[q.reaudited == "True"]
    assert (r[r.db_setting_std == "H_pre"].candidate_lr_pre == "same_all").all()
    assert (r[r.db_setting_std == "gene_restriction_only"].gene_set_restriction == "yes").all()
    assert (r[r.db_setting_std == "shared_some_rest_unknown"].candidate_lr_pre == "same_some_rest_not_stated").all()
    assert r.strict_evidence_quote.notna().all() and r.strict_reason.notna().all()
    # the two panels named in the request
    d = q[(q.pmid == "41746282") & (q.db_setting_before_reaudit == "N_and_H_side_by_side")]; assert len(d) == 1 and d.db_setting_std.item() == "one_side_superset"
    l = q[q.pmid == "40062614"]; assert len(l) == 2 and (l.db_setting_std == "gene_restriction_only").all()
    nl = q[q.db_setting_std.isin(["unknown", "gene_restriction_only"])]; assert nl.unknown_scope.notna().all()
    b = pd.read_csv(T / "between_counts.tsv", sep="\t"); m = b[(b.stratum == "main") & (b.origin == "all")].set_index("input_layer")
    for ly in ["scRNA", "spatial"]:
        cols = [c for c in m.columns if c.startswith("panels_") and c not in ("panels_no_list_stated", "panels_reaudited", "panels_changed_by_reaudit", "panels_scope_rechecked", "panels_changed_by_scope_recheck")]
        assert m.loc[ly, cols].sum() == m.loc[ly, "n_panels"]
        assert m.loc[ly, [c for c in m.columns if c.startswith("papers_")]].sum() == m.loc[ly, "n_papers"]
        assert m.loc[ly, [c for c in m.columns if c.startswith("no_list_")]].sum() == m.loc[ly, "panels_no_list_stated"]


def test_component_claims_unique_and_ledger_routes():
    import pandas as pd
    from pathlib import Path
    T = Path(__file__).resolve().parents[1] / "results/tables"
    c = pd.read_csv(T / "ledger/ft_feature_claims_resolved.tsv", sep="\t", dtype=str)
    assert not c.claim_id.duplicated().any()
    assert c.loc[c.claim_id == "33685491-1", "evidence_code"].item() == "P"
    L = pd.read_csv(T / "leakage_ledger.tsv", sep="\t", dtype=str).set_index(["paper_id", "exposure_route"]).status
    assert "D" not in set(L.index.get_level_values(1))                      # route D is split into three separate facts
    assert L[("TFActProfiler2026", "D_added")] == "confirmed" and L[("CellCall2021", "D_added")] == "unresolved" and L[("DeepCCI2023", "D_added")] == "unresolved"
    assert L[("CellCall2021", "D_common")] == "confirmed" and (L.xs("A", level=1) == "unresolved").all()


def test_paper_tables_follow_claims_and_panels():
    """A013: per-paper claim counts equal the resolved claims; a panel stated for some methods only is never the native side."""
    import pandas as pd
    from pathlib import Path
    T = Path(__file__).resolve().parents[1] / "results/tables"
    P = pd.read_csv(T / "ledger/ft_feature_papers_resolved.tsv", sep="\t", dtype=str)
    C = pd.read_csv(T / "ledger/ft_feature_claims_resolved.tsv", sep="\t", dtype=str)
    n = C.groupby("key").size()
    assert (P.n_claims.astype(int) == P.key.map(n).fillna(0).astype(int)).all()
    q = pd.read_csv(T / "ledger/ft_between_panels_resolved.tsv", sep="\t", dtype=str)
    k = pd.read_csv(T / "ledger/ft_between_paper_dbclass.tsv", sep="\t", dtype=str)
    native = {"N_native", "partial_some_native", "one_side_superset"}
    for _, r in k[k.paper_db_class == "native_and_shared_panels"].iterrows():
        codes = set(q[(q.pmid == r.pmid) & ((q.input_layer == r.input_layer) | (r.input_layer == "all_layers"))].db_setting_std)
        assert codes & native and codes & {"H_pre", "P_post", "mixed_H_and_P"}, (r.pmid, codes)
