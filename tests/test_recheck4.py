"""Checks added with the fourth recheck: testis explanation, containment directions, trimean under key matching,
study counts per aggregate, supplement-check columns. Small positive / negative examples first, then the saved tables."""
import os, subprocess, sys, io
from pathlib import Path
import numpy as np, pandas as pd
R = Path(os.environ.get("RBA3_REPO", Path(__file__).resolve().parents[1])); T = R / "results/tables"
sys.path.insert(0, str(R / "scripts")); sys.path.insert(0, str(R / "scripts/testis"))
import tx1_score as S
import tx1_explain as X
from versions import representatives


def test_containment_two_directions():
    lab = S.pair_key("WNT3", "FZD3,LRP5")
    assert S.label_contains_entry(lab, S.pair_key("WNT3", "FZD3")) and not S.entry_contains_label(lab, S.pair_key("WNT3", "FZD3"))
    lab2 = S.pair_key("TGFB1", "TGFBR1")
    assert S.entry_contains_label(lab2, S.pair_key("TGFB1", "TGFBR1_TGFBR2")) and not S.label_contains_entry(lab2, S.pair_key("TGFB1", "TGFBR1_TGFBR2"))
    assert S.entry_contains_label(lab2, lab2) and S.label_contains_entry(lab2, lab2)                       # equality satisfies both
    assert not S.entry_contains_label(lab2, S.pair_key("TGFBR1_TGFBR2", "TGFB1"))                        # direction
    assert not S.entry_contains_label(lab2, S.pair_key("TGFB1", "TGFBR2"))                               # another subunit


def test_tied_floor_auc_small():
    keys = ["a", "b", "c", "d"]; pos = [1, 1, 0, 0]
    assert X.auc_tied_floor(keys, pos, pd.Series(dtype=float)) == 0.5                                     # nothing scored: all tied
    assert X.auc_tied_floor(keys, pos, pd.Series({"a": 0.1})) == 0.75                                     # one positive above the floor
    assert X.auc_tied_floor(keys, pos, pd.Series({"c": 0.1})) == 0.25                                     # one negative above the floor
    assert X.auc_tied_floor(keys, pos, pd.Series({"a": -5.0, "b": -7.0, "c": -6.0})) == 0.75              # negative scores stay above the floor
    full = pd.Series({"a": 3.0, "b": 1.0, "c": 2.0, "d": 0.5})
    assert X.auc_tied_floor(keys, pos, full[["a", "c"]]) == X.auc_tied_floor(keys, pos, pd.Series({"a": 9.0, "c": 8.0}))   # ranks only


def test_evaluation_sets_small():
    lab = pd.DataFrame({"key": ["p", "q", "r"], "CellChat": [1, 0, 0], "SingleCellSignalR": [1, 1, 0], "iTALK": [0, 0, 1], "CellPhoneDB": [0, 0, 0], "CellCall": [0, 0, 0]})
    lab["n_methods"] = lab[X.TOOLS].sum(axis=1)
    s = X.evaluation_sets(lab, {"p"})
    assert s["pairs with output after addition"] == ["p"]
    assert s["union of the other four methods (without SingleCellSignalR)"] == ["p", "r"]                 # q was selected by that method only
    assert s["union of the other four methods (without CellChat)"] == ["p", "q", "r"]
    assert s["selected by at least 2 of the five methods"] == ["p"] and s["selected by exactly one method"] == ["q", "r"]


def test_representatives_small():
    m = pd.DataFrame({"study_id": ["S1", "S1", "S2", "S2", "S3"], "stratum": ["main", "preprint_or_other", "preprint_or_other", "preprint_or_other", "main"],
                      "version_role": ["representative", "version_in_higher_stratum", "representative", "earlier_version_same_stratum", "representative"]}, index=list("abcde"))
    n, rep = representatives(m, list("abcde")); assert n == 3 and set(rep) == {"a", "c", "e"}
    n, rep = representatives(m, ["b", "c", "d"]); assert n == 2 and set(rep) == {"b", "c"}                # within the preprint stratum b stands for S1
    n, rep = representatives(m, ["d"]); assert n == 1 and set(rep) == {"d"}                               # an aggregate holding only the earlier version


def test_output_join_table():
    J = pd.read_csv(T / "tx1_output_join.tsv", sep="\t")
    assert len(J) == 13 and J.rows_before.sum() == 19047 and J.rows_score_identical.sum() == 19047 and J.rows_new_after.sum() == 870
    assert (J.rows_new_after == J.rows_new_labelled).all() and (J.labelled_with_output_after == 139).all()
    assert J.restricted_reproduces_before.all() and J.restricted_scores_equal_before.all() and J.labelled_scores_after_same_as_first_list.all()


def test_absent_pairs_table():
    A = pd.read_csv(T / "tx1_absent_pairs.tsv", sep="\t"); ab = A[~A.output_after_addition]
    assert len(A) == 159 and len(ab) == 20 and not ab.literature_supported.any() and (ab.selected_by == "SingleCellSignalR").all()
    assert ab.pair.str.split("-").str[1].value_counts().to_dict() == {"CCR3": 10, "CXCR1": 4, "CXCR2": 4, "CLDN19": 2}
    assert (ab.stage == "receptor expressed in fewer than 1% of receiver cells").all() and (A[A.output_after_addition].stage == "passes the expression filter").all()


def test_posthoc_sets_table_and_independent_script():
    E = pd.read_csv(T / "tx1_evalset_posthoc.tsv", sep="\t").set_index("evaluation_set")
    exp = {"all 159 labelled pairs": (79, 80, 0.636551, 0.767089, 13, 0, 0), "pairs with output after addition": (79, 60, 0.599789, 0.689451, 13, 0, 0),
           "union of the other four methods (without SingleCellSignalR)": (59, 35, 0.644552, 0.720581, 13, 0, 0),
           "selected by at least 2 of the five methods": (46, 12, 0.590580, 0.534420, 2, 11, 0)}
    for k, (p, n, b, a, up, dn, eq) in exp.items():
        r = E.loc[k]; assert (r.supported, r.unsupported, r.n_lists_up, r.n_lists_down, r.n_lists_equal) == (p, n, up, dn, eq), k
        assert abs(r.auc_before_median - b) < 5e-7 and abs(r.auc_after_median - a) < 5e-7, k
    assert abs(E.loc["all 159 labelled pairs", "auc_output_indicator_after"] - 0.625) < 1e-12
    assert (E[E.index.str.startswith("union of the other four")].n_lists_up == 13).all()
    out = subprocess.run([sys.executable, "-I", str(R / "scripts/checks/RBA3_a55f8bf_check.py"), str(R)], capture_output=True, text=True, check=True).stdout
    C = pd.read_csv(io.StringIO(out), sep="\t").set_index("evaluation_set")
    mp = {"all159": "all 159 labelled pairs", "with_output_after_addition": "pairs with output after addition", "one_only": "selected by exactly one method",
          **{f"at_least_{n}": f"selected by at least {n} of the five methods" for n in range(2, 5)}, **{f"omit_{t}": f"union of the other four methods (without {t})" for t in X.TOOLS}}
    for c, e in mp.items():
        assert np.allclose([C.loc[c, "median_before"], C.loc[c, "median_after"]], [E.loc[e, "auc_before_median"], E.loc[e, "auc_after_median"]], atol=1e-12), c
        assert (C.loc[c, "gained"], C.loc[c, "lost"], C.loc[c, "tied"]) == (E.loc[e, "n_lists_up"], E.loc[e, "n_lists_down"], E.loc[e, "n_lists_equal"]), c
    O = pd.read_csv(T / "tx1_evalset_overlap.tsv", sep="\t").iloc[0]; assert O.n_a == 101 and O.n_b == 101 and not O.identical and O.n_both == 57


def test_coverage_both_directions():
    c = pd.read_csv(T / "tx1_resource_coverage_key.tsv", sep="\t").set_index("resource")
    assert c.loc[["cellchatdb", "consensus", "icellnet"], "n_labelled_key"].tolist() == [76, 90, 31]
    assert c.loc[["cellchatdb", "consensus", "icellnet"], "n_list_entry_contains_label"].tolist() == [112, 140, 60]
    assert int((c.n_list_entry_contains_label != c.n_labelled_key).sum()) == 5 and int((c.n_label_contains_list_entry != c.n_labelled_key).sum()) == 6
    assert int((c.n_list_entry_contains_label != c.n_label_contains_list_entry).sum()) == 10        # the two directions give different counts in 10 of 13 lists
    assert (c.n_list_entry_contains_label >= c.n_labelled_key).all() and (c.n_label_contains_list_entry >= c.n_labelled_key).all()


def test_trimean_under_key_matching():
    t = pd.read_csv(T / "pilot_keys_trimean.tsv", sep="\t")
    r = t[(t.panel == "recomputed_2099") & (t.exclusion == "none")].set_index("matching")
    assert abs(r.loc["key", "own_trimean_key_minus_name"] + 0.04185) < 5e-6 and abs(r.loc["name", "gain_own_list"] - 0.03491) < 5e-6
    whole = t[~t.exclusion.str.startswith("restricted")]; rest = t[t.exclusion.str.startswith("restricted")]
    assert (whole.gain_own_list > 0).all() and (whole.gain_shared_list < 0).all() and not rest.sign_differs.any()


def test_study_counts_within_and_across_strata():
    c = pd.read_csv(T / "between_counts.tsv", sep="\t"); c = c[(c.origin == "all") & (c.input_layer == "all_layers")].set_index("stratum")
    assert (c.loc["main", "n_papers"], c.loc["main", "n_studies"]) == (101, 101)
    assert (c.loc["preprint_or_other", "n_papers"], c.loc["preprint_or_other", "n_studies"]) == (32, 31)
    assert (c.loc["all_eligible", "n_papers"], c.loc["all_eligible", "n_studies"]) == (136, 126)
    P = pd.read_csv(T / "ledger/ft_between_papers_resolved.tsv", sep="\t", dtype=str); E = P[P.eligible_between == "yes"]
    assert len(E) == 136 and E.study_id.nunique() == 126
    for st, g in E.groupby("stratum"): assert g.study_id.nunique() == c.loc[st, "n_studies"], st


def test_supplement_columns_first_and_final():
    P = pd.read_csv(T / "ledger/ft_between_papers_resolved.tsv", sep="\t", dtype=str)
    Q = pd.read_csv(T / "ledger/ft_between_panels_resolved.tsv", sep="\t", dtype=str)
    assert "supp_checked" not in P.columns
    t = P[P.pmid.isin(Q[(Q.scope_rechecked == "True") & (Q.supp_read == "yes")].pmid)]
    assert len(t) == 25 and t.supp_checked_first_reading.value_counts().to_dict() == {"unknown": 15, "no": 10} and (t.supp_checked_final == "yes").all()
