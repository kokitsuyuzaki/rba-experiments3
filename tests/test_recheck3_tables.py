"""Consistency of the tables added with the third pass: scope recheck, side-by-side evidence, versions, corrected
testis scoring and independent keys on the intestinal sample. Roots follow scripts/paths.py (RBA3_REPO)."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
R = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(R / "scripts"))
from paths import TABLES as T
rd = lambda f, **k: pd.read_csv(T / f, sep="\t", **k)

def test_scope_recheck_only_touches_panels_without_a_stated_list():
    P = rd("ledger/ft_between_panels_resolved.tsv", dtype=str); ch = rd("between_scope_recheck_changes.tsv", dtype=str)
    r = P[P.scope_rechecked == "True"]
    assert len(r) == 93 and r.pmid.nunique() == 31 and len(ch) == 23
    assert set(r.db_setting_before_scope_recheck) <= {"unknown", "gene_restriction_only"}
    m = r[r.db_setting_std != r.db_setting_before_scope_recheck]
    assert len(m) == len(ch) and (m.strict_evidence_quote.fillna("").str.len() > 0).all()
    # a paper with no supplement is not counted as "supplement not read"
    B = rd("between_counts.tsv"); B = B[(B.stratum == "main") & (B.origin == "all") & B.input_layer.isin(["scRNA", "spatial"])]
    parts = B[["no_list_checked_main_and_supp", "no_list_no_supplement_exists", "no_list_supp_not_checked", "no_list_supp_check_not_recorded", "no_list_abstract_only"]].sum(axis=1)
    assert (parts == B.panels_no_list_stated).all() and int(B.panels_no_list_stated.sum()) == 152
    pp = B[["not_stated_papers_supp_checked_all_panels", "not_stated_papers_no_supplement_exists", "not_stated_papers_supp_not_checked_some_panel", "not_stated_papers_check_not_recorded_some_panel"]].sum(axis=1)
    assert (pp == B.papers_not_stated).all()

def test_side_by_side_reported_is_not_demonstrated():
    P = rd("ledger/ft_between_panels_resolved.tsv", dtype=str); P = P[(P.stratum == "main") & (P.input_layer == "scRNA") & (P.db_setting_std == "N_and_H_side_by_side")]
    assert len(P) == 4 and set(P.pmid) == {"37827697", "39252099", "40333631"}
    assert set(P.injected_pairs_identity) <= {"not_confirmed", "reported_only"}          # none demonstrated
    e = P[P.pmid == "37827697"]
    assert (e.eval_set_post == "not_stated").all() and (e.fig_specific_script == "no").all()

def test_versions_are_counted_once_per_study():
    Bp = rd("ledger/ft_between_papers_resolved.tsv", dtype=str); Fp = rd("ledger/ft_feature_papers_resolved.tsv", dtype=str)
    for D, n_rec, n_st in [(Bp[Bp.stratum == "preprint_or_other"], 32, 31), (Fp[Fp.stratum == "preprint_or_other"], 57, 56)]:
        assert len(D) == n_rec and D.study_id.nunique() == n_st
        assert (D.version_role == "representative").sum() + (D.version_role == "version_in_higher_stratum").sum() == n_st
    for D in (Bp, Fp):
        m = D[D.stratum == "main"]; assert m.study_id.is_unique and (m.version_role == "representative").all()
        s = D[D.pmid.isin(["40832247", "43134888"])].set_index("pmid")
        assert s.study_id.nunique() == 1 and s.loc["43134888", "version_role"] == "representative" and s.loc["40832247", "version_role"] == "earlier_version_same_stratum"
    C = rd("ledger/ft_feature_claims_resolved.tsv", dtype=str)
    c3 = C[C.claim_id == "43134888-3"]; assert len(c3) == 1 and c3.evidence_code.item() == "P"
    A = rd("ablation_rates.tsv"); A = A.set_index(A.columns[0])
    a = A.loc["claims: eligible preprints and other layers, one record per study (latest version)"]; b = A.loc["claims: eligible preprints and other layers, studies with no version in a higher stratum"]
    assert (int(a.n_papers), int(a.K), int(a.D1)) == (56, 281, 69) and (int(b.n_papers), int(b.K), int(b.D1)) == (42, 204, 49)
    m = A.iloc[0]
    assert (int(m.D1), int(m.K)) == (221, 906)

def test_label_listing_definitions():
    L = rd("ledger/recheck3/label_listing_by_definition.tsv").set_index(["list", "definition"]).n_of_159
    assert L[("DeepCCI", "ii_key")] == 106 and L[("DeepCCI", "iii_all_same_row")] == 153 and (L["CellCall"] == 159).all()

def test_tied_floor_never_exceeds_ceiling_and_first_run_is_kept():
    A = rd("tx1_rescore_auc.tsv")
    f = A[A.missing.str.startswith("floor_tied") & A.eval_set.isin(["fixed159", "fixed101"])]
    assert len(f) > 1000 and (f.auc <= f.ceiling + 1e-12).all()
    c = rd("tx1_ceiling_check.tsv"); c = c[c.matching == "string"].set_index("resource")
    for r, p, n, ce, old in [("icellnet", 14, 6, 0.58861, 0.71147), ("hpmr", 18, 12, 0.61392, 0.68054), ("cellphonedb", 21, 14, 0.63291, 0.70024)]:
        row = c.loc[[x for x in c.index if x.lower().startswith(r)][0]]
        assert (int(row.n_pos_scored_any_output), int(row.n_neg_scored_any_output)) == (p, n) and abs(row.ceiling_any_output - ce) < 5e-6 and abs(row.auc_orig_code - old) < 5e-6 and row.auc <= row.ceiling
    o = A[(A.matching == "string") & (A.missing == "orig_code") & (A.supplement != "normalized")]; old = rd("tx1_auc.tsv")
    assert len(o) >= len(old)

def test_steps_and_all_lists_equal():
    S = rd("tx1_steps.tsv"); S = S[S.eval_set == "fixed159"]; g = lambda k, p: S[S.step.str.startswith(k) & (S.pairs == p)].iloc[0]
    assert abs(g("1", "not added").auc_no_tf_median - 0.620570) < 1e-6 and abs(g("1", "added").auc_no_tf_median - 0.733386) < 1e-6
    assert abs(g("3", "not added").auc_no_tf_median - 0.636551) < 1e-6 and abs(g("3", "added").auc_no_tf_min - 0.733386) < 1e-6 and abs(g("3", "added").auc_no_tf_max - 0.767089) < 1e-6
    assert not g("3", "added").all_lists_equal and g("4", "added").all_lists_equal and g("1", "added").all_lists_equal
    assert g("1", "not added").dTF_median > 0.02 and g("2", "not added").dTF_median < 0.02 and g("4", "not added").dTF_median < 0

def test_wnt_pairs_drop_reason_recorded():
    W = rd("tx1_wnt_pairs.tsv", dtype=str)
    assert W.label_pair.nunique() == 4 and W.status.notna().all()
    n = W[(W.supplement == "normalized") & (W.matching == "key")]; assert (n.n_output_rows.astype(float) > 0).all()
    a = W[(W.supplement == "as_run") & (W.matching == "key")]; assert (a.n_output_rows.astype(float) == 0).sum() == 42

def test_intestinal_keys_check_values():
    s = rd("pilot_keys_summary.tsv").set_index("quantity").n
    assert s["original panel: displayed name in CellChat but composition differs"] == 15 and s["... of these, displayed name among the released CellChat predictions"] == 6
    assert s["original panel: composition in neither list"] == 204 and s["original panel: names in neither list (exclusion by name)"] == 196
    assert s["original panel: name-excluded rows whose genes are a ligand and a proper subset of a CellChat receptor complex"] == 192 and s["original panel: name-excluded rows with no such complex"] == 4
    assert s["shared single-protein rows before removing duplicate keys"] == 570 and s["shared pairs after keeping the first row per key"] == 569
    d = s[s.index == "... displayed name differs from gene names"]; assert list(d) == [27, 26]
    for k, v in [("original_999: rows, restricted_to_shared_by_name", 153), ("original_999: rows, restricted_to_shared_by_key", 153), ("recomputed_2099: rows, restricted_to_shared_by_name", 211), ("recomputed_2099: rows, restricted_to_shared_by_key", 211)]: assert s[k] == v
    G = rd("pilot_keys_gaps.tsv").set_index(["panel", "exclusion", "tail", "matching"])
    for key, v in [(("original_999", "none", "10%", "name"), 0.280719), (("original_999", "none", "10%", "key"), 0.263715),
                   (("original_999", "name_not_in_either_list", "10%", "name"), 0.243280), (("original_999", "name_not_in_either_list", "10%", "key"), 0.228368),
                   (("original_999", "name_not_in_either_list", "unreduced size", "name"), 0.142548), (("original_999", "name_not_in_either_list", "unreduced size", "key"), 0.131667),
                   (("original_999", "key_not_in_either_list", "10%", "key"), 0.238539), (("original_999", "key_not_in_either_list", "unreduced size", "key"), 0.127308)]:
        assert abs(G.loc[key, "released_gap"] - v) < 1e-6
    assert int(G.loc[("original_999", "key_not_in_either_list", "10%", "key"), "n_pairs"]) == 795 and int(G.loc[("original_999", "key_not_in_either_list", "10%", "key"), "tail_k"]) == 79
    whole = G[~G.index.get_level_values("exclusion").str.startswith("restricted")]
    assert whole.sign_reversal_native_to_shared.all() and not G[G.index.get_level_values("exclusion").str.startswith("restricted")].sign_reversal_native_to_shared.any()
